"""Common constants shared across API (FastAPI) and inference pipeline.

Keep this module lightweight to avoid heavy imports in request paths.
"""

from enum import Enum


class DetectMode(str, Enum):
    """Detection routing modes.

    - ALL: run the combined pipeline
    - LIGHT: pure OpenCV metrics, no YOLO
    - DISTANCE: YOLO boxes only, compute distance + close-distance flag
    - POSTURE: posture-only model, compute head tilt
    """

    ALL = "ALL"
    LIGHT = "LIGHT"
    DISTANCE = "DISTANCE"
    POSTURE = "POSTURE"

