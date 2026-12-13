"""空氣流動層：在畫面上疊「緩慢流動的薄霧」和／或「光中飄浮的微塵」。
用法：python scripts/video_flow.py IN OUT MODE [HAZE_MASK [起始秒]]
  MODE = fog | dust | both；HAZE_MASK 是 video_air 的 mask_haze_k.png（遠處多霧），可省略
另一種用法：python scripts/video_flow.py layer REF.png HAZE_MASK OUT.mp4
  只輸出 60 秒的「流動層」（黑底，用 screen 疊上去），build_video.py 每個畫面循環疊一層；
  微塵只在亮處看得到，亮處用 REF（該畫面的一格）判斷。
讀寫 1920x1080 24fps；霧和微塵都只跟時間有關（週期 60 秒），可以接在任何時間點。"""
import sys, subprocess, numpy as np
W, H, FPS, PERIOD = 1920, 1080, 24, 60.0
import os
# 強度可用環境變數調；預設是創作者選的 WJ：薄霧很淡很淡 0.012；微塵 300 顆（WM）、亮度 0.32、大小 0.85，時亮時淡
FOG_A = float(os.environ.get("FOG_A", 0.012))
DUST_N = int(os.environ.get("DUST_N", 300))
DUST_A = float(os.environ.get("DUST_A", 0.32))
ACC = "scale=flags=accurate_rnd+full_chroma_int"  # 少了這個，rgb 來回一次會暗約 1.2

def periodic_noise(h, w, scale, seed):
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((h, w)))
    ky = np.fft.fftfreq(h)[:, None]; kx = np.fft.fftfreq(w)[None, :]
    f *= np.exp(-(kx**2 + ky**2) * (scale**2))
    n = np.real(np.fft.ifft2(f)); n = (n - n.mean()) / n.std()
    return n.astype(np.float32)

