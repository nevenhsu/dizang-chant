# 畫面 2 重新生成版（循環2c：修好煙、手、窗光的靜止圖 → Seedance，窗外葉子會動）的後製。
#   新片段先用 video_check.py 量過不縮放（2b 整段放大 2%，硬拉回去創作者說很奇怪，重生成成 2c）。
#   1. 佛像固定：Seedance 又讓佛像「呼吸」，佛像本體（含錫杖、蓮座；遮罩沿用 depth/mask_still_2.png）固定成 FREEZE_AT 那一格。
#   2. 光圈換回舊版：舊版（循環2）頭後光圈是一圈亮環、有一點亮光沿著環走；新版的環暗而不動。
#      只搬「環本身多出來的光」：環帶（中心 1164,276、半徑 195～265，新版環 1176,272、218 也在帶內）裡，
#      每個角度用帶內外兩緣的亮度拉一條直線當底，亮度 − 底 ＝ 環的光（兩緣剛好是 0，不會有接縫）。
#      新版減掉自己的環光、加上舊版同一格的環光；錫杖和佛像最後蓋上固定格，所以環照樣接到錫杖邊。（整帶換成舊版會留下明顯的甜甜圈帶，創作者說太明顯）
# 用法：python scripts/video_scene2b.py [preview]
#   preview：還沒放大前，用 720p 原檔在本機放大到 1080p 預覽（新舊都用 clips/ 的 720p，格數一樣）
#   不加：用 up/ 的 1080p 放大版 {CLIP}.mp4（光圈來源仍是 clips/循環2.mp4）
#   → up/{CLIP}-靜像.mp4（preview 時 up/{CLIP}-靜像-預覽.mp4）
import os, subprocess, sys
import numpy as np
from scipy import ndimage as nd
from paths import WORK

V = os.path.join(WORK, "img/video")
W, H = 1920, 1080
CLIP = "循環2c"
FREEZE_AT = 6.5
HALO_C = (1164, 276)                  # 舊版光圈中心（半徑約 227，落在下面的環帶裡）
HALO_IN, HALO_OUT = 195, 265          # 環帶內外半徑
SCALE = f"scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int"


def frames(path, ss=None):
    p = subprocess.Popen(["ffmpeg", "-v", "error", *(["-ss", str(ss)] if ss is not None else []), "-i", path,
                          "-vf", SCALE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3:
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    p.wait()


def gray(path):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32) / 255


def main():
    pv = len(sys.argv) > 1 and sys.argv[1] == "preview"
    # 「-順」＝video_dejudder.py 修過卡頓：新片段「動 2 停 2」、舊光圈「4 格動 1 格」，節奏不同，要各自修好再合成
    new = f"{V}/clips/{CLIP}.mp4" if pv else f"{V}/up/{CLIP}-順.mp4"
    old = f"{V}/clips/循環2-順.mp4"     # 光圈來源一律用 720p 舊版（up/循環2.mp4 只有 313 格會少 2 秒光圈；光圈是柔光，放大品質無差）；只按光圈範圍修卡頓
    dst = f"{V}/up/{CLIP}-靜像{'-預覽' if pv else ''}.mp4"
    statue = gray(f"{V}/depth/mask_still_2.png")[..., None]
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot(xx - HALO_C[0], yy - HALO_C[1])
    band = (r > HALO_IN) & (r < HALO_OUT)
    by, bx = np.nonzero(band)
    ang = np.arctan2(by - HALO_C[1], bx - HALO_C[0]); k = ((r[band] - HALO_IN) / (HALO_OUT - HALO_IN))[:, None]
    pin = [HALO_C[1] + HALO_IN * np.sin(ang), HALO_C[0] + HALO_IN * np.cos(ang)]
    pout = [HALO_C[1] + HALO_OUT * np.sin(ang), HALO_C[0] + HALO_OUT * np.cos(ang)]

    def ring(img):
        out = np.empty((len(by), 3), np.float32)
        for c in range(3):
            g = nd.gaussian_filter(img[..., c], 3)
            a, b = nd.map_coordinates(g, pin, order=1), nd.map_coordinates(g, pout, order=1)
            out[:, c] = img[by, bx, c] - (a + (b - a) * k[:, 0])
        return np.clip(out, 0, None)

    def tint(e):
        m = e.max(1); s = (m > 8) & (m < 60)                                  # 沒到頂的中等亮度環光
        c = np.median(e[s] / m[s, None], 0) if s.sum() > 50 else np.array([1.0, 0.72, 0.4])
        return c / c.max()
    freeze = next(frames(new, FREEZE_AT))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24",
                            "-i", "-", "-vf", "scale=flags=accurate_rnd+full_chroma_int", "-c:v", "libx264", "-crf", "14",
                            "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    n = 0
    for f, o in zip(frames(new), frames(old)):
        e = ring(o); m = e.max(1, keepdims=True); tc = tint(e)
        # 舊環最亮處紅色已到頂（255），逐通道搬會偏青白；改成只搬亮度（三通道取最大）：
        # 用舊環本身的暖色；只有最亮的亮點稍微偏黃白（像舊版）。直接加：顏色是紅≥綠≥藍，到頂只會往黃白走，不會偏青。
        #（試過越亮越白＋screen：整圈變銀白，不像舊版）
        col = tc + (1 - tc) * 0.6 * np.clip((m - 100) / 155, 0, 1)
        f[by, bx] += m * col - ring(f)
        f = f * (1 - statue) + freeze * statue
        enc.stdin.write(np.clip(f + 0.5, 0, 255).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait()
    print(dst, n, "格")


if __name__ == "__main__":
    main()
