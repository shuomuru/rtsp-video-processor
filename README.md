# RTSP Video Stream Processing Toolkit

一个基于 Python + OpenCV + FFmpeg 的实时视频流处理工具集，支持灰度转换、姿态识别和 AI 视觉分析。

## 功能特性

| 文件 | 功能描述 |
|------|----------|
| `1.py` | 灰度视频流处理 - 将 RTSP 输入流转换为灰度并推送到输出流 |
| `2.py` | YOLOv8 姿态识别 - 实时人体姿态检测与可视化 |
| `3.py` | AI 视觉分析 - 基于 SiliconFlow API 的智能画面描述 |

## 环境要求

- Python 3.8+
- OpenCV (`cv2`)
- FFmpeg
- Ultralytics (YOLOv8)
- OpenAI SDK
- PIL (Pillow)

## 安装依赖

```bash
pip install opencv-python ultralytics openai pillow
```

## FFmpeg 配置

项目依赖 FFmpeg 进行视频编解码，请确保已安装 FFmpeg 并修改代码中的路径：

```python
# 修改 1.py, 2.py 中的 FFmpeg 路径
r"E:\moodel\ffmpeg-7.0.2-full_build\ffmpeg-7.0.2-full_build\bin\ffmpeg.exe"
```

## 使用方法

### 1. 灰度视频流处理 (1.py)

将输入的 RTSP 视频流转换为灰度并推送到输出地址：

```bash
python 1.py
```

- 输入流: `rtsp://127.0.0.1:25544/input`
- 输出流: `rtsp://127.0.0.1:25544/output`

### 2. YOLOv8 姿态识别 (2.py)

实时检测视频中的人体姿态：

```bash
python 2.py
```

- 自动加载 `yolov8s-pose.pt` 模型
- 在视频流上绘制骨骼关键点
- 支持彩色视频输出

### 3. AI 视觉分析 (3.py)

使用大语言模型分析视频画面内容：

```bash
python 3.py
```

**配置 API Key：**

在 `3.py` 中设置你的 SiliconFlow API Key：

```python
client = OpenAI(
    api_key="your-api-key-here",
    base_url="https://api.siliconflow.cn/v1",
    timeout=180
)
```

**默认模型：** `Qwen/Qwen3-VL-8B-Instruct`

**功能特点：**
- 每 90 帧自动提交一次 AI 分析
- 图像压缩优化（320x180, JPEG quality=20）
- 自动重连机制
- 多线程处理

## 项目结构

```
.
├── 1.py              # 灰度处理
├── 2.py              # 姿态识别
├── 3.py              # AI 视觉分析
├── yolov8s-pose.pt   # YOLOv8 姿态检测模型
└── README.md         # 项目说明
```

## 配置说明

### RTSP 流地址

默认使用本地 EasyDarwin 服务器，可根据需要修改：

```python
rtsp_input_url = "rtsp://127.0.0.1:25544/input"
rtsp_output_url = "rtsp://127.0.0.1:25544/output"
```

### 视频参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| 分辨率 | 854x356 | 输入视频尺寸 |
| 帧率 | 23.976 | 输出帧率 (2.py) |
| CRF | 28 | 视频质量 (越小越好) |
| 预设 | ultrafast | 编码速度 |

## 快捷键

在 `3.py` 运行界面中：
- `q` - 退出程序

## 注意事项

1. 确保 RTSP 服务器（如 EasyDarwin）已启动
2. FFmpeg 路径需要根据实际安装位置修改
3. AI 分析功能需要有效的 SiliconFlow API Key
4. 建议使用 GPU 加速 YOLOv8 推理以获得更好性能

## 依赖项目

- [OpenCV](https://opencv.org/) - 计算机视觉库
- [FFmpeg](https://ffmpeg.org/) - 多媒体处理框架
- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) - 目标检测与姿态估计
- [SiliconFlow](https://siliconflow.cn/) - 大模型 API 服务

## License

MIT License
