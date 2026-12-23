"""OpenCV detection outline - recreated demo structure only.

The original MCA project used Python and OpenCV to classify
student engagement from annotated frames.

This file only shows the shape (structure) of such a program.
It is NOT the original model. It has no trained weights, and
it comes with no student images or video. No accuracy is
claimed anywhere in this file.

If you run it without a video, it simply prints the steps
of the pipeline.
"""

# The three labels used in the original project.
LABELS = ("active", "passive", "absent")


def classify_frame(frame):
    """Say if a student looks active, passive or absent.

    This is a placeholder (a stand-in). A real version would
    use OpenCV to find the face and check head position and
    gaze direction, then choose one of the three labels.

    For now it always returns "passive", so that nobody
    mistakes this outline for a working model.
    """
    return "passive"


def run(source=None):
    """Run the outline, if OpenCV and a video are available."""
    # OpenCV is optional. If it is not installed, just
    # explain the pipeline steps and stop.
    try:
        import cv2
    except ImportError:
        print("OpenCV is not installed (pip install opencv-python).")
        print("Pipeline steps: capture -> detect -> classify -> count -> report.")
        return

    if not source:
        print(f"OpenCV {cv2.__version__} is available.")
        print("Pass a video path (with consent) to run the outline.")
        print("No sample student video is included in this repo.")
        return

    # Count how many frames get each label.
    counts = {}
    for label in LABELS:
        counts[label] = 0

    video = cv2.VideoCapture(source)
    while True:
        # Read the next frame (one picture) from the video.
        got_frame, frame = video.read()
        if not got_frame:
            break  # no more frames, so stop
        label = classify_frame(frame)
        counts[label] = counts[label] + 1

    video.release()
    print("Frame counts (placeholder classifier):", counts)


if __name__ == "__main__":
    run()
