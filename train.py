"""Se entrena YOLOv8n y se evalúa con el conjunto de prueba."""
import argparse

from ultralytics import YOLO

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", help="data.yaml of the dataset")
    parser.add_argument("--epochs", type=int, default=60)
    parser.add_argument("--device", default=None)
    args = parser.parse_args()
    model = YOLO("yolov8n.pt")
    model.train(data=args.data, epochs=args.epochs, imgsz=512, batch=8, device=args.device)
    metrics = YOLO(model.trainer.best).val(data=args.data, split="test", imgsz=512, device=args.device)
    print(f"Test mAP50: {metrics.box.map50:.3f} | mAP50-95: {metrics.box.map:.3f}")
