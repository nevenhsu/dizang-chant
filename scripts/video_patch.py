# 補掉片段裡固定位置的小瑕疵（例如畫面 4 菩薩頭頂的一條短直線）：每一格的方框內，每一列用方框左右兩側的顏色線性補平，邊緣 2 px 柔和過渡。
# 適合「直的、細的、位置不動」的瑕疵；會動或大塊的要修靜止圖再重生成。
# 用法：python scripts/video_patch.py IN.mp4 OUT.mp4 x0 x1 y0 y1   （1080p 像素，含 x0..x1、y0..y1）
import subprocess, sys
import numpy as np

ACC = "scale=flags=accurate_rnd+full_chroma_int"


def main():
    src, dst = sys.argv[1], sys.argv[2]
    x0, x1, y0, y1 = map(int, sys.argv[3:7])
    W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "csv=p=0", src],
                                   capture_output=True, text=True).stdout.strip().split(","))
    n = W * H * 3
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", ACC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", "24", "-i", "-", "-vf", ACC, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst],
                           stdin=subprocess.PIPE)
    w = np.linspace(0, 1, x1 - x0 + 3)[1:-1][None, :, None]          # 左→右的比例
    # 柔和邊：方框外圍 2 px 漸變
    fy = np.minimum(np.arange(y1 - y0 + 1) + 1, np.arange(y1 - y0 + 1)[::-1] + 1)
    fx = np.minimum(np.arange(x1 - x0 + 1) + 1, np.arange(x1 - x0 + 1)[::-1] + 1)
    a = np.clip(np.minimum(fy[:, None], fx[None, :]) / 3, 0, 1)[:, :, None]
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
        L = f[y0:y1 + 1, x0 - 1:x0]; R = f[y0:y1 + 1, x1 + 1:x1 + 2]
        fill = L * (1 - w) + R * w
        box = f[y0:y1 + 1, x0:x1 + 1]
        f[y0:y1 + 1, x0:x1 + 1] = box * (1 - a) + fill * a
        enc.stdin.write(np.clip(f + 0.5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()


if __name__ == "__main__":
    main()
