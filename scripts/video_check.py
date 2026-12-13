# 驗收新生成的影片片段：量整體縮放（鏡頭有沒有偷偷推近）和頭尾差（能不能 loop）。
# Seedance 就算 prompt 寫了「no zoom」、頭尾格用同一張圖，還是可能整段慢慢放大 2%：
# 佛像固定後周圍會像被拉長，尾巴也接不回開頭。硬拉回去創作者覺得「很奇怪」，所以只量、不修：量到就重生成。
# 做法：在不屬於佛像遮罩、有紋理的 96×96 方塊上，用相位相關量每個方塊相對第 1 格的位移，
#       擬合仿射（dx = a·x + b·y + c），a、e 就是水平、垂直的縮放。
# 用法：python scripts/video_check.py 片段.mp4 [遮罩.png]
#   遮罩（白＝佛像等會被固定的區域）可省略。
# 判讀（畫面 2 的經驗）：14 秒時縮放 ≤0.5%、頭尾差 ≤8 可以用；2b 是 1.6～2%、頭尾差 20.5，要重生成。
import subprocess, sys
import numpy as np

W, H, S = 1280, 720, 96


def gray(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         stdout=subprocess.PIPE)
    out = []
    while len(b := p.stdout.read(W * H)) == W * H:
        out.append(np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32))
    p.stdout.close(); p.wait()
    return out


def pcc(a, b):
    w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    R = np.fft.fft2((a - a.mean()) * w) * np.conj(np.fft.fft2((b - b.mean()) * w))
    c = np.real(np.fft.ifft2(R / (np.abs(R) + 1e-9))); h, ww = c.shape
    iy, ix = np.unravel_index(c.argmax(), c.shape)
    sub = lambda m, p, n: 0.5 * (m - n) / (m - 2 * p + n + 1e-9)
    dy = iy + sub(c[iy - 1, ix], c[iy, ix], c[(iy + 1) % h, ix]); dx = ix + sub(c[iy, ix - 1], c[iy, ix], c[iy, (ix + 1) % ww])
    return -(dx - ww if dx > ww / 2 else dx), -(dy - h if dy > h / 2 else dy)


def main():
    fs = gray(sys.argv[1]); f0 = fs[0]
    mask = gray(sys.argv[2])[0] / 255 if len(sys.argv) > 2 else np.zeros((H, W))
    pts = [(x, y) for y in range(40, H - S - 20, 64) for x in range(20, W - S - 20, 64)
           if mask[y:y + S, x:x + S].mean() < 0.08 and f0[y:y + S, x:x + S].std() >= 6]
    X = np.array([(x + S / 2, y + S / 2, 1) for x, y in pts])
    print(f"{len(fs)} 格，{len(pts)} 個方塊")
    for i in range(0, len(fs), 48):
        D = np.array([pcc(f0[y:y + S, x:x + S], fs[i][y:y + S, x:x + S]) for x, y in pts]); ok = np.ones(len(X), bool)
        for _ in range(3):
            cx = np.linalg.lstsq(X[ok], D[ok, 0], rcond=None)[0]; cy = np.linalg.lstsq(X[ok], D[ok, 1], rcond=None)[0]
            res = np.hypot(X @ cx - D[:, 0], X @ cy - D[:, 1]); ok = res < max(1.0, np.percentile(res, 70) * 2)
        print(f"{i / 24:5.1f} 秒  水平縮放 {cx[0] * 100:+.2f}%  垂直縮放 {cy[1] * 100:+.2f}%  殘差中位 {np.median(res[ok]):.2f} px")
    print(f"頭尾差（灰階平均絕對差）{np.abs(fs[0] - fs[-1]).mean():.1f}；亮度 {fs[0].mean():.1f} → {fs[-1].mean():.1f}")


if __name__ == "__main__":
    main()
