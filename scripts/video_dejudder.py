# 去掉 Seedance 片段的「走走走停」卡頓。
# 原因：Seedance 常常每 4 格就有 1 格幾乎不動（像 18 fps 補成 24 fps）；放大器又把這一停抹到兩格上，
# 所以不能只丟格。做法：量每格和下一格的變化量，按「實際動了多少」重新排每格的時間（附近 1 秒內動作變均勻、
# 整段長度不變），再用動態補間（minterpolate）補回均勻的 24 fps。
# 用法：python scripts/video_dejudder.py IN.mp4 OUT.mp4
#   不給 OUT 只量測：印出卡頓格比例、抖動、每 4 格規律（lag-4 相關，越接近 0 越順）。
import subprocess, sys, tempfile
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

FPS = 24
WIN = 25          # 算「附近平均速度」的格數（約 1 秒）
MIN_STEP = 0.3    # 每格至少佔 0.3 格的時間，避免幾乎不動的格擠成 0


def frame_diffs(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=320:180,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).astype(np.float32)
    return np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))


def local(d, w, f):
    return f(sliding_window_view(np.pad(d, w // 2, mode="edge"), w), axis=1)


def report(path):
    d = frame_diffs(path)
    r = d / np.maximum(local(d, 9, np.median), 1e-6)
    x = r - r.mean()
    ac4 = (x[:-4] * x[4:]).mean() / x.var()
    return f"卡頓格 {(r < 0.5).mean() * 100:.1f}%，抖動 {r.std():.2f}，每 4 格規律 {ac4:+.2f}"


def main():
    src = sys.argv[1]
    if len(sys.argv) < 3:
        print(src, report(src))
        return
    dst = sys.argv[2]
    d = frame_diffs(src)
    # 每段的新長度（以格為單位）＝這段的變化量 ÷ 附近平均變化量，最後縮放回原本總長
    step = np.maximum(d / np.maximum(local(d, WIN, np.mean), 1e-6), MIN_STEP)
    step *= len(d) / step.sum()
    t = np.concatenate([[0.0], np.cumsum(step)]) / FPS
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-i", src, f"{tmp}/%04d.png"], check=True)
        lines = ["ffconcat version 1.0"]
        for i in range(len(t)):
            dur = (t[i + 1] - t[i]) if i + 1 < len(t) else 1 / FPS
            lines += [f"file {tmp}/{i + 1:04d}.png", f"duration {dur:.6f}"]
        lst = f"{tmp}/list.txt"
        open(lst, "w").write("\n".join(lines) + "\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-safe", "0", "-f", "concat", "-i", lst, "-vf",
                        f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                        f"trim=duration={len(t) / FPS:.4f}",
                        "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst], check=True)
    print("前", report(src))
    print("後", report(dst))


if __name__ == "__main__":
    main()
