"""Se vigilan una o varias cámaras y se avisa cuando una persona permanece caída."""
import argparse
import csv
import threading
import time
from datetime import datetime

import cv2
from ultralytics import YOLO

from alarm import FallAlarm


class Camera:
    """Se lee en un hilo aparte para usar siempre el último fotograma y reconectar solo."""

    def __init__(self, name: str, source: str):
        self.name = name
        self.source = int(source) if source.isdigit() else source
        self.live = source.isdigit() or "://" in source
        self.frame, self.stamp, self.done = None, 0.0, False
        self.alarm = FallAlarm()
        self.capture = None if self.live else cv2.VideoCapture(self.source)
        if self.live:
            threading.Thread(target=self._run, daemon=True).start()

    def _run(self) -> None:
        while not self.done:
            capture = cv2.VideoCapture(self.source)
            while capture.isOpened() and not self.done:
                ok, frame = capture.read()
                if not ok:
                    break
                self.frame, self.stamp = frame, time.monotonic()
            capture.release()
            time.sleep(1)

    def read(self):
        """Se entrega (fotograma, tiempo en segundos) o None si no hay uno nuevo."""
        if self.live:
            frame, self.frame = self.frame, None
            return None if frame is None else (frame, self.stamp)
        now = self.capture.get(cv2.CAP_PROP_POS_MSEC) / 1000
        ok, frame = self.capture.read()
        self.done = not ok
        return (frame, now) if ok else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", help="camera index, video file or stream URL")
    parser.add_argument("--weights", default="fall_int8.onnx")
    parser.add_argument("--conf", type=float, default=0.5)
    parser.add_argument("--log", default="events.csv")
    parser.add_argument("--no-window", action="store_true")
    args = parser.parse_args()

    model = YOLO(args.weights, task="detect")
    cameras = [Camera(f"cam{i}", s) for i, s in enumerate(args.sources)]
    with open(args.log, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        try:
            while not all(c.done for c in cameras):
                idle = True
                for camera in cameras:
                    item = None if camera.done else camera.read()
                    if item is None:
                        continue
                    idle = False
                    frame, now = item
                    result = model.predict(frame, conf=args.conf, imgsz=512, verbose=False)[0]
                    event = camera.alarm.update(len(result.boxes) > 0, now)
                    if event:
                        writer.writerow([datetime.now().isoformat(timespec="seconds"), camera.name, event])
                        file.flush()
                        print(f"[{event}] {camera.name}")
                    if not args.no_window:
                        view = result.plot()
                        if camera.alarm.active:
                            cv2.putText(view, "FALL CONFIRMED", (20, 50),
                                        cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 255), 3)
                        cv2.imshow(camera.name, view)
                if not args.no_window and cv2.waitKey(1) & 0xFF == ord("q"):
                    break
                if idle:
                    time.sleep(0.01)
        except KeyboardInterrupt:
            pass
        finally:
            for camera in cameras:
                camera.done = True
            if not args.no_window:
                cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
