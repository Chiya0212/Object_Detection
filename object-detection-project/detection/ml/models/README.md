# OpenCV DNN weights

The `opencv_dnn` detection backend loads YOLO from raw weight/config files using
OpenCV's DNN module (no PyTorch required). Drop the following files here:

- `yolov4.weights`  — pre-trained Darknet weights
- `yolov4.cfg`      — network config matching the weights
- `coco.names`      — one class name per line (80 COCO classes)

Download examples:

```bash
# Weights + config (YOLOv4)
wget https://github.com/AlexeyAB/darknet/releases/download/yolov4/yolov4.weights
wget https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov4.cfg
wget https://raw.githubusercontent.com/AlexeyAB/darknet/master/data/coco.names
```

The `yolov8` and `yolov5` backends download their weights automatically on first
run, so this folder is only needed if you select the OpenCV DNN backend.
