# 畫面 2 第一道窗光拉直：靜止圖裡這道光過了柱子就往下折（斜率 0.46 → 0.78），創作者要它照原本角度直直延伸到佛手。
# 做法（本機、不花點數）：
#   1. 沿折下去那段光取垂直剖面，光的「多出來的亮度」＝剖面 − 兩側之間的直線底，順著光的方向平滑後減掉。
#   2. 把剛剛減掉的光，照第一段的角度從折點往前畫回去（同樣的剖面與顏色），到佛像前淡掉。
# 用法：python scripts/video_ray_fix.py → final/2-地藏像近景-光直.png（1920x1080；video_bg_still.py 畫面 2 用它）
import os, subprocess
import numpy as np
from scipy import ndimage as nd
from paths import WORK

V = os.path.join(WORK, "img/video")
W, H = 1920, 1080
BEND = np.array([600.0, 353.0])          # 折點（靜止圖拉成 1920x1080 的座標）
DIR1 = np.array([160.0, 77.0])           # 第一段方向（440,276 → 600,353）
DIR2 = np.array([120.0, 94.0])           # 折下去那段方向（600,353 → 720,447）
LEN2, LEN1 = 420, 360                    # 要去掉的長度、要補畫的長度（px）
HALF = 75                                # 剖面半寬：光約 ±40，兩側留底
FADE_IN, FADE_OUT = 40, 90               # 折點處接縫、尾端淡掉的長度


def load():
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{V}/final/2-地藏像近景.png", "-vf",
                        f"scale={W}:{H}:flags=bicubic+accurate_rnd+full_chroma_int", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)


def frame(d):
    u = d / np.linalg.norm(d)
    return u, np.array([-u[1], u[0]])


def ramp(t, L):
    return np.clip(t / FADE_IN, 0, 1) * np.clip((L - t) / FADE_OUT, 0, 1)


def main():
    img = load()
    # 1. 量折下去那段的光（每個通道）
    u, v = frame(DIR2)
    t = np.arange(0, LEN2); s = np.arange(-HALF, HALF + 1)
    T, Sg = np.meshgrid(t, s, indexing="ij")
    X = BEND[0] + T * u[0] + Sg * v[0]; Y = BEND[1] + T * u[1] + Sg * v[1]
    ex = np.zeros(T.shape + (3,), np.float32)
    for c in range(3):
        P = nd.map_coordinates(nd.gaussian_filter(img[..., c], 2), [Y, X], order=1)
        lo, hi = P[:, :12].mean(1, keepdims=True), P[:, -12:].mean(1, keepdims=True)
        base = lo + (hi - lo) * (Sg - s[0]) / (s[-1] - s[0])
        ex[..., c] = nd.gaussian_filter(np.clip(P - base, 0, None), (30, 4))
    ex *= ((1 - (np.abs(Sg) / HALF) ** 4) * np.clip(T / FADE_IN, 0, 1))[..., None]   # 剖面邊緣歸零、折點處漸入
    prof = ex[FADE_IN:FADE_IN + 120].mean(0)                                        # 光的剖面（靠折點那一截的平均）

    def splat(Xs, Ys, val, sign):
        # 把剖面座標上的值散回影像（雙線性），再除以權重
        acc = np.zeros((H, W, 3), np.float32); wt = np.zeros((H, W), np.float32)
        x0, y0 = np.floor(Xs).astype(int), np.floor(Ys).astype(int); fx, fy = Xs - x0, Ys - y0
        for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            xi, yi = np.clip(x0 + dx, 0, W - 1), np.clip(y0 + dy, 0, H - 1)
            np.add.at(wt, (yi, xi), w)
            for c in range(3):
                np.add.at(acc[..., c], (yi, xi), w * val[..., c])
        return sign * acc / np.maximum(wt, 1e-3)[..., None] * (wt > 0.05)[..., None]

    # 散回時取樣密一點（0.5 px），才不會有洞
    def dense(d, L, val_fn):
        u, v = frame(d)
        t = np.arange(0, L, 0.5); s = np.arange(-HALF, HALF + 0.5, 0.5)
        T, Sg = np.meshgrid(t, s, indexing="ij")
        return BEND[0] + T * u[0] + Sg * v[0], BEND[1] + T * u[1] + Sg * v[1], val_fn(T, Sg)

    def from_ex(T, Sg):
        out = np.zeros(T.shape + (3,), np.float32)
        for c in range(3):
            out[..., c] = nd.map_coordinates(ex[..., c], [T, Sg + HALF], order=1, mode="nearest")
        return out

    def new_ray(T, Sg):
        out = np.zeros(T.shape + (3,), np.float32)
        for c in range(3):
            out[..., c] = np.interp(Sg, s, prof[:, c]) * ramp(T, LEN1)
        return out

    rm = splat(*dense(DIR2, LEN2, from_ex), -1)
    add = splat(*dense(DIR1, LEN1, new_ray), +1)
    out = np.clip(img + rm + add + 0.5, 0, 255).astype(np.uint8)
    dst = f"{V}/final/2-地藏像近景-光直.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-", dst],
                   input=out.tobytes(), check=True)
    print(dst, "去掉的光最亮", ex.max(axis=(0, 1)).round(1), "補畫剖面最亮", prof.max(0).round(1))


if __name__ == "__main__":
    main()
