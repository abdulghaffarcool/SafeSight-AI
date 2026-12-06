
from pathlib import Path

import cv2
from ultralytics import YOLO


class PersonDetector:
    """Detect people in images using a pretrained YOLO model."""

    def __init__(self, model_path: str = "yolo11n.pt"):
        self.model = YOLO(model_path)

    def detect(self, image_path: str, output_path: str) -> dict:
        image = Path(image_path)
        output = Path(output_path)

        if not image.is_file():
            raise FileNotFoundError(f"Image not found: {image}")

        output.parent.mkdir(parents=True, exist_ok=True)

        results = self.model.predict(
            source=str(image),
            classes=[0],       # COCO class 0 = person
            device="cpu",
            verbose=False
        )

        result = results[0]
        annotated_image = result.plot()

        if not cv2.imwrite(str(output), annotated_image):
            raise RuntimeError(f"Could not save image: {output}")

        detections = []

        if result.boxes is not None:
            for box in result.boxes:
                detections.append({
                    "class": "person",
                    "confidence": round(float(box.conf[0]), 4),
                    "bounding_box": [
                        round(float(value), 2)
                        for value in box.xyxy[0].tolist()
                    ]
                })

        return {
            "image": str(image),
            "output": str(output),
            "detection_count": len(detections),
            "detections": detections
        }
