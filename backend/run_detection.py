
import json

from app.cv.detector import PPEDetector

if __name__ == "__main__":
    detector = PPEDetector(
        confidence=0.25,
        device="cpu",
    )

    result = detector.detect(
        image_path="sample-data/images/bus.jpg",
        output_path="sample-data/expected-results/ppe-detection.jpg",
    )

    print(json.dumps(result, indent=4))
