# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
from ultralytics import YOLO
import os
from datetime import datetime
import time
import math
import numpy as np
from load_camera import get_cameras_from_db, is_camera_online, get_last_traverse_id, update_last_traverse_id


#make delay of 5 seconds

# Configuration
BATCH_SIZE = 2     # Number of cameras per batch
BATCH_TIME = 180    # Seconds to process each batch
SCREENSHOT_INTERVAL = 10
MIN_CONFIDENCE = 0.80
CONSISTENT_FRAMES = 4
TARGET_CLASSES = {"cat", "dog", "sheep", "goat", "cow", "hen", "rat", "duck", "frog", "bird", "snake"}

model = YOLO("yolo26n.pt")
model.to("cpu")

# Identify and rename target classes to "animal" for generic labeling
ANIMAL_CLASS_IDS = set()
for class_id, class_name in model.names.items():
    if class_name.lower() in TARGET_CLASSES:
        ANIMAL_CLASS_IDS.add(class_id)
        model.names[class_id] = "animal"

screenshot_dir = "Screenshots"
if not os.path.exists(screenshot_dir):
    os.makedirs(screenshot_dir)

def save_screenshot(frame, camera_id, camera_name):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
    filename = f"{camera_id}_{camera_name}_{timestamp}.jpg"
    filepath = os.path.join(screenshot_dir, filename)
    cv2.imwrite(filepath, frame)
    print(f"Screenshot saved: {filename}")
    return timestamp

