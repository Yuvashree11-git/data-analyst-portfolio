"""OpenCV detection scaffold — recreated demo structure only.

The original MCA project classified engagement from annotated frames
with Python/OpenCV. This file shows the module structure such a
pipeline would use; it is NOT the original model, contains no trained
weights, and ships with no student images or video. Running it without
a camera/video input simply prints the pipeline stages.
"""
from __future__ import annotations

LABELS = ("active", "passive", "absent")


def classify_frame(frame) -> str:
    """Placeholder classifier.

    A real implementation would run face/pose detection (for example
    OpenCV Haar cascades or a DNN model) and map head pose / gaze /
    presence signals to active, passive or absent. Returning 'passive'
    here keeps the scaffold honest: no accuracy is claimed.
    """
    return "passive"


def run(source: str | None = None) -> None:
    try:
        import cv2  # optional dependency
    except ImportError:
        print("OpenCV not installed (pip install opencv-python). "
              "Pipeline: capture -> detect -> classify -> aggregate -> report.")
        return
    if not source:
        print(f"OpenCV {cv2.__version__} available. Pass a consented video "
              "path to run the scaffold; no sample student video is included.")
        return
    capture = cv2.VideoCapture(source)
    counts = {label: 0 for label in LABELS}
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        counts[classify_frame(frame)] += 1
    capture.release()
    print("Frame counts (scaffold classifier):", counts)


if __name__ == "__main__":
    run()
