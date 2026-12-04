"""YOLOv8 object detection for images, videos, and the live webcam."""
import os
from collections import Counter

import cv2

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "yolov8n.pt")
_model = None
CUSTOM_MODEL_PATH = os.path.join(BASE_DIR, "custom-yolo.pt")

COCO_CATEGORIES = (
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train",
    "truck", "boat", "traffic light", "fire hydrant", "stop sign",
    "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep",
    "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
    "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard",
    "sports ball", "kite", "baseball bat", "baseball glove", "skateboard",
    "surfboard", "tennis racket", "bottle", "wine glass", "cup", "fork",
    "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
    "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
    "couch", "potted plant", "bed", "dining table", "toilet", "tv",
    "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave",
    "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase",
    "scissors", "teddy bear", "hair drier", "toothbrush",
)

FRUIT_CATEGORIES = {
    "banana", "apple", "orange", "broccoli", "carrot",
}
COUNTABLE_CATEGORIES = {
    "person", "bicycle", "bike", "car",
    "coin", "coins", *FRUIT_CATEGORIES,
}


def normalize_category(name):
    """Use stable, readable category names for counts and reports."""
    if not name:
        return "unidentified object"
    name = " ".join(str(name).strip().lower().replace("_", " ").split())
    if name == "bike":
        return "bicycle"
    if name == "object":
        return "unidentified object"
    return name


def is_countable_category(name):
    name = normalize_category(name)
    return name in COUNTABLE_CATEGORIES


def category_matches(name, category):
    if not category or category == "all":
        return True
    return normalize_category(name) == normalize_category(category)


def deduplicate_detections(detections):
    """Remove overlapping duplicate boxes, keeping the best confidence."""
    kept = []
    ranked = sorted(detections, key=lambda item: item["confidence"], reverse=True)
    for candidate in ranked:
        box = candidate["box"]
        duplicate = False
        for existing in kept:
            if _box_overlap(box, existing["box"]) > 0.55:
                duplicate = True
                break
        if not duplicate:
            kept.append(candidate)
    return kept


def _load_model():
    global _model
    if _model is None:
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError(
                "YOLO support is not installed. Install requirements.txt."
            ) from exc
        selected_model = CUSTOM_MODEL_PATH if os.path.isfile(CUSTOM_MODEL_PATH) else MODEL_PATH
        if not os.path.isfile(selected_model):
            raise RuntimeError("A YOLO model file was not found.")
        _model = YOLO(selected_model)
    return _model


def reload_model():
    global _model
    _model = None


def detect_objects(frame, conf=0.5, category=None):
    """Return (name, confidence, x1, y1, x2, y2) detections."""
    model = _load_model()
    result = model.predict(frame, conf=conf, verbose=False)[0]
    detections = []
    names = result.names
    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls.item())
            detections.append({
                "name": normalize_category(names[class_id]),
                "confidence": float(box.conf.item()),
                "box": tuple(int(value) for value in box.xyxy[0].tolist()),
            })

    detections = _add_generic_detections(frame, detections)
    detections = deduplicate_detections(detections)
    detections = [
        item for item in detections
        if is_countable_category(item["name"])
    ]
    detections = [
        item for item in detections
        if is_countable_category(item["name"])
    ]
    if category and category != "all":
        detections = [
            item for item in detections
            if category_matches(item["name"], category)
        ]
    return detections


def _intersection_area(box_a, box_b):
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    overlap_width = max(0, min(ax2, bx2) - max(ax1, bx1))
    overlap_height = max(0, min(ay2, by2) - max(ay1, by1))
    return overlap_width * overlap_height


def _box_overlap(box_a, box_b):
    overlap = _intersection_area(box_a, box_b)
    area_a = max(1, (box_a[2] - box_a[0]) * (box_a[3] - box_a[1]))
    area_b = max(1, (box_b[2] - box_b[0]) * (box_b[3] - box_b[1]))
    return overlap / min(area_a, area_b)


