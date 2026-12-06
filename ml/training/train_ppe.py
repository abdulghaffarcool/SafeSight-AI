import argparse
from pathlib import Path

from ultralytics import YOLO


DATASET_URL = (
    "https://github.com/ultralytics/assets/releases/"
    "download/v0.0.0/construction-ppe.zip"
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Train a YOLO26 model on the Construction-PPE dataset."
    )

    parser.add_argument("--model", default="yolo26n.pt")
    parser.add_argument("--data", default=DATASET_URL)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", default="0")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--project", default="runs/ppe")
    parser.add_argument("--name", default="construction-ppe-yolo26n")

    return parser.parse_args()


def main():
    args = parse_args()

    project_dir = Path(args.project)
    project_dir.mkdir(parents=True, exist_ok=True)

    print("Starting SafeSight-AI PPE model training")
    print(f"Model: {args.model}")
    print(f"Dataset: {args.data}")
    print(f"Epochs: {args.epochs}")
    print(f"Image size: {args.imgsz}")
    print(f"Batch size: {args.batch}")
    print(f"Device: {args.device}")

    model = YOLO(args.model)

    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=args.workers,
        project=str(project_dir),
        name=args.name,
        exist_ok=True,
        seed=42,
        deterministic=True,
        patience=20,
        plots=True,
        save=True,
    )

    best_model = project_dir / args.name / "weights" / "best.pt"

    print("\nTraining finished.")
    print(f"Best model expected at: {best_model}")


if __name__ == "__main__":
    main()
