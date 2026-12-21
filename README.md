# Fall detection with YOLOv8

Watches one or more cameras and raises an alert when a person stays on the ground, not on every single detection.

## Results

Measured on 450 test images that were not used for training (YOLOv8n, 60 epochs, 512 px). The included model is
quantized to 8 bits:

| Model | Precision | Recall | mAP50 | mAP50-95 | Size | CPU time |
|---|---|---|---|---|---|---|
| Original (ONNX) | 0.85 | 0.82 | 0.88 | 0.60 | 12 MB | 48 ms |
| **8-bit (included)** | 0.84 | 0.82 | 0.88 | 0.58 | 3.4 MB | 27 ms |

Quantization ranges were calibrated with 20 of these images, without using their labels.

These numbers are per image. The full alert logic still needs to be measured on continuous video.

## How it works

- Each live camera is read in its own thread, uses the latest frame and reconnects by itself.
- A fall must persist for 1.5 seconds before it triggers `ALERT`. Gaps of up to 0.4 seconds are tolerated.
- The alarm clears after 3 seconds without detections.
- Events are saved to `events.csv` with date, camera and state.

## Usage

```bash
pip install -r requirements.txt

python detect_falls.py 0                                   # webcam
python detect_falls.py video.mp4
python detect_falls.py http://CAMERA_IP:8080/video 0       # several cameras
python -m pytest                                           # tests
```

## Limitations

- About 1 in 5 falls in the test images is missed, so it must not be the only safety measure.
- A person lying down to rest or exercise can trigger an alert.
- Ask for consent before monitoring people. Only events are stored, not video.

## Dataset and license

[Fall Detection](https://universe.roboflow.com/yolov8-qwyxm/fall-detection-ca3o8-agt7u/dataset/1) from Roboflow
Universe, CC BY 4.0. The images are not included. YOLOv8 is distributed by Ultralytics under AGPL-3.0.

## Author

Esdras Cruz Cruzado, [LinkedIn](https://www.linkedin.com/in/esdras-cruz-ia)
