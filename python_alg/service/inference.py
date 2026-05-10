"""
YOLO model load and modular detection logic (LIGHT, DISTANCE, POSTURE).
Refactored for enterprise-grade performance and real-time telemetry.
"""
import gc
import json
import time
import os
from pathlib import Path
from typing import Any, Tuple, Dict, List, Optional, Union

import cv2
import numpy as np

from config import (
    BASE_DIR,
    MODELS_DIR,
    MODEL_PATH,
    MODEL_FALLBACK,
    HEAD_TILT_ASPECT_RATIO_MIN,
    HEAD_TILT_ASPECT_RATIO_MAX,
    CLOSE_DISTANCE_AREA_RATIO_THRESHOLD,
    TEMP_DIR,
    REAL_FACE_WIDTH_CM,
    FOCAL_LENGTH,
)
from common.constants import DetectMode

# Cache for loaded models
LOADED_MODELS = {}

def get_model(model_name: str = "yolo11n.pt"):
    """Get or load a YOLO model by name.

    Lazy-load Ultralytics to keep pure OpenCV sessions lightweight.
    """
    if model_name in LOADED_MODELS:
        return LOADED_MODELS[model_name]

    try:
        from ultralytics import YOLO  # Lazy import
    except Exception as e:
        raise RuntimeError(
            "Ultralytics is not available. Install ultralytics to use .pt models."
        ) from e

    # Try local models directory first
    model_path = MODELS_DIR / model_name
    if not model_path.exists():
        # Fallback to model name (Ultralytics will auto-download)
        print(f"[MODEL] Local model {model_path} not found, using {model_name}")
        model = YOLO(model_name)
    else:
        print(f"[MODEL] Loading local model from {model_path}")
        model = YOLO(str(model_path))

    LOADED_MODELS[model_name] = model
    return model

def list_local_models() -> List[str]:
    """List .pt files in the models directory."""
    if not MODELS_DIR.exists():
        return []
    return [f.name for f in MODELS_DIR.glob("*.pt")]

# Global state for refined flicker estimation (Pseudo-SVM V2)
# - DC component via EMA low-pass
# - AC component as residual (high-pass)
# - Metric = RMS(AC) / DC, scaled to 0..1
_BRIGHTNESS_DC: Optional[float] = None
_AC_HISTORY: List[float] = []
MAX_HISTORY = 10
ALPHA_DC = 0.8  # higher => smoother DC, less sensitive to slow lighting changes
# Band-pass smoothing (reduce sensor noise / compression artifacts)
ALPHA_AC_LP = 0.7  # low-pass on AC component
_AC_LP: Optional[float] = None
SVM_SCALE = 10.0  # scale ripple ratio into 0..1 range

def _calculate_advanced_light_metrics(image: np.ndarray) -> Dict[str, float]:
    """
    Calculate advanced lighting metrics using pure OpenCV.
    - lux_value: Grayscale mean mapped to 0-1200.
    - uniformity_score: Standard deviation of pixel intensities.
    - color_temp: Heuristic estimate via BGR channel ratios.
    - svm_index: Estimated flicker index based on temporal brightness variance.
    Target execution time: < 5ms.
    """
    t0 = time.time()
    
    # 1. Lux value (Average brightness)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    avg_brightness = np.mean(gray)
    # Map 0-255 to 0-1200 lux (approximate linear mapping for enterprise UI)
    lux_value = (avg_brightness / 255.0) * 1200
    
    # 2. Uniformity (Standard deviation of grayscale)
    # Lower std dev means more uniform lighting
    uniformity = np.std(gray)
    
    # 3. Color Temperature (Estimated via BGR channels)
    means = cv2.mean(image)
    avg_b, avg_g, avg_r = means[0], means[1], means[2]
    
    if avg_r > 0:
        rb_ratio = avg_b / avg_r
        color_temp = 3000 + (rb_ratio * 2500)
    else:
        color_temp = 6500

    # 4. Flicker (Pseudo-SVM V2) via DC/AC separation
    # Note: Real SVM requires kHz sampling. This is an engineering-friendly estimate
    # for standard frame-rate cameras.
    global _BRIGHTNESS_DC, _AC_LP

    if _BRIGHTNESS_DC is None:
        _BRIGHTNESS_DC = float(avg_brightness)
    else:
        _BRIGHTNESS_DC = (ALPHA_DC * _BRIGHTNESS_DC) + ((1.0 - ALPHA_DC) * float(avg_brightness))

    # AC component (high-pass residual)
    ac = float(avg_brightness) - float(_BRIGHTNESS_DC)

    # Band-pass approximation: low-pass the AC to reduce sensor noise / compression artifacts
    if _AC_LP is None:
        _AC_LP = ac
    else:
        _AC_LP = (ALPHA_AC_LP * _AC_LP) + ((1.0 - ALPHA_AC_LP) * ac)

    _AC_HISTORY.append(float(_AC_LP))
    if len(_AC_HISTORY) > MAX_HISTORY:
        _AC_HISTORY.pop(0)

    svm_index = 0.0
    if len(_AC_HISTORY) >= 3:
        ac_rms = float(np.sqrt(np.mean(np.square(_AC_HISTORY))))
        dc = max(float(_BRIGHTNESS_DC), 1.0)
        ripple = ac_rms / dc
        svm_index = ripple * SVM_SCALE
    
    execution_ms = (time.time() - t0) * 1000
    
    return {
        "lux_value": round(float(lux_value), 2),
        "uniformity_score": round(float(uniformity), 2),
        "color_temp": round(float(min(max(color_temp, 1000), 12000)), 0),
        "svm_index": round(float(min(svm_index, 1.0)), 3),
        "execution_ms": execution_ms
    }