def _add_generic_detections(frame, detections):
    """No generic fallback: only classes confirmed by YOLO are counted."""
    return detections


def draw_object_counts(frame, detections, counts=None, total=None, line_y=None):
    annotated = frame.copy()
    for detection in detections:
        x1, y1, x2, y2 = detection["box"]
        name = detection["name"]
        confidence = detection["confidence"]
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 220, 0), 2)
        label = f"{name} {confidence:.2f}"
        (label_width, label_height), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
        )
        cv2.rectangle(
            annotated, (x1, max(0, y1 - label_height - 8)),
            (x1 + label_width + 4, y1), (0, 0, 0), -1
        )
        cv2.putText(
            annotated, label, (x1 + 2, y1 - 5),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA
        )
    if line_y is not None:
        cv2.line(annotated, (0, line_y), (annotated.shape[1], line_y),
                 (0, 0, 255), 2)

    if counts is None:
        count = len(detections) if total is None else total
        summary = f"Objects: {count}"
    else:
        total = sum(counts.values()) if total is None else total
        summary = f"Objects: {total}"
        if counts:
            breakdown = "  ".join(f"{name}: {count}" for name, count in counts.items())
            summary = f"{summary}  {breakdown}"

    overlay = annotated.copy()
    cv2.rectangle(overlay, (0, 0), (min(700, annotated.shape[1]), 48), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, annotated, 0.4, 0, annotated)
    cv2.putText(annotated, summary, (12, 32), cv2.FONT_HERSHEY_SIMPLEX,
                0.65, (0, 255, 255), 2, cv2.LINE_AA)
    return annotated


def detect_image(input_path, output_path, conf=0.5, category=None):
    """Detect general objects in a still image. Returns (counts_dict, total)."""
    image = cv2.imread(input_path)
    if image is None:
        raise ValueError("The uploaded file is not a readable image.")
    detections = detect_objects(image, conf, category)
    counts = dict(Counter(d["name"] for d in detections))
    if not cv2.imwrite(output_path, draw_object_counts(image, detections, counts)):
        raise RuntimeError("Could not save the annotated result image.")
    return counts, sum(counts.values())


def _open_writer(path, fps, size):
    for codec in ("avc1", "mp4v"):
        writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*codec), fps, size)
        if writer.isOpened():
            return writer
        writer.release()
    raise RuntimeError("Could not open a video writer for the output file.")


