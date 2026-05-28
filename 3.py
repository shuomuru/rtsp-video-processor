# ===================== 导入 =====================
from openai import OpenAI

import cv2
import base64
import threading
import queue
import time
import io

from PIL import Image

# ===================== SiliconFlow 配置 =====================
client = OpenAI(
    api_key="",

    # 注意：不要带 /chat/completions
    base_url="https://api.siliconflow.cn/v1",

    # 视觉模型
    timeout=180
)

MODEL_NAME = "Qwen/Qwen3-VL-8B-Instruct"

# ===================== 全局变量 =====================
latest_frame = None

frame_lock = threading.Lock()

ai_queue = queue.Queue(maxsize=1)

running = True

# ===================== 图像压缩 =====================
def frame_to_base64(frame):

    try:
        # 大幅缩小
        frame = cv2.resize(frame, (320, 180))

        # BGR -> RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        pil_img = Image.fromarray(rgb)

        buffer = io.BytesIO()

        # 强压缩
        pil_img.save(
            buffer,
            format="JPEG",
            quality=20
        )

        img_str = base64.b64encode(
            buffer.getvalue()
        ).decode()

        return f"data:image/jpeg;base64,{img_str}"

    except Exception as e:

        print("❌ 图片编码失败:", e)

        return None


# ===================== AI识别 =====================
def ask_ai(frame):

    try:

        b64 = frame_to_base64(frame)

        if not b64:
            return "图片编码失败"

        response = client.chat.completions.create(

            model=MODEL_NAME,

            messages=[
                {
                    "role": "user",
                    "content": [

                        {
                            "type": "text",
                            "text": "描述画面"
                        },

                        {
                            "type": "image_url",
                            "image_url": {
                                "url": b64
                            }
                        }
                    ]
                }
            ],

            max_tokens=128
        )

        return response.choices[0].message.content

    except Exception as e:

        return f"❌ AI错误: {e}"


# ===================== AI线程 =====================
def ai_worker():

    global running

    while running:

        try:

            frame = ai_queue.get(timeout=1)

        except queue.Empty:
            continue

        print("\n🤖 AI正在分析画面...")

        result = ask_ai(frame)

        print("=" * 60)
        print("AI识别结果：")
        print(result)
        print("=" * 60)


# ===================== RTSP读取 =====================
def recognize_rtsp():

    global latest_frame
    global running

    rtsp_url = "rtsp://127.0.0.1:25544/input"

    print("正在连接 RTSP:")
    print(rtsp_url)

    # FFMPEG模式
    cap = cv2.VideoCapture(
        rtsp_url,
        cv2.CAP_FFMPEG
    )

    # 降低缓冲
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not cap.isOpened():

        print("❌ RTSP连接失败")

        return

    print("✅ RTSP连接成功")

    # 启动AI线程
    threading.Thread(
        target=ai_worker,
        daemon=True
    ).start()

    frame_count = 0

    analyze_interval = 90

    last_result = "等待AI分析..."

    while running:

        ret, frame = cap.read()

        # ===================== 自动重连 =====================
        if not ret:

            print("⚠️ RTSP断开，正在重连...")

            cap.release()

            time.sleep(2)

            cap = cv2.VideoCapture(
                rtsp_url,
                cv2.CAP_FFMPEG
            )

            continue

        # 保存最新帧
        with frame_lock:
            latest_frame = frame.copy()

        # ===================== 提交AI任务 =====================
        if frame_count % analyze_interval == 0:

            if ai_queue.empty():

                ai_queue.put(frame.copy())

                print(f"\n📷 已提交第 {frame_count} 帧进行AI识别")

        # ===================== 显示视频 =====================
        cv2.putText(
            frame,
            "RTSP AI Vision Running",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.imshow(
            "RTSP AI Vision",
            frame
        )

        frame_count += 1

        key = cv2.waitKey(1)

        # q退出
        if key & 0xFF == ord('q'):

            running = False

            break

    cap.release()

    cv2.destroyAllWindows()

    print("程序已退出")


# ===================== 主程序 =====================
if __name__ == "__main__":

    recognize_rtsp()