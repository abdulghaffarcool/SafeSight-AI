
from collections import Counter
from pathlib import Path

import cv2
from ultralytics import YOLO

class PPEDetector:
    """Detect PPE equipment and potential PPE violations using YOLO."""

    VIOLATION_CLASSES = {
        "no_helmet",
        "no_goggle",
        "no_gloves",
        "no_boots",
        "no_vest",
    }

    def __init__(
        self,
        model_path: str | None = None,
        confidence: float = 0.25,
        device: str = "cpu",
    ):
        project_root = Path(__file__).resolve().parents[3]

        self.model_path = (
            Path(model_path)
            if model_path
            else project_root / "models" / "ppe" / "best.pt"
        )

        if not self.model_path.is_absolute():
            self.model_path = project_root / self.model_path

        if not self.model_path.is_file():
            raise FileNotFoundError(
                f"PPE model not found: {self.model_path}"
            )

        self.confidence = confidence
        self.device = device
        self.model = YOLO(str(self.model_path))

    def detect(self, image_path: str, output_path: str) -> dict:
        image = Path(image_path)
        output = Path(output_path)

        if not image.is_file():
            raise FileNotFoundError(f"Image not found: {image}")

        output.parent.mkdir(parents=True, exist_ok=True)

        results = self.model.predict(
            source=str(image),
            conf=self.confidence,
            device=self.device,
            verbose=False,
        )

        result = results[0]
        annotated_image = result.plot()

        if not cv2.imwrite(str(output), annotated_image):
            raise RuntimeError(f"Could not save annotated image: {output}")

        detections = []

        if result.boxes is not None:
            for box in result.boxes:
                class_id = int(box.cls.item())
                class_name = self.model.names[class_id]

                detections.append({
                    "class_id": class_id,
                    "class_name": class_name,
                    "confidence": round(float(box.conf.item()), 4),
                    "bounding_box": [
                        round(float(value), 2)
                        for value in box.xyxy[0].tolist()
                    ],
                })

        class_counts = Counter(
            detection["class_name"] for detection in detections
        )

        violation_counts = {
            name: count
            for name, count in class_counts.items()
            if name in self.VIOLATION_CLASSES
        }

        height, width = result.orig_shape

        return {
            "image": str(image),
            "output": str(output),
            "image_width": width,
            "image_height": height,
            "detection_count": len(detections),
            "potential_violation_count": sum(violation_counts.values()),
            "class_counts": dict(class_counts),
            "potential_violations": violation_counts,
            "detections": detections,
        }