def process_video(input_path, output_path, conf=0.5, mode="unique",
                  line_ratio=0.5, category=None):
    """Count tracked objects, or objects crossing a horizontal line."""
    if mode not in ("unique", "line"):
        raise ValueError("Counting mode must be 'unique' or 'line'.")
    if not 0.0 <= line_ratio <= 1.0:
        raise ValueError("Line position must be between 0 and 1.")

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise ValueError("Cannot open the uploaded video.")

    writer = None
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        fps = fps if fps and 1 <= fps <= 120 else 25
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if width <= 0 or height <= 0:
            raise ValueError("The uploaded video has invalid dimensions.")
        writer = _open_writer(output_path, fps, (width, height))
        line_y = int(height * line_ratio)

        model = _load_model()
        track_counts = {}
        crossed_tracks = set()
        frame_number = 0
        previous_positions = {}
        generic_tracks = {}
        next_generic_track_id = -1

        while True:
            ok, frame = cap.read()
            if not ok:
                break
            result = model.track(
                frame, conf=conf, persist=True, tracker="bytetrack.yaml", verbose=False
            )[0]
            detections = []
            names = result.names
            if result.boxes is not None:
                for box in result.boxes:
                    class_id = int(box.cls.item())
                    x1, y1, x2, y2 = tuple(int(value) for value in box.xyxy[0].tolist())
                    track_id = int(box.id.item()) if box.id is not None else None
                    name = normalize_category(names[class_id])
                    if not category_matches(name, category):
                        continue
                    detections.append({
                        "name": name,
                        "confidence": float(box.conf.item()),
                        "box": (x1, y1, x2, y2),
                        "track_id": track_id,
                    })

                    if track_id is not None:
                        center_y = (y1 + y2) // 2
                        old_y = previous_positions.get(track_id)
                        if mode == "unique":
                            track_counts.setdefault(track_id, name)
                        elif old_y is not None and (
                            (old_y < line_y <= center_y) or
                            (old_y >= line_y > center_y)
                        ):
                            crossed_tracks.add(track_id)
                            track_counts.setdefault(track_id, name)
                        elif old_y is None and center_y == line_y:
                            crossed_tracks.add(track_id)
                            track_counts.setdefault(track_id, name)
                        previous_positions[track_id] = center_y

            detections = _add_generic_detections(frame, detections)
            for detection in detections:
                if "track_id" in detection:
                    continue

                x1, y1, x2, y2 = detection["box"]
                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2
                match_id = None
                match_distance = float("inf")
                stale_ids = []
                for track_id, (old_x, old_y, old_frame) in generic_tracks.items():
                    if frame_number - old_frame > 12:
                        stale_ids.append(track_id)
                        continue
                    distance = ((center_x - old_x) ** 2 + (center_y - old_y) ** 2) ** 0.5
                    if distance < match_distance:
                        match_distance = distance
                        match_id = track_id
                for track_id in stale_ids:
                    generic_tracks.pop(track_id, None)

                if match_id is None or match_distance > max(40, (x2 - x1) * 0.8):
                    match_id = next_generic_track_id
                    next_generic_track_id -= 1
                    generic_tracks[match_id] = (center_x, center_y, frame_number)

                    if mode == "line" and abs(center_y - line_y) <= max(5, (y2 - y1) // 4):
                        crossed_tracks.add(match_id)
                        track_counts.setdefault(match_id, detection["name"])
                else:
                    old_x, old_y, _ = generic_tracks[match_id]
                    generic_tracks[match_id] = (center_x, center_y, frame_number)
                    if mode == "line" and (
                        (old_y < line_y <= center_y) or
                        (old_y >= line_y > center_y)
                    ):
                        crossed_tracks.add(match_id)
                        track_counts.setdefault(match_id, detection["name"])

                if mode == "unique":
                    track_counts.setdefault(match_id, detection["name"])

            if mode == "unique":
                counts = dict(Counter(track_counts.values()))
            else:
                counts = dict(Counter(
                    track_counts[track_id] for track_id in crossed_tracks
                ))
            total = sum(counts.values())
            writer.write(draw_object_counts(
                frame, detections, counts, total,
                line_y if mode == "line" else None
            ))
            frame_number += 1

        if frame_number == 0:
            raise ValueError("The uploaded video contains no readable frames.")
        if mode == "unique":
            counts = dict(Counter(track_counts.values()))
        else:
            counts = dict(Counter(track_counts[track_id] for track_id in crossed_tracks))
        return counts, sum(counts.values())
    finally:
        cap.release()
        if writer is not None:
            writer.release()


def live_frames(conf=0.5, camera=0, category=None):
    cap = cv2.VideoCapture(camera, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(camera)
    try:
        if not cap.isOpened():
            raise RuntimeError("Could not open the webcam. Check its connection and permissions.")
        while True:
            ok, frame = cap.read()
            if not ok:
                raise RuntimeError("Could not read a frame from the webcam.")
            detections = detect_objects(frame, conf, category)
            counts = dict(Counter(d["name"] for d in detections))
            annotated = draw_object_counts(frame, detections, counts)
            ok, buffer = cv2.imencode(".jpg", annotated)
            if not ok:
                raise RuntimeError("Could not encode the webcam frame.")
            yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
                   + buffer.tobytes() + b"\r\n")
    finally:
        cap.release()
