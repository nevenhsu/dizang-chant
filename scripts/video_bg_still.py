# 用靜止圖換掉 Seedance 畫壞的「不動的背景」，保留會動的部分（煙、葉子、光的明暗）。
#   做法：輸出 = 每一格 + 遮罩 ×（靜止圖 − 這段影片的時間中位數）
#   中位數就是 Seedance 畫出來的靜態背景（彎掉的光、亂掉的屋瓦）；每一格減掉它，剩下的只有會動的東西，
#   再加回靜止圖（final/ 已定稿的圖，光是直的、屋瓦整齊）。
# 用法：python scripts/video_bg_still.py k   → up/循環k-修背景.mp4
#   （畫面 2 曾用它把窗光換回拉直的靜止圖；後來畫面 2 改用修好的靜止圖重新生成，見 docs/VIDEO.md）
#   畫面 3：屋簷（Seedance 把屋瓦畫成波浪亂紋）
# 對位：影片是靜止圖直接拉成 16:9（不是裁切），再平移幾 px；平移量在遮罩範圍內用相位相關自動找。
# 顏色：遮罩範圍內每個顏色通道對齊平均和標準差（靜止圖 → 中位數），亮度、色調、對比跟影片一致。
import os, subprocess, sys
import numpy as np
from scipy import ndimage as nd
from paths import WORK

V = os.path.join(WORK, "img/video")
W, H = 1920, 1080
ACC = "scale=flags=accurate_rnd+full_chroma_int"
SCENES = {
    # 來源影片、靜止圖、遮罩矩形 (x0, y0, x1, y1)、羽化 px、要排除的遮罩
    3: ("up/循環3.mp4", "final/3-蓮花池.png", (680, 0, 1920, 300), 30, None),
}


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", ACC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    n = W * H * 3
    while len(b := p.stdout.read(n)) == n:
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def image(path, fmt="rgb24"):
    c = 3 if fmt == "rgb24" else 1
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}:flags=bicubic+{ACC[12:]}",
                        "-f", "rawvideo", "-pix_fmt", fmt, "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, c).astype(np.float32)


def mask(k):
    _, _, (x0, y0, x1, y1), f, ex = SCENES[k]
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1
    m = nd.gaussian_filter(m, f / 2)                          # 羽化，畫面邊緣那側不羽化（矩形貼邊時）
    if ex:
        e = image(os.path.join(V, ex), "gray")[..., 0] / 255
        m *= 1 - np.clip(nd.gaussian_filter(e, 8) * 1.5, 0, 1)
    return m


def shift_of(a, b, m):
    """a 相對 b 的平移（gy, gx），只看遮罩內的邊緣。"""
    def g(x):
        x = nd.gaussian_filter(x.mean(2), 2); return np.hypot(nd.sobel(x, 0), nd.sobel(x, 1)) * m
    F = np.fft.fft2(g(a)) * np.conj(np.fft.fft2(g(b)))
    r = np.real(np.fft.ifft2(F / (np.abs(F) + 1e-6)))
    i = np.unravel_index(r.argmax(), r.shape)
    return [x if x < n // 2 else x - n for x, n in zip(i, r.shape)]


def main():
    k = int(sys.argv[1])
    src, still, *_ = SCENES[k]
    src = os.path.join(V, src); dst = os.path.join(V, f"up/循環{k}-修背景.mp4")
    m = mask(k)
    med = np.median(np.stack([f for i, f in enumerate(frames(src)) if i % 3 == 0]), axis=0).astype(np.float32)
    s = image(os.path.join(V, still))
    dy, dx = shift_of(s, med, m)
    s = nd.shift(s, (-dy, -dx, 0), order=0, mode="nearest")   # 不用 roll：會把底部捲到頂端
    print(f"畫面 {k}：靜止圖平移 dx={-dx} dy={-dy}，對齊後再量 {shift_of(s, med, m)}")
    sel = m > 0.5
    for c in range(3):                                        # 每個通道線性對齊顏色
        x, y = s[..., c][sel], med[..., c][sel]
        a = y.std() / x.std(); b = y.mean() - a * x.mean()       # 對平均和標準差（線性回歸會把對比壓低）
        s[..., c] = s[..., c] * a + b
        print(f"  通道 {'RGB'[c]}：×{a:.3f} {b:+.1f}")
    d = (s - med) * m[..., None]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", "24", "-i", "-", "-vf", ACC, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst],
                           stdin=subprocess.PIPE)
    for f in frames(src):
        enc.stdin.write(np.clip(f + d + 0.5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(dst)


if __name__ == "__main__":
    main()