def run_detection_frame(
    image: np.ndarray,
    model_name: str = "yolo11n.pt",
    detect_mode: str = "ALL",
) -> Dict[str, Any]:
    """
    Perform detection based on detect_mode.
    MODES: 
    - LIGHT: Pure OpenCV, no YOLO.
    - DISTANCE: YOLO for 'person' or 'face' to calc distance.
    - POSTURE: yolov8_posture or pose model for head tilt.
    - ALL: Full detection.
    """
    h, w = image.shape[:2]
    result = {
        "image_width": w,
        "image_height": h,
        "status": "ok",
        "boxes": [],
        "raw_boxes": [],
        "classes": [],
        "class_counts": {},
        "distance_cm": 0.0,
        # distance_valid: A策略——当姿态极端/不可靠时，距离标记为无效（前端显示--且不触发过近）
        "distance_valid": True,
        "is_bad_posture": False,
        "head_tilt_angle": 0.0,
        "posture_status": "Normal",
        "posture": {
            "shoulder_tilt": 0.0,
            "neck_angle": 0.0
        },
        "lux_value": 0.0,
        "uniformity_score": 0.0,
        "color_temp": 0.0,
        "inference_time_ms": 0.0,
        "warning_flags": {
            "close_distance": False,
            "bad_posture": False
        }
    }

    # --- 0. Virtual Model: OPENCV_LIGHT_FAST (Pure OpenCV, bypass YOLO completely) ---
    if model_name and (str(model_name).strip().upper() == "OPENCV_LIGHT_FAST" or str(model_name).strip() == "急速光环境监测 (OpenCV)"):
        light = _calculate_advanced_light_metrics(image)
        result.update({
            "lux_value": light["lux_value"],
            "uniformity_score": light["uniformity_score"],
            "color_temp": light["color_temp"],
            "inference_time_ms": light["execution_ms"],
        })
        # OSD Overlay for Fast Light
        cv2.putText(image, f"[FAST-LIGHT] Lux: {light['lux_value']}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(image, f"Uniformity: {light['uniformity_score']}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(image, f"Temp: {light['color_temp']}K", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        return result

    # --- 1. LIGHT Mode (Always calculated or exclusive) ---
    if detect_mode in [DetectMode.LIGHT, DetectMode.ALL]:
        light = _calculate_advanced_light_metrics(image)
        result.update({
            "lux_value": light["lux_value"],
            "uniformity_score": light["uniformity_score"],
            "color_temp": light["color_temp"],
            "svm_index": light.get("svm_index", 0.0)
        })
        if detect_mode == DetectMode.LIGHT:
            result["inference_time_ms"] = light["execution_ms"]
            # OSD Overlay for LIGHT
            cv2.putText(image, f"Lux: {light['lux_value']}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(image, f"Uniformity: {light['uniformity_score']}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(image, f"Temp: {light['color_temp']}K", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(image, f"SVM: {light['svm_index']}", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            return result

    # --- 2. YOLO-based Modes ---
    t_start = time.time()
    
    # Determine which model to use
    active_model_name = model_name
    if detect_mode == DetectMode.POSTURE and "pose" not in model_name:
        available = list_local_models()
        if "yolo11n-pose.pt" in available:
            active_model_name = "yolo11n-pose.pt"
            
    try:
        model = get_model(active_model_name)
        preds = model(image, verbose=False)
        if preds is None or len(preds) == 0 or preds[0] is None:
            result.update({
                "status": "error",
                "error_msg": f"YOLO returned empty results for model {active_model_name}",
            })
            result["inference_time_ms"] = (time.time() - t_start) * 1000
            return result
        yolo_results = preds[0]
    except Exception as e:
        result.update({
            "status": "error",
            "error_msg": f"YOLO inference failed: {str(e)}",
        })
        result["inference_time_ms"] = (time.time() - t_start) * 1000
        return result

    result["inference_time_ms"] = (time.time() - t_start) * 1000
    
    # Process Boxes
    boxes = yolo_results.boxes
    for box in boxes:
        cls_id = int(box.cls[0])
        label = model.names[cls_id]
        conf = float(box.conf[0])
        xyxy = box.xyxy[0].tolist()
        
        result["boxes"].append(xyxy)
        result["raw_boxes"].append({
            "class_name": label,
            "confidence": conf,
            "box": xyxy
        })
        
        if label not in result["class_counts"]:
            result["class_counts"][label] = 0
        result["class_counts"][label] += 1
        
        # --- Distance Calculation ---
        if detect_mode in [DetectMode.DISTANCE, DetectMode.ALL]:
            if label in ["person", "face"]:
                box_w = xyxy[2] - xyxy[0]
                if box_w > 0:
                    dist = (REAL_FACE_WIDTH_CM * FOCAL_LENGTH) / box_w
                    result["distance_cm"] = round(dist, 1)

                    # Enterprise threshold: strict < 30cm
                    # (A策略补丁：若后续姿态判定为不可靠，会把 distance_valid 置 false，并清除 close_distance)
                    if dist < 30.0:
                        result["warning_flags"]["close_distance"] = True
                    
                    # OSD for Distance
                    color = (0, 255, 0) if dist >= 30 else (0, 0, 255)
                    cv2.rectangle(image, (int(xyxy[0]), int(xyxy[1])), (int(xyxy[2]), int(xyxy[3])), color, 2)
                    cv2.putText(image, f"Dist: {result['distance_cm']}cm", (int(xyxy[0]), int(xyxy[1])-10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    # --- 3. POSTURE Mode (Professional Pose Analysis) ---
    if detect_mode in [DetectMode.POSTURE, DetectMode.ALL] and hasattr(yolo_results, 'keypoints') and yolo_results.keypoints is not None:
        kpts_data = yolo_results.keypoints.xy[0].tolist()  # [N, 2]
        # Professional Pose Metrics
        # COCO Keypoints: 0:nose, 1:l_eye, 2:r_eye, 3:l_ear, 4:r_ear, 5:l_shoulder, 6:r_shoulder, ...
        if len(kpts_data) > 6:
            # 1. Head Tilt (Eyes)
            l_eye, r_eye = kpts_data[1], kpts_data[2]
            if l_eye[0] != 0 and r_eye[0] != 0:
                dx = r_eye[0] - l_eye[0]
                dy = r_eye[1] - l_eye[1]
                head_tilt = np.degrees(np.arctan2(dy, dx))
                result["head_tilt_angle"] = round(float(abs(head_tilt)), 1)

            # 2. Shoulder Tilt (Professional Metric)
            l_sh, r_sh = kpts_data[5], kpts_data[6]
            if l_sh[0] != 0 and r_sh[0] != 0:
                sdx = r_sh[0] - l_sh[0]
                sdy = r_sh[1] - l_sh[1]
                shoulder_tilt = np.degrees(np.arctan2(sdy, sdx))
                result["posture"]["shoulder_tilt"] = round(float(abs(shoulder_tilt)), 1)
                
                # 3. Neck Slump / Lean (Nose to Shoulder Midpoint)
                nose = kpts_data[0]
                if nose[0] != 0:
                    sh_mid_x = (l_sh[0] + r_sh[0]) / 2
                    sh_mid_y = (l_sh[1] + r_sh[1]) / 2
                    ndx = nose[0] - sh_mid_x
                    ndy = nose[1] - sh_mid_y
                    neck_angle = np.degrees(np.arctan2(ndy, ndx))
                    # Standard vertical is -90 or 90 depending on coord system
                    result["posture"]["neck_angle"] = round(float(abs(neck_angle + 90)), 1)

            # Bad Posture Thresholds
            # Bad Posture Thresholds
            head_tilt = abs(result.get("head_tilt_angle", 0))
            shoulder_tilt = abs(result["posture"].get("shoulder_tilt", 0))

            if head_tilt > 15 or shoulder_tilt > 10:
                result["is_bad_posture"] = True
                result["posture_status"] = "Poor Posture"
                result["warning_flags"]["bad_posture"] = True

            # A策略：姿态过于极端时（歪头/肩部倾斜过大），距离计算容易失真 -> 标记无效，前端显示"--"且不触发过近
            if head_tilt > 25 or shoulder_tilt > 20:
                result["distance_valid"] = False
                result["distance_cm"] = 0.0
                result["warning_flags"]["close_distance"] = False

            # OSD for Professional Pose
            color = (0, 0, 255) if result["is_bad_posture"] else (0, 255, 0)
            cv2.putText(image, f"Head Tilt: {result['head_tilt_angle']}deg", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            cv2.putText(image, f"Shoulder: {result['posture'].get('shoulder_tilt', 0)}deg", (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Draw skeletal structure (partial)
            if l_sh[0] != 0 and r_sh[0] != 0:
                cv2.line(image, (int(l_sh[0]), int(l_sh[1])), (int(r_sh[0]), int(r_sh[1])), (255, 255, 0), 2)
            if nose[0] != 0 and l_sh[0] != 0:
                sh_mid = (int((l_sh[0]+r_sh[0])/2), int((l_sh[1]+r_sh[1])/2))
                cv2.line(image, (int(nose[0]), int(nose[1])), sh_mid, (255, 255, 0), 2)

    return result

def process_media_file(
    input_path: Path, 
    model_name: str = "yolo11n.pt", 
    detect_mode: str = "ALL"
) -> Tuple[Path, Path, Dict[str, Any]]:
    """
    Process a video or image file and return (processed_path, cover_path, summary).
    """
    input_path = Path(input_path)
    suffix = input_path.suffix.lower()
    output_path = TEMP_DIR / f"processed_{input_path.name}"
    cover_path = TEMP_DIR / f"cover_{input_path.stem}.jpg"
    
    summary = {
        "detect_mode": detect_mode,
        "total_frames": 0,
        "avg_lux": 0.0,
        "avg_uniformity": 0.0,
        "avg_color_temp": 0.0,
        "avg_distance": 0.0,
        "bad_posture_count": 0,
        "risk_level": "Low"
    }

    if suffix in [".jpg", ".jpeg", ".png"]:
        img = cv2.imread(str(input_path))
        res = run_detection_frame(img, model_name, detect_mode)
        cv2.imwrite(str(output_path), img)
        cv2.imwrite(str(cover_path), img)
        summary.update({
            "total_frames": 1,
            "avg_lux": res["lux_value"],
            "avg_uniformity": res["uniformity_score"],
            "avg_color_temp": res["color_temp"],
            "avg_distance": res["distance_cm"],
            "avg_svm_index": res.get("svm_index", 0.0),
            "svm_index": res.get("svm_index", 0.0),
            "bad_posture_count": 1 if res["is_bad_posture"] else 0
        })
    elif suffix in [".mp4", ".avi", ".mov", ".webm"]:
        cap = cv2.VideoCapture(str(input_path))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (w, h))
        
        frame_count = 0
        total_lux = 0
        total_uniformity = 0
        total_color_temp = 0
        total_dist = 0
        total_svm = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            res = run_detection_frame(frame, model_name, detect_mode)
            out.write(frame)
            
            if frame_count == 0:
                cv2.imwrite(str(cover_path), frame)
            
            total_lux += res["lux_value"]
            total_uniformity += res["uniformity_score"]
            total_color_temp += res["color_temp"]
            total_dist += res["distance_cm"]
            total_svm += float(res.get("svm_index", 0.0))
            if res["is_bad_posture"]:
                summary["bad_posture_count"] += 1
            
            frame_count += 1
            
        cap.release()
        out.release()
        
        if frame_count > 0:
            summary["total_frames"] = frame_count
            summary["avg_lux"] = round(total_lux / frame_count, 2)
            summary["avg_uniformity"] = round(total_uniformity / frame_count, 2)
            summary["avg_color_temp"] = round(total_color_temp / frame_count, 0)
            summary["avg_distance"] = round(total_dist / frame_count, 2)
            summary["avg_svm_index"] = round(total_svm / frame_count, 3)
            summary["svm_index"] = summary["avg_svm_index"]
            
    # Simple risk assessment
    if summary["bad_posture_count"] > (summary["total_frames"] * 0.3):
        summary["risk_level"] = "High"
    elif summary["bad_posture_count"] > 0:
        summary["risk_level"] = "Medium"

    return output_path, cover_path, summary
