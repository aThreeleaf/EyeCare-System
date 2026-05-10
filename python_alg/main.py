import sys
import base64
import time
import requests
import asyncio
import functools
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Ensure the python_alg directory is in the path for internal imports
sys.path.append(str(Path(__file__).parent))

from config import TEMP_DIR
from common.constants import DetectMode
from service.inference import (
    get_model,
    list_local_models,
    run_detection_frame,
    process_media_file,
)

app = FastAPI(title="AI Detection Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Concurrency & Backpressure Settings ---
MAX_CONCURRENT_FRAMES = 1
MAX_QUEUE_SIZE = 1
current_processing = 0
current_queued = 0

STATS_WINDOW_SECONDS = 10
_stats_events = []

def _record_request(is_dropped: bool):
    now = time.time()
    _stats_events.append((now, is_dropped))
    cutoff = now - STATS_WINDOW_SECONDS
    while _stats_events and _stats_events[0][0] < cutoff:
        _stats_events.pop(0)

def _compute_stats():
    now = time.time()
    cutoff = now - STATS_WINDOW_SECONDS
    events = [e for e in _stats_events if e[0] >= cutoff]
    total = len(events)
    if total == 0:
        return {"dropped_ratio": 0.0, "engine_load": 0.0}
    dropped = sum(1 for _, d in events if d)
    return {
        "dropped_ratio": dropped / total,
        "engine_load": min(1.0, (current_processing + current_queued) / (MAX_CONCURRENT_FRAMES + MAX_QUEUE_SIZE)),
    }

class FrameAnalysisRequest(BaseModel):
    # Support multiple client field names to avoid 422 when frontend differs.
    # - image_base64: preferred
    # - imageBase64 / base64: tolerated legacy names
    image_base64: Optional[str] = None
    imageBase64: Optional[str] = None
    base64: Optional[str] = None

class FileAnalysisRequest(BaseModel):
    url: str

@app.get("/health")
async def health_check():
    return {"status": "healthy", "stats": _compute_stats()}

@app.get("/models")
async def get_models():
    return {"models": list_local_models()}


@app.post("/model/switch")
async def model_switch(model_name: str = Query(default=None)):
    """Switch active model (virtual or physical).

    - OPENCV_LIGHT_FAST: pure OpenCV path, no YOLO warmup.
    - *.pt models: validated against local inventory and warmed up.
    """
    model_name = _validate_model_name(model_name)

    if str(model_name).strip().upper() == "OPENCV_LIGHT_FAST":
        # Virtual model: do not warm up YOLO
        print(f"\n[ALGORITHM CONTROL] >>> Selected virtual model: {model_name} (no YOLO warmup) <<<\n")
        return {"success": True, "model_name": model_name, "virtual": True}

    # Physical YOLO model: warm up / ensure cached
    print(f"\n[ALGORITHM CONTROL] >>> Switched to model: {model_name} <<<\n")
    get_model(model_name)

    return {"success": True, "model_name": model_name, "virtual": False}

def _validate_model_name(model_name: str) -> str:
    """Validate requested model name.

    - Allow virtual model code: OPENCV_LIGHT_FAST
    - Allow alias: 急速光环境监测 (OpenCV)
    - For physical models: must be a .pt file present in python_alg/models
    """
    if not model_name or not str(model_name).strip():
        raise HTTPException(status_code=400, detail="Missing model_name")

    model_name = str(model_name).strip()
    upper_name = model_name.upper()
    
    # Virtual models or aliases
    if upper_name == "OPENCV_LIGHT_FAST" or model_name == "急速光环境监测 (OpenCV)":
        return model_name

    if not model_name.lower().endswith(".pt"):
        raise HTTPException(status_code=400, detail="Invalid model_name: only .pt models are allowed")

    allowed = set(list_local_models())
    if model_name not in allowed:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Model not found on server",
                "model_name": model_name,
                "allowed_models": sorted(list(allowed)),
            },
        )

    return model_name

