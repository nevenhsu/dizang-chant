# 空氣感與景深：用每個畫面的深度圖（Depth Anything，白＝近、黑＝遠）在本機做兩件事
#   1. 景深：離焦點越遠越模糊（些微，sigma 最多 BLUR px @1080p）
#   2. 空氣感：越遠越蓋上一層「畫面自身的大範圍柔光」（像光在空氣裡散開），不是灰霧
# 用法：python scripts/video_air.py   → 產生 work/img/video/depth/mask_blur_k.png、mask_haze_k.png
#       build_video.py 用 air_chain(k, src, dst) 取得濾鏡串
import os, subprocess
import numpy as np
from paths import WORK

DEP = os.path.join(WORK, "img/video/depth")
W, H = 1920, 1080
# 每個畫面的焦點深度（0 遠～1 近）：1、5 對桌子；2 對佛像；3 對池中立像附近；4 對佛像背影
FOCUS = {1: 0.88, 2: 0.72, 3: 0.35, 4: 0.80, 5: 0.88}
BLUR = 2.2        # 最大模糊 sigma（px）；創作者選「淡」（VO），強版 3.5 不要
BLUR_K = 1.8      # 離焦點的深度差 × 這個數 = 模糊比例
HAZE = 0.12       # 最遠處柔光覆蓋比例（淡；強版 0.22 不要）
HAZE_G = 1.4      # 柔光隨距離的曲線
GLOW = 1.12       # 柔光層亮度
# ffmpeg 濾鏡串開頭加這個：預設的 yuv↔rgb 轉換會讓畫面暗約 0.25（rgb24 管線約 1.2）
SWS = "sws_flags=bicubic+accurate_rnd+full_chroma_int"


def load(k):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{DEP}/d{k}.png", "-vf",
                          f"scale={W}:{H}:flags=bicubic,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    d = np.frombuffer(raw, np.uint8).reshape(H, W).astype(np.float32) / 255
    lo, hi = np.percentile(d, 1), np.percentile(d, 99)
    return np.clip((d - lo) / (hi - lo), 0, 1)


def save(a, path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                          "-s", f"{W}x{H}", "-i", "-", "-vf", "gblur=sigma=6", path], stdin=subprocess.PIPE)
    p.communicate((np.clip(a, 0, 1) * 255).astype(np.uint8).tobytes())


def make_masks():
    for k in range(1, 6):
        d = load(k)
        save(np.clip(np.abs(d - FOCUS[k]) * BLUR_K, 0, 1), f"{DEP}/mask_blur_{k}.png")
        save(HAZE * (1 - d) ** HAZE_G, f"{DEP}/mask_haze_{k}.png")


def air_inputs(k):
    return ["-i", f"{DEP}/mask_blur_{k}.png", "-i", f"{DEP}/mask_haze_{k}.png"]


def air_chain(k, src, mb, mh, dst):
    """src：1080p 影片標籤；mb、mh：兩張遮罩的輸入編號；dst：輸出標籤。"""
    t = f"a{k}{dst}"
    return (f"[{src}]format=gbrp,split=3[{t}o][{t}b][{t}g];"
            f"[{t}b]gblur=sigma={BLUR}[{t}bl];[{mb}]format=gbrp[{t}mb];"
            f"[{t}o][{t}bl][{t}mb]maskedmerge[{t}d];"
            f"[{t}g]scale=240:135,gblur=sigma=8,scale={W}:{H}:flags=bicubic,"
            f"colorchannelmixer=rr={GLOW}:gg={GLOW}:bb={GLOW}[{t}gl];[{mh}]format=gbrp[{t}mh];"
            f"[{t}d][{t}gl][{t}mh]maskedmerge,format=yuv420p[{dst}]")


if __name__ == "__main__":
    make_masks()
