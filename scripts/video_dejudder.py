# 去掉 Seedance 片段的「走走停停」卡頓。
# 原因：Seedance 會把動作做成比 24 fps 少的格數再重複補滿：常見「動 3 格停 1 格」（約 18 fps）、
#   「動 2 格停 2 格」（約 12 fps，畫面 2c），甚至「4 格才動 1 格」（舊畫面 2 的光圈，約 6 fps）；放大器又會把停頓抹開。
# 做法：只看「真的在卡的地方」（有在動、而且每 4 格不均勻的區塊；沒有就看動得最多的 1/4；可用 --box 限定範圍，例如光圈），量每格到下一格動了多少，
#   按實際動作重排每格的時間（附近 1 秒內動作變均勻、整段長度不變），再用動態補間（minterpolate）補回均勻的 24 fps。
#   不能整張畫面一起量：大片不動的地方會把小區域的煙、葉子、光圈的卡頓平均掉。
#   同一段畫面裡不同來源的節奏不同時（畫面 2：新片段＋舊片段的光圈），要各自修好再合成。
# 用法：python scripts/video_dejudder.py IN.mp4 [OUT.mp4] [--box x0,y0,x1,y1] [--end 秒]
#   --end：只用前幾秒。Seedance 2.0 Mini 15 秒片段在第 250 格（10.42 秒）整張畫面會跳一下（720p 原片就有），用 --end 10.3 剪掉。
#   box 是畫面比例（0～1）。不給 OUT 只量測：停格比例、每 4 格不均勻度（0＝均勻；約 0.25 以上看得出卡）、最卡的區塊。
import subprocess, sys, tempfile
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

FPS = 24
W, H, GX, GY = 320, 180, 16, 9   # 量測用的縮圖和區塊格數
WIN = 25          # 算「附近平均速度」的格數（約 1 秒）
MIN_STEP = 0.1    # 每格至少佔 0.1 格的時間（停 2～3 格的也要能擠掉）


def region_diffs(path):
    """每格到下一格、每個區塊（GX×GY）的平均變化量：格數−1 × GY × GX。"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    return np.abs(np.diff(a, axis=0)).reshape(len(a) - 1, GY, H // GY, GX, W // GX).mean(axis=(2, 4))


def local(d, w, f):
    pad = [(w // 2, w // 2)] + [(0, 0)] * (d.ndim - 1)   # 只沿時間補邊
    return f(sliding_window_view(np.pad(d, pad, mode="edge"), w, axis=0), axis=-1)


def uneven(d):
    """每 4 格的不均勻度（0＝均勻）：先除以附近 9 格平均（去掉煙忽快忽慢這種慢變化），
    每 48 格按「4 格中的第幾格」分 4 組取平均，最大減最小，取各段中位數。不能用 lag-4 相關：慢變化會讓它接近 1。"""
    r = d / np.maximum(local(d, 9, np.mean), 1e-6)
    n = (len(r) - 48) // 24 + 1
    if n < 1:
        return np.zeros(r.shape[1:])
    s = [r[w:w + 48].reshape(12, 4, *r.shape[1:]).mean(0) for w in range(0, n * 24, 24)]
    s = np.array(s)
    return np.median(s.max(1) - s.min(1), axis=0)


def pick(R, box=None):
    """要看的區塊：有在動（box 內動量前一半）而且每 4 格不均勻（≥ 0.25）的；太少就退回動得最多的 1/4。"""
    ok = np.ones(R.shape[1:], bool)
    if box:
        x0, y0, x1, y1 = box
        cx, cy = (np.arange(GX) + 0.5) / GX, (np.arange(GY) + 0.5) / GY
        ok = ((cy >= y0) & (cy <= y1))[:, None] & ((cx >= x0) & (cx <= x1))[None, :]
    m = np.where(ok, R.mean(0), -1)
    moving = ok & (m >= np.quantile(m[ok], 0.5))
    act = moving & (uneven(R) >= 0.25)
    if act.sum() < 4:
        act = m >= np.quantile(m[ok], 0.75)
    return moving, act


def motion(path, box=None):
    R = region_diffs(path)
    return R[:, pick(R, box)[1]].mean(1)


def report(path, box=None):
    R = region_diffs(path)
    moving, act = pick(R, box)
    u = uneven(R)
    d = R[:, act].mean(1)
    r = d / np.maximum(local(d, 9, np.median), 1e-6)
    return (f"停格 {(r < 0.5).mean() * 100:.1f}%，不均勻 {float(uneven(d)):.2f}，"
            f"最卡的區塊 {float(u[moving].max()):.2f}，不均勻的區塊 {int((moving & (u >= 0.25)).sum())} 塊")


def main():
    args = sys.argv[1:]
    box = end = None
    if "--box" in args:
        i = args.index("--box"); box = [float(v) for v in args[i + 1].split(",")]; del args[i:i + 2]
    if "--end" in args:
        i = args.index("--end"); end = float(args[i + 1]); del args[i:i + 2]
    src = args[0]
    if end:   # 只用前 end 秒（避開 Seedance 在第 250 格、10.42 秒整張跳一下），先剪再修，免得跳動拉歪附近的時間
        cut = tempfile.NamedTemporaryFile(suffix=".mkv")   # 無損暫存，程式結束自動刪
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", str(end), "-c:v", "ffv1", cut.name], check=True)
        src = cut.name
    if len(args) < 2:
        print(src, report(src, box))
        return
    dst = args[1]
    d = motion(src, box)
    # 每段的新長度（以格為單位）＝這段的變化量 ÷ 附近平均變化量，最後縮放回原本總長
    step = np.maximum(d / np.maximum(local(d, WIN, np.mean), 1e-6), MIN_STEP)
    step *= len(d) / step.sum()
    t = np.concatenate([[0.0], np.cumsum(step)]) / FPS
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-i", src, f"{tmp}/%04d.png"], check=True)
        lines = ["ffconcat version 1.0"]
        for i in range(len(t)):
            dur = (t[i + 1] - t[i]) if i + 1 < len(t) else 1 / FPS
            # option framerate：圖片預設以 1/25 秒為單位，短的格會被捨入成同一時間 → 偶爾停一下再跳（開頭 5 秒那種）
            lines += [f"file {tmp}/{i + 1:04d}.png", "option framerate 1000000", f"duration {dur:.6f}"]
        lst = f"{tmp}/list.txt"
        open(lst, "w").write("\n".join(lines) + "\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-safe", "0", "-f", "concat", "-i", lst, "-vf",
                        f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                        f"trim=duration={len(t) / FPS:.4f}",
                        "-frames:v", str(len(t)), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst], check=True)
    print("前", report(src, box))
    print("後", report(dst, box))


if __name__ == "__main__":
    main()
