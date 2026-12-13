# 開頭亮度曲線：從約 1/3 亮度平滑亮到全亮（11 秒），暗的時候飽和度低（VH，創作者確認）。
# 用法：python scripts/video_ramp.py IN.mp4 OUT.mp4 全亮亮度 [起始比例 0.35] [起始飽和度 0.35]
#   全亮亮度：畫面 1 循環的平均 RGB 亮度（0～255），開頭最後要接得上它。
# 一格一格串流處理（1080p 整段讀進記憶體會用掉約 9 GB）。輸出和輸入同尺寸。
# 現況：up/開頭.mp4 就是把這支做出的 720p「開頭-慢亮」拿去放大，build_video.py 不再呼叫它。
import subprocess, sys
import numpy as np

FPS, T = 24, 11.0
ACC = "scale=flags=accurate_rnd+full_chroma_int"   # 少了這個 rgb 來回一次會暗約 1.2


def main():
    src, out, full = sys.argv[1], sys.argv[2], float(sys.argv[3])
    start = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
    sat0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.35
    W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(","))
    n = W * H * 3
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", ACC,
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-vf", ACC, "-c:v", "libx264", "-crf", "14",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    wts = np.array([0.299, 0.587, 0.114], np.float32)
    i = 0
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        lum = f.mean()
        x = min(i / FPS / T, 1.0); s = x * x * (3 - 2 * x)
        tgt = full * (start + (1 - start) * s)
        g = tgt / max(lum, 1.0)
        if x >= 1.0:
            g = max(g, 1.0) if lum < tgt else 1.0
        f = f * min(g, 4.0)
        sat = sat0 + (1 - sat0) * s          # 暗的時候飽和度低，跟著亮度回到原本
        L = (f @ wts)[..., None]
        f = L + sat * (f - L)
        enc.stdin.write(np.clip(f + 0.5, 0, 255).astype(np.uint8).tobytes())
        i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"frames {i}")


if __name__ == "__main__":
    main()
