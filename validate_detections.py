
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
from pyexpat import model

import cv2
from ultralytics import YOLO
from frame_reader import FPS, read_frames

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "models" / "MDV6-yolov10-e-1280.pt"
OUTPUT_DIR = ROOT / "frames"

CONFIDENCE = 0.5
SAVE_CROPS = True
SHOW_PREVIEW = False

# Save the image to the specified path, creating parent directories if necessary
def save_image(path, image):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), image):
        raise OSError(f"Failed to write image to {path}")

def main():
    # Check if the model file exists, and if not, list available models
    if not MODEL_PATH.is_file():
        available_models = sorted(p.name for p in MODEL_PATH.parent.glob("*.pt"))
        raise SystemExit(f"Model file not found: {MODEL_PATH}\n"
                        f"Available models: {', '.join(available_models)}")

    # Load the YOLO model and identify animal classes
    model = YOLO(str(MODEL_PATH))
    animal_ids = [ index for index, name in model.names.items()
                            if name.lower() in {"animal", "animals"}]

    # Check if any animal classes were found in the model names
    if not animal_ids:
        raise SystemExit(f"No animal class found in model names: {model.names}")

    # Create a unique scene name based on the current UTC time
    scene_name = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M-%S")
    tracks = {}
    saved_crops = []
    best_result = None
    best_rank = (0,0.0)
    best_frame_number = None

    print(f"Validating detections using model: {MODEL_PATH.name}")

    # Read frames from the video source and process them
    with closing(read_frames()) as frames:
        for frame_number, frame in frames:
            elapsed = (frame_number -1) / FPS

            # Track animals in the frame
            result = model.track(
                source=frame, # frame to track
                persist=True, # keep track of objects across frames
                show=SHOW_PREVIEW, # show the frame with detections
                tracker="bytetrack.yaml", # tracker configuration file
                classes=animal_ids, # only track animals
                conf=CONFIDENCE, # minimum confidence for detections
                device="cpu", # use CPU for inference
                verbose=False # suppress verbose output
            )[0]

            # Display the frame with detections if requested
            if SHOW_PREVIEW:
                cv2.imshow("Wild AI", result.plot())
                if cv2.waitKey(1) == 27:  # ESC
                    cv2.destroyAllWindows()
                    return

            # Check if any animals were detected in the frame
            boxes = result.boxes
            if boxes is None or len(boxes) == 0 or boxes.id is None:
                print(f"[{elapsed:.2f}s] Frame {frame_number}: No animals detected")
                continue

            # Extract detection information
            current_ids =boxes.id.int().tolist() 
            scores = boxes.conf.tolist() 
            coordinates = boxes.xyxy.tolist()
            new_ids = sorted(set(current_ids) - set(tracks.keys()))

            # Update tracks with new detections
            print(f"[{elapsed:.2f}s] Frame {frame_number}: Detected {len(current_ids)} animals, "
                f"New IDs: {new_ids}, Scores: {scores}")

            # Update the tracks dictionary with the current detections
            rank = (len(current_ids), sum(scores) / len(scores))
            if rank > best_rank:
                best_rank = rank
                best_result = result
                best_frame_number = frame_number

            height, width = frame.shape[:2] # Get the dimensions of the frame

            # Update the tracks dictionary with the current detections
            for track_id, score, box in zip(current_ids, scores, coordinates):
                if track_id not in tracks:
                    tracks[track_id] = {
                        "first_seen": frame_number,
                        "last_seen": frame_number,
                        "best_score": -1.0,
                        "crop": None
                    }

                # Update the last seen frame number for the track
                track = tracks[track_id]
                track["last_seen"] = frame_number

                # Save the crop of the animal if requested and if the score is better than the previous best score
                if not SAVE_CROPS or score <= track["best_score"]:
                    continue

                # Save the crop of the animal if requested and if the score is better than the previous best score
                x1, y1, x2, y2 = map(int, box)
                crop = frame[
                    max(0, y1):min(height, y2),
                    max(0, x1):min(width, x2)
                ]

                # Save the crop and update the best score for the track if the crop is not empty
                if crop.size:
                    track["crop"] = crop.copy()
                    track["best_score"] = score

    if SHOW_PREVIEW: 
        cv2.destroyAllWindows() 

    if best_result is None:
        print("No animals detected in any frame.")
        return

    summary_path = OUTPUT_DIR / "detections" / f"{scene_name}.jpg"
    save_image(summary_path, best_result.plot())

    print(f"Best frame: {best_frame_number}. frame")
    print(f"Maximum number of tracked animals: {best_rank[0]}")
    print(f"Summary: {summary_path}")

    for track_id, track in sorted(tracks.items()):
        print(
    f"ID {track_id} | "
    f"First frame: {track['first_seen']} | "
    f"Last frame: {track['last_seen']}"
)

        if track["crop"] is not None:
            filename = f"{scene_name}_animal_{track_id:02d}.jpg"
            crop_path = OUTPUT_DIR / "crops" / filename
            save_image(crop_path ,track["crop"])
            saved_crops.append(crop_path)
        return saved_crops

if __name__ == "__main__":
    main()
