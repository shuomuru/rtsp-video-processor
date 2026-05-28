import cv2
import subprocess
import numpy as np
from ultralytics import YOLO

# 流地址配置
rtsp_input_url = "rtsp://127.0.0.1:25544/input"
rtsp_output_url = "rtsp://127.0.0.1:25544/output"

# 加载姿态模型
model = YOLO(r"E:\moodel\ma\vdtui\yolov8s-pose.pt")

# ===================== 已修复：彩色推流 =====================
ffmpeg_cmd = [
    r"E:\moodel\ffmpeg-7.0.2-full_build\ffmpeg-7.0.2-full_build\bin\ffmpeg.exe",
    '-y',
    '-f', 'rawvideo',
    '-pix_fmt', 'bgr24',   # ✅ 这里改成 bgr24 彩色
    '-s', '854x356',
    '-r', '23.976',
    '-i', '-',
    '-c:v', 'libx264',
    '-preset', 'ultrafast',
    '-tune', 'zerolatency',
    '-crf', '28',
    '-threads', '4',
    '-f', 'rtsp',
    rtsp_output_url
]

# 打开拉流
cap = cv2.VideoCapture(rtsp_input_url)
if not cap.isOpened():
    print("无法打开输入RTSP流")
    exit()

# 启动ffmpeg进程
process = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

# 主循环
while True:
    ret, frame = cap.read()
    if not ret:
        print("流读取结束")
        break

    # YOLO 姿态识别
    results = model(frame, conf=0.3)
    draw_frame = results[0].plot()

    # 推彩色帧
    try:
        process.stdin.write(draw_frame.tobytes())
    except BrokenPipeError:
        print("FFmpeg推流断开")
        break

# 释放资源
cap.release()
cv2.destroyAllWindows()
if process.poll() is None:
    process.stdin.close()
    process.wait()