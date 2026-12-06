import json

from app.cv.detector import PersonDetector


if __name__ == "__main__":
    detector = PersonDetector()

    result = detector.detect(
        image_path="sample-data/images/bus.jpg",
        output_path="sample-data/expected-results/person-detection.jpg"
    )

    print(json.dumps(result, indent=4))