def process_camera_batch(camera_batch, max_duration):
    num_requested = len(camera_batch)
    print(f"\n" + "=" * 60)
    print(f"Processing Batch of {num_requested} camera(s) for {max_duration} seconds:")
    for cam in camera_batch:
        print(f"  - {cam['camera_name']} (ID: {cam['id']})")
    print("=" * 60)

    cols = math.ceil(math.sqrt(BATCH_SIZE))
    rows = math.ceil(BATCH_SIZE / cols)

    if BATCH_SIZE <= 4:
        frame_w, frame_h = 640, 480
    elif BATCH_SIZE <= 9:
        frame_w, frame_h = 426, 320
    else:
        frame_w, frame_h = 320, 240

    caps = []
    active_cameras = []

    # Initialize cameras serially
    for cam in camera_batch:
        print(f"Loading camera: {cam['camera_name']}...")
        if is_camera_online(cam["rtsp"]):
            cap = cv2.VideoCapture(cam["rtsp"])
            if cap.isOpened():
                caps.append(cap)
                active_cameras.append(cam)
            else:
                print(f"Error: Could not open {cam['camera_name']}")
        else:
            print(f"Warning: {cam['camera_name']} is offline")

    if not caps:
        print("No active cameras in this batch.")
        return

    start_time = time.time()
    last_screenshot_times = [start_time - SCREENSHOT_INTERVAL] * len(caps)
    frame_counts = [0] * len(caps)
    screenshot_counts = [0] * len(caps)
    consecutive_detections = [0] * len(caps)

    print(f"Target classes: {', '.join(sorted(TARGET_CLASSES))}")
    print(f"Grid Layout: {rows}x{cols} (Frame Size: {frame_w}x{frame_h})")

    while (time.time() - start_time) < max_duration:
        frames = []
        
        for i, cap in enumerate(caps):
            ret, frame = cap.read()
            if not ret:
                # Use a black frame if stream is lost
                frames.append(np.zeros((frame_h, frame_w, 3), dtype=np.uint8))
            else:
                frames.append(cv2.resize(frame, (frame_w, frame_h)))
                frame_counts[i] += 1

        if not frames:
            break
  
        # Fill up to total grid slots (rows * cols) with black if batch/total is smaller
        while len(frames) < (rows * cols):
            frames.append(np.zeros((frame_h, frame_w, 3), dtype=np.uint8))

        try:
            # Batched inference
            results = model.track(
                source=frames,
                persist=True,
                tracker="bytetrack.yaml",
                conf=0.5,
                verbose=False,
                device="cpu",
            )
        except RuntimeError as e:
            print(f"Batch inference error: {e}")
            continue

        annotated_frames = []
        for i in range(len(frames)):
            res = results[i]
            ann_frame = res.plot()
            annotated_frames.append(ann_frame)

            #taking the class name identifying by class id and convert it to lower case
            if i < len(active_cameras):
                high_conf_detected = False
                
                if res.boxes is not None:
                    # Iterate through detected boxes to find high-confidence target classes
                    for box in res.boxes:
                        class_id = int(box.cls[0])
                        conf = float(box.conf[0])
                        
                        if class_id in ANIMAL_CLASS_IDS and conf > MIN_CONFIDENCE:
                            high_conf_detected = True
                            break # Found at least one high-confidence target

                if high_conf_detected:
                    consecutive_detections[i] += 1
                else:
                    consecutive_detections[i] = 0

                # Only trigger screenshot if detection is consistent for X frames
                if consecutive_detections[i] >= CONSISTENT_FRAMES:
                    current_time = time.time()
                    if current_time - last_screenshot_times[i] >= SCREENSHOT_INTERVAL:
                        save_screenshot(ann_frame, active_cameras[i]["id"], active_cameras[i]["camera_name"])
                        last_screenshot_times[i] = current_time
                        screenshot_counts[i] += 1

        # Construct Grid Dynamically
        grid_rows = []
        for r in range(rows):
            row_start = r * cols
            row_end = (r + 1) * cols
            row_frames = annotated_frames[row_start:row_end]
            grid_rows.append(np.hstack(row_frames))
        
        grid = np.vstack(grid_rows)

        # Add elapsed time and batch info to grid
        elapsed = int(time.time() - start_time)
        info_text = f"Batch Time: {elapsed}s / {max_duration}s | Batch Size: {BATCH_SIZE}"
        cv2.putText(grid, info_text, (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.imshow("Multi-Camera Detection Grid", grid)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("Quitting current batch...")
            break

    for cap in caps:
        cap.release()
    cv2.destroyAllWindows()

    print("\nBatch processing complete!")
    for i, cam in enumerate(active_cameras):
        print(f"  - {cam['camera_name']}: {frame_counts[i]} frames processed, {screenshot_counts[i]} screenshots saved")


def main():
    cameras = get_cameras_from_db()

    if not cameras:
        print("No cameras found in database")
        return

    print(f"\nFound {len(cameras)} camera(s) total.")

    # Resume from last saved traverse position
    last_id = get_last_traverse_id()
    if last_id is not None:
        # Find the index of the first camera whose id is strictly greater than last_id
        start_index = next(
            (i for i, cam in enumerate(cameras) if cam["id"] > last_id),
            None
        )
        if start_index is None:
            # All cameras have already been processed; wrap around from the beginning
            print(f"All cameras processed up to ID {last_id}. Wrapping around to the beginning.")
            start_index = 0
        else:
            print(f"Resuming from camera index {start_index} (last processed ID: {last_id}).")
    else:
        start_index = 0
        print("No previous traverse found. Starting from the beginning.")

    # Build the ordered processing sequence: from start_index to end, then wrap
    ordered_cameras = cameras[start_index:] + cameras[:start_index]

    # Process in batches, updating last_traverse_id after each batch
    for i in range(0, len(ordered_cameras), BATCH_SIZE):
        camera_batch = ordered_cameras[i : i + BATCH_SIZE]
        process_camera_batch(camera_batch, max_duration=BATCH_TIME)
        # Save the id of the last camera in this batch so we can resume next run
        last_processed_id = camera_batch[-1]["id"]
        update_last_traverse_id(last_processed_id)
        print(f"Saved last traverse ID: {last_processed_id}")


if __name__ == "__main__":
    main()