@app.post("/analyze/frame")
async def analyze_frame(
    body: FrameAnalysisRequest,
    model_name: str = Query(default="yolo11n.pt"),
    detect_mode: DetectMode = Query(default=DetectMode.ALL),
):
    global current_processing, current_queued
    t_req_start = time.time()

    try:
        image_b64 = body.image_base64 or body.imageBase64 or body.base64
        if "," in image_b64:
            image_b64 = image_b64.split(",", 1)[1]
        image_data = base64.b64decode(image_b64)
        nparr = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image")
        model_name = _validate_model_name(model_name)
    except Exception as e:
        if isinstance(e, HTTPException): raise e
        raise HTTPException(status_code=400, detail=f"Payload error: {str(e)}")

    # 1. Zero-lag policy: Run inline for LIGHT mode OR virtual Fast-Light model
    is_fast_light = model_name and (
        str(model_name).strip().upper() == "OPENCV_LIGHT_FAST" or 
        str(model_name).strip() == "急速光环境监测 (OpenCV)"
    )
    
    if detect_mode == DetectMode.LIGHT or is_fast_light:
        t_inf_start = time.time()
        det_result = run_detection_frame(image, model_name=model_name, detect_mode=detect_mode)
        t_inf_end = time.time()
        return _format_response(det_result, detect_mode, t_inf_start, t_inf_end, t_req_start)

    # 2. YOLO modes: Backpressure + Executor
    if (current_processing + current_queued) >= (MAX_CONCURRENT_FRAMES + MAX_QUEUE_SIZE):
        _record_request(is_dropped=True)
        return {"status": "dropped", "reason": "busy", "stats": _compute_stats()}

    current_queued += 1
    try:
        while current_processing >= MAX_CONCURRENT_FRAMES:
            await asyncio.sleep(0.005)
        current_queued -= 1
        current_processing += 1
        try:
            loop = asyncio.get_running_loop()
            t_inf_start = time.time()
            func = functools.partial(run_detection_frame, image, model_name, detect_mode)
            det_result = await loop.run_in_executor(None, func)
            t_inf_end = time.time()
            _record_request(is_dropped=False)
            return _format_response(det_result, detect_mode, t_inf_start, t_inf_end, t_req_start)
        finally:
            current_processing -= 1
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def _format_response(det_result, mode, t_inf_start, t_inf_end, t_req_start):
    return {
        "status": "ok",
        "detect_mode": mode,
        "boxes": det_result.get("boxes", []),
        "warning_flags": det_result.get("warning_flags", {}),
        "distance_cm": det_result.get("distance_cm", 0.0),
        "posture": {
            "is_bad_posture": det_result.get("is_bad_posture", False),
            "head_tilt_angle": det_result.get("head_tilt_angle", 0.0),
        },
        "light": {
            "lux_value": det_result.get("lux_value", 0.0),
            "uniformity_score": det_result.get("uniformity_score", 0.0),
            "color_temp": det_result.get("color_temp", 0.0),
            "svm_index": det_result.get("svm_index", 0.0),
        },
        "perf": {
            "inference_ms": (t_inf_end - t_inf_start) * 1000,
            "total_ms": (time.time() - t_req_start) * 1000,
        },
        "stats": _compute_stats()
    }

@app.post("/analyze/file")
async def analyze_file(
    body: FileAnalysisRequest,
    model_name: str = Query(default="yolo11n.pt"),
    detect_mode: DetectMode = Query(default=DetectMode.ALL),
):
    """Analyze a remote media file (image/video) and return both summary and processed artifact paths.

    Backend (ruoyi) expects `processed_path` at minimum.
    """
    try:
        resp = requests.get(body.url, timeout=30)
        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to fetch file")

        # Preserve suffix when possible (helps video vs image routing)
        clean_url = str(body.url).split("?", 1)[0]
        suffix = Path(clean_url).suffix.lower() if Path(clean_url).suffix else ".png"
        if suffix not in [".png", ".jpg", ".jpeg", ".webm", ".mp4"]:
            suffix = ".png"

        input_path = TEMP_DIR / f"input_{int(time.time() * 1000)}{suffix}"
        input_path.write_bytes(resp.content)

        processed_path, cover_path, summary = process_media_file(input_path, model_name, detect_mode)

        # Always return fields expected by Java service
        return {
            "status": "success",
            "processed_path": str(processed_path) if processed_path else None,
            "cover_path": str(cover_path) if cover_path else None,
            "summary": summary or {},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    uvicorn.run(app, host="0.0.0.0", port=8000)