def fog_layers():
    # 寬 2W 的循環紋理，兩層不同速度、不同方向，水平週期剛好 PERIOD 秒走完一圈
    a = periodic_noise(H // 2, W, 60, 1); b = periodic_noise(H // 2, W, 35, 2)
    return a, b

def fog_at(t, a, b):
    sa = int(round(t / PERIOD * W)) % W          # 32 px/s
    sb = int(round(-t / PERIOD * W * 0.5)) % W   # 反向 16 px/s
    f = 0.65 * np.roll(a, sa, axis=1)[:, :W] + 0.35 * np.roll(b, sb, axis=1)[:, :W]
    f = np.clip((f + 0.3) / 1.6, 0, 1) ** 1.5
    return np.repeat(np.repeat(f, 2, axis=0), 1, axis=1)[:H, :W]

def dust_init():
    r = np.random.default_rng(7)
    return dict(x0=r.uniform(0, W, DUST_N), y0=r.uniform(0, H, DUST_N),
                k=r.integers(1, 3, DUST_N), ph=r.uniform(0, 2*np.pi, DUST_N),
                amp=r.uniform(6, 22, DUST_N), size=r.uniform(1.0, 2.6, DUST_N) * float(os.environ.get("DUST_S", 0.85)),
                tw=r.integers(1, 4, DUST_N), br=r.uniform(0.4, 1.0, DUST_N),
                f1=r.integers(6, 15, DUST_N), f2=r.integers(11, 27, DUST_N), ph2=r.uniform(0, 2*np.pi, DUST_N))  # 60 秒內整數圈，接得起來

def dust_at(t, d, luma):
    u = t / PERIOD
    y = (d["y0"] - d["k"] * H * u) % H                         # 緩慢上升，PERIOD 內剛好繞整數圈
    x = (d["x0"] + d["amp"] * np.sin(2*np.pi*u*d["k"]*3 + d["ph"])) % W   # 左右輕飄
    # 時亮時淡：兩個不同速度的起伏相乘，大多時候淡、偶爾亮起來（像塵粒轉到迎光面）
    a1 = 0.5 + 0.5 * np.sin(2*np.pi*u*d["f1"] + d["ph"])
    a2 = 0.5 + 0.5 * np.sin(2*np.pi*u*d["f2"] + d["ph2"])
    tw = 0.08 + 0.92 * (a1 * a2) ** 1.3
    layer = np.zeros((H, W), np.float32)
    for xi, yi, s, b in zip(x, y, d["size"], d["br"] * tw):
        r = int(np.ceil(s * 3)); cx, cy = int(xi), int(yi)
        x0, x1, y0, y1 = max(cx-r, 0), min(cx+r+1, W), max(cy-r, 0), min(cy+r+1, H)
        if x0 >= x1 or y0 >= y1: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        g = np.exp(-((xx-xi)**2 + (yy-yi)**2) / (2*s*s))
        # 只在亮處看得見（像光束裡的塵）
        layer[y0:y1, x0:x1] += b * g * np.clip((luma[cy % H, cx % W] - 0.25) / 0.35, 0, 1)
    return np.clip(layer, 0, 1)

def flow_frame(t, a, b, d, luma, wmap):
    """回傳 screen 用的流動層（0～1，RGB）。"""
    warm = np.array([1.0, 0.86, 0.66], np.float32)
    f = np.clip(FOG_A * fog_at(t, a, b) * wmap, 0, 0.35)[..., None] * warm
    dl = (DUST_A * dust_at(t, d, luma))[..., None] * warm
    return 1 - (1 - f) * (1 - dl)


def make_layer(ref, haze_path, out):
    rb = subprocess.run(["ffmpeg","-v","error","-i",ref,"-vf",f"scale={W}:{H}:flags=accurate_rnd+full_chroma_int","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout
    luma = (np.frombuffer(rb, np.uint8).reshape(H, W, 3).astype(np.float32) / 255) @ np.array([0.299, 0.587, 0.114], np.float32)
    hb = subprocess.run(["ffmpeg","-v","error","-i",haze_path,"-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True,check=True).stdout
    wmap = 0.5 + 2.5 * np.frombuffer(hb, np.uint8).reshape(H, W).astype(np.float32) / 255
    a, b = fog_layers(); d = dust_init()
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                            "-c:v","libx264rgb","-crf","4","-preset","fast",out], stdin=subprocess.PIPE)
    for i in range(int(PERIOD * FPS)):
        L = flow_frame(i / FPS, a, b, d, luma, wmap)
        enc.stdin.write((np.clip(L, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()


def main():
    if sys.argv[1] == "layer":
        return make_layer(*sys.argv[2:5])
    src, out, mode = sys.argv[1:4]
    haze = None
    if len(sys.argv) > 4:
        hb = subprocess.run(["ffmpeg","-v","error","-i",sys.argv[4],"-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
        haze = np.frombuffer(hb, np.uint8).reshape(H, W).astype(np.float32) / 255
    wmap = 0.5 + 2.5 * haze if haze is not None else np.ones((H, W), np.float32)
    a, b = fog_layers(); d = dust_init()
    t0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    dec = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf",ACC,"-f","rawvideo","-pix_fmt","rgb24","-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf",ACC,
                            "-c:v","libx264","-crf","16","-pix_fmt","yuv420p",out], stdin=subprocess.PIPE)
    i = 0
    while True:
        buf = dec.stdout.read(W*H*3)
        if len(buf) < W*H*3: break
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        t = t0 + i / FPS
        luma = img @ np.array([0.299, 0.587, 0.114], np.float32)
        warm = np.array([1.0, 0.86, 0.66], np.float32)
        if mode in ("fog", "both"):
            f = np.clip(FOG_A * fog_at(t, a, b) * wmap, 0, 0.35)[..., None]
            img = 1 - (1 - img) * (1 - f * warm)            # screen：亮的薄霧，不會變灰
        if mode in ("dust", "both"):
            dl = DUST_A * dust_at(t, d, luma)[..., None]
            img = 1 - (1 - img) * (1 - dl * warm)
        enc.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); i += 1
    enc.stdin.close(); enc.wait(); dec.wait()

if __name__ == "__main__":
    main()
