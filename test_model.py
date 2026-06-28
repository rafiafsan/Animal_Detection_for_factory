
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
from ultralytics import YOLO
import os
from datetime import datetime
import time

# Load YOLO model
model = YOLO("yolo26n.pt")
model.to("cpu")

# Target animal classes
TARGET_CLASSES = {"cat", "dog", "sheep", "goat", "cow"}

# Identify and rename target classes to "animal" for generic labeling
ANIMAL_CLASS_IDS = set()
for class_id, class_name in model.names.items():
    if class_name.lower() in TARGET_CLASSES:
        ANIMAL_CLASS_IDS.add(class_id)
        model.names[class_id] = "animal"

# Single video file path
VIDEO_PATH = r"C:/Users/USER/Desktop/Animal Detection/Videos/dog1.mp4"

# Screenshot save directory
SCREENSHOT_DIR = "Screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# Save screenshot every X seconds
SCREENSHOT_INTERVAL = 10
MIN_CONFIDENCE = 0.85
CONSISTENT_FRAMES = 6


def save_screenshot(frame, detected_classes, video_name):

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]

    class_str = "_".join(sorted(detected_classes))

    filename = f"{timestamp}_{video_name}_{class_str}.jpg"

    filepath = os.path.join(SCREENSHOT_DIR, filename)

    cv2.imwrite(filepath, frame)

    print(f"[+] Screenshot saved: {filename}")


def process_video(video_path):

    video_name = os.path.splitext(os.path.basename(video_path))[0]

    print(f"\nProcessing video: {video_name}")

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"[-] Failed to open video: {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        fps = 25

    print(f"FPS: {fps}")

    frame_count = 0

    last_screenshot_time = time.time()
    consecutive_detections = 0

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            print(f"[+] Finished processing: {video_name}")
            break

        frame_count += 1

        try:
            results = model.track(
                source=frame,
                persist=True,
                tracker="bytetrack.yaml",
                conf=0.20,
                verbose=False,
                device="cpu",
            )

        except RuntimeError as e:
            print(f"Error on frame {frame_count}: {e}")
            continue

        annotated_frame = results[0].plot()

        # Save screenshot if target animal detected with high confidence and consistency
        high_conf_detected = False
        detected_target_classes = set()
        if results[0].boxes is not None:
            for box in results[0].boxes:
                class_id = int(box.cls[0])
                conf = float(box.conf[0])
                
                if class_id in ANIMAL_CLASS_IDS:
                    detected_target_classes.add("animal")
                    if conf > MIN_CONFIDENCE:
                        high_conf_detected = True

        if high_conf_detected:
            consecutive_detections += 1
        else:
            consecutive_detections = 0

        if consecutive_detections >= CONSISTENT_FRAMES:
            current_time = time.time()
            if current_time - last_screenshot_time >= SCREENSHOT_INTERVAL:
                save_screenshot(
                    annotated_frame,
                    detected_target_classes,
                    video_name
                )
                last_screenshot_time = current_time

        # Show detection window
        cv2.imshow(f"YOLO Detection - {video_name}", annotated_frame)

        # Press q to quit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("[+] Exiting...")
            break

    cap.release()
    cv2.destroyAllWindows()

    print(f"Frames processed: {frame_count}")


def main():

    # Check if video exists
    if not os.path.isfile(VIDEO_PATH):
        print(f"[-] Video file not found: {VIDEO_PATH}")
        return

    print(f"[+] Video found: {VIDEO_PATH}")

    # Process single video
    process_video(VIDEO_PATH)


if __name__ == "__main__":
    main()

