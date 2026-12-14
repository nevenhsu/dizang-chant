# 把修好的一張靜止圖（只改了佛像上不動的部分，例如錫杖、光環）貼回「成品影片」裡某個畫面的每一格。
# 用在本機中間檔不見、只剩成品時：成品裡其他修改（卡頓、頭臉、空氣層、計數器）都保留，只換改過的那一塊。
#   - 參考圖 REF：從成品同一畫面取多格的中位數（去掉微塵、雜訊），和 FIX 比，差很多的地方才改（柔邊），其他像素不動，沒有方框接縫。
#   - 每格加上「修改量」FIX − REF（不是直接換成 FIX），原片的微塵、薄霧變化照樣保留。
#   - 換場淡化時跟著畫面的比例 w 淡入淡出（xfade 線性，以引磬為中心 SCENE_X 秒）。
# 用法：python scripts/video_paste_fix.py IN.mp4 OUT.mp4 起 訖 FIX.png 畫面起 畫面訖 [x0,y0,x1,y1]
#   起、訖：輸出的時間範圍（秒）；畫面起、畫面訖：這個畫面的兩個引磬（秒）。輸出 .mp4 含音訊（試看用）；
#   輸出 .ts 只有畫面，用來接回原片：先把原片在關鍵格切成三截（見 VIDEO.md），FRAMES_FROM=中間那截 .ts，起、訖＝那兩個關鍵格的時間。
import os, subprocess, sys
import numpy as np
from scipy import ndimage

FPS, W, H, SCENE_X = 24, 1920, 1080, 3.0
THR, SOFT, GROW, BLUR, MIN_AREA = 10.0, 14.0, 4, 3.0, 300   # 差異門檻、柔化範圍、遮罩外擴 px、邊緣模糊 sigma、最小塊面積 px


def frames(src, t0, t1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{t1 - t0:.3f}",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)   # passthrough：不讓 ffmpeg 自己補格（少讀一格要看得出來）
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.kill()


def main():
    src, out, t0, t1, fix, s0, s1 = sys.argv[1:8]
    t0, t1, s0, s1 = map(float, (t0, t1, s0, s1))
    box = tuple(map(int, (sys.argv[8] if len(sys.argv) > 8 else "760,80,1200,520").split(",")))
    x0, y0, x1, y1 = box
    # 參考圖：畫面中段（避開淡化）平均取 48 格的中位數
    picks = np.linspace(s0 + SCENE_X, s1 - SCENE_X, 48)
    ref = np.median([next(frames(src, t, t + 0.05))[y0:y1, x0:x1].astype(float) for t in picks], axis=0)  # 只取第一格
    F = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fix, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo",
                                      "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout,
                      np.uint8).reshape(H, W, 3).astype(float)[y0:y1, x0:x1]
    d = np.abs(F - ref).max(axis=2)
    m = np.clip((d - THR) / SOFT, 0, 1)
    lab, n = ndimage.label(m > 0)   # 去掉霧裡零星的小塊（否則那些點會停住不動）；細長的光環、錫杖是大塊，保留
    m *= (np.bincount(lab.ravel()) >= MIN_AREA)[lab] & (lab > 0)
    m = ndimage.maximum_filter(m, size=2 * GROW + 1)   # 外擴
    m = np.clip(ndimage.gaussian_filter(m, BLUR, mode="nearest"), 0, 1)
    m[:2], m[-2:], m[:, :2], m[:, -2:] = 0, 0, 0, 0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{x1 - x0}x{y1 - y0}", "-i", "-",
                    out + ".mask.png"], input=(m * 255).astype(np.uint8).tobytes(), check=True)   # 改動範圍，給人看
    print(f"改動範圍：{(m > 0.5).sum()} px（方框 {x1 - x0}x{y1 - y0}）")

    raw = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    x264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "16"]
    if out.endswith(".ts"):   # 只有畫面的一截，之後和原片其他部分（直接複製）接起來：色彩範圍要和原片一樣（成品是 yuvj420p）
        cmd = raw + x264 + ["-pix_fmt", "yuvj420p", "-profile:v", "high", "-level", "4.0", "-an", out]
    else:                      # 試看片段：含音訊
        cmd = raw + ["-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", src, "-map", "0:v", "-map", "1:a"] + x264 + \
              ["-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", "-shortest", out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    # 要接回原片時，從「已經在關鍵格切好的那一截」（FRAMES_FROM，例如 seg1.ts）從頭讀：從整部片中間跳著讀，
    # 會讀不到關鍵格那一格（ffmpeg 丟掉第一格），接點會少一格。
    seg = os.environ.get("FRAMES_FROM")
    for i, fr in enumerate(frames(seg, 0, t1 - t0) if seg else frames(src, t0, t1)):
        t = t0 + i / FPS
        w = min(np.clip((t - (s0 - SCENE_X / 2)) / SCENE_X, 0, 1), np.clip(((s1 + SCENE_X / 2) - t) / SCENE_X, 0, 1))
        if w > 0:
            fr = fr.copy()
            a = (m * w)[..., None]
            reg = fr[y0:y1, x0:x1].astype(float)
            # 疊「修改量」F − REF，不直接換成 F：換場時畫面是兩個畫面按 w 混合，疊 w×修改量 剛好等於修好的第 k 段按 w 混合；
            # 直接換會把另一個畫面也拉成 F（淡出中段差異變大）。平常（w=1）也保留原片每格的微塵、薄霧變化。
            fr[y0:y1, x0:x1] = np.clip(reg + a * (F - ref) + 0.5, 0, 255).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
