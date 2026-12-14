# 合成 YouTube 影片：第一幀放封面（work/img/cover/封面-定稿.jpg）→ 開頭 → 5 個畫面的無縫循環（在引磬處換場）→ 結尾，配第 2 版音檔，左下角疊計數器。
# 用法：python scripts/build_video.py OUT.mp4 [起點秒 終點秒]
#   不給起訖就輸出全長（要創作者同意才做）。試聽用起訖只渲染那一段。
# 素材：work/img/video/up/ 的 開頭.mp4、循環1～5.mp4（Seedance 2.0 Mini 生成、Bytedance 放大到 1080p）；
#   畫面 2 用 循環2c-靜像.mp4（修好煙、手、窗光的靜止圖重新生成 → video_scene2b.py 佛像固定、光圈換回舊版的亮環）；
#   畫面 3 用 循環3-修背景.mp4（video_bg_still.py：屋簷換回靜止圖的整齊屋瓦）。
# 準備（第一次跑會做，結果放 work/img/video/pre/，之後重用；要重做就刪掉那個資料夾）：
#   循環k.mp4 ：無縫循環（尾巴淡進開頭）＋淡空氣感景深（video_air.py）
#   流動k.mp4 ：60 秒流動層（很淡的薄霧＋時亮時淡的微塵，video_flow.py），用 screen 疊在畫面 k 上
#   開頭.mp4  ：空氣感 → 流動感（慢慢亮起來已經在 up/開頭.mp4 裡，見 prep_opening）
import csv, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from paths import ROOT, WORK
import video_air as AIR

UP = os.path.join(WORK, "img/video/up")
PRE = os.path.join(WORK, "img/video/pre")
AUDIO = os.path.join(WORK, "out/地藏菩薩聖號1000聲.wav")
CNT = os.path.join(WORK, "img/video/counter")
PY = os.path.join(ROOT, ".venv/bin/python")
FPS = 24
LOOP_X = 2.0            # 無縫循環：尾巴和開頭交疊的秒數（也蓋掉放大器在第 0 格的跳動）
OPEN_X = 2.0            # 開頭接畫面 1 的淡化秒數（13～15 秒）
SCENE_X = 3.0           # 換場淡化秒數，以引磬為中心
CHANGES = [256.8, 496.8, 736.8, 976.8]   # 畫面 2～5 的引磬（docs/video/events.csv）
END_AT = 1216.8         # 第 1,000 聲結束、最後頌缽：從這裡開始慢慢變暗
DIM_S = 18.0            # 變暗的秒數（平滑曲線），畫面 5 繼續循環，不停格
DIM_TO = 0.35           # 變暗後的亮度與飽和度比例
FADE_OUT = 10.0         # 最後淡出的秒數
END_FLOOR = 0.78        # 最後一格剩原本亮度的比例（0＝全黑；1＝不再淡出）。0.78＝最暗只到 20:40 的亮度（創作者：0.3 太暗）
STATUE_DIM = 0.8        # 結尾變暗時佛像（柔和橢圓範圍）只暗到這個比例，比周圍亮一些
STATUE_C, STATUE_R = (1228, 520), (150, 210)   # 畫面 5 佛像的中心與範圍（px，高斯橢圓的 sigma）
RAMP_SAT0 = 0.35        # up/開頭.mp4 裡最暗時的飽和度（video_ramp.py 做的，已燒進去）
OPEN_SAT0 = 0.6         # 開頭最暗時要的飽和度；和 RAMP_SAT0 不同時，按同一條曲線把色度補回來
RAMP_T = 11.0           # video_ramp.py 的亮起秒數
COVER = os.path.join(WORK, "img/cover/封面-定稿.jpg")   # 影片第一幀放封面（取代第 0 格，不加長、音畫不錯開）


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", f], capture_output=True, text=True).stdout)


def loop_src(k):
    # 「-順」＝video_dejudder.py 去掉 Seedance 每 4 格停 1 格的卡頓
    # 畫面 2 的 循環2c-靜像.mp4 已用修過卡頓的新片段和舊光圈重做（video_scene2b.py），不再整張修一次
    # 畫面 4 的 -修頭臉：video_patch.py 補掉菩薩頭頂的一條短直線；左臉頰用 Nano Banana 重畫的一塊貼回每一格（fix4/）
    return {2: f"{UP}/循環2c-靜像.mp4", 3: f"{UP}/循環3-修背景-順.mp4",
            4: f"{UP}/循環4-順-修頭臉-修兩次.mp4"}.get(k, f"{UP}/循環{k}-順.mp4")


def prep_loop(k):
    """15 秒循環片段 → 13 秒無縫循環（尾巴 2 秒淡進開頭 2 秒）＋空氣感景深。"""
    dst = f"{PRE}/循環{k}.mp4"
    if os.path.exists(dst):
        return dst
    src = loop_src(k); d = dur(src); a = d - LOOP_X
    run(["ffmpeg", "-v", "error", "-y", "-i", src, *AIR.air_inputs(k), "-filter_complex",
         f"{AIR.SWS};[0]split=3[a][b][c];[a]trim={a}:{d},setpts=PTS-STARTPTS[t];"
         f"[b]trim=0:{LOOP_X},setpts=PTS-STARTPTS[h];[c]trim={LOOP_X}:{a},setpts=PTS-STARTPTS[m];"
         f"[t][h]xfade=transition=fade:duration={LOOP_X}:offset=0,trim=0:{LOOP_X}[x];[x][m]concat=n=2:v=1[s];"
         + AIR.air_chain(k, "s", 1, 2, "v"),
         "-map", "[v]", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst])
    return dst


def prep_flow(k):
    dst = f"{PRE}/流動{k}.mp4"
    if os.path.exists(dst):
        return dst
    ref = f"{PRE}/ref{k}.png"
    run(["ffmpeg", "-v", "error", "-y", "-ss", "6", "-i", prep_loop(k), "-frames:v", "1", ref])
    run([PY, os.path.join(ROOT, "scripts/video_flow.py"), "layer", ref, f"{AIR.DEP}/mask_haze_{k}.png", dst])
    return dst


def prep_opening():
    """up/開頭.mp4 是放大「開頭-慢亮」（已經慢慢亮起、暗時低飽和，video_ramp.py 做的），這裡只加空氣感和流動感。
    不要再套一次 video_ramp：會讓暗的時候飽和度再砍一次（0.30 → 0.11）。"""
    dst = f"{PRE}/開頭-飽和{OPEN_SAT0}.mp4"
    if os.path.exists(dst):
        return dst
    a = f"{PRE}/開頭-空氣-飽和{OPEN_SAT0}.mp4"
    # 飽和度：video_ramp 的飽和度是 RAMP_SAT0 → 1（smoothstep），改成 OPEN_SAT0 → 1，色度乘兩者的比值
    sm = f"(min(t/{RAMP_T},1)*min(t/{RAMP_T},1)*(3-2*min(t/{RAMP_T},1)))"
    sat = f"({OPEN_SAT0}+{1 - OPEN_SAT0}*{sm})/({RAMP_SAT0}+{1 - RAMP_SAT0}*{sm})"
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{UP}/開頭-順.mp4", *AIR.air_inputs(1), "-filter_complex",
         f"{AIR.SWS};[0]hue=s='{sat}'[s0];" + AIR.air_chain(1, "s0", 1, 2, "v"), "-map", "[v]", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", a])
    run([PY, os.path.join(ROOT, "scripts/video_flow.py"), a, dst, "both", f"{AIR.DEP}/mask_haze_1.png"])
    return dst


def prepare():
    os.makedirs(PRE, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        loops = list(ex.map(prep_loop, range(1, 6)))
        flows = list(ex.map(prep_flow, range(1, 6)))
    return prep_opening(), loops, flows, statue_mask()


def statue_mask():
    """畫面 5 佛像的柔和橢圓遮罩（白＝佛像），結尾變暗時佛像少暗一點。"""
    dst = f"{PRE}/佛像遮罩5.png"
    if not os.path.exists(dst):
        (cx, cy), (rx, ry) = STATUE_C, STATUE_R
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=1920x1080,format=gray",
             "-vf", f"geq=lum='255*exp(-((X-{cx})*(X-{cx})/{2 * rx * rx}+(Y-{cy})*(Y-{cy})/{2 * ry * ry}))'",
             "-frames:v", "1", dst])
    return dst


def counter_pngs():
    if not os.path.exists(f"{CNT}/1000.png"):
        run(["swift", os.path.join(ROOT, "scripts/counter_png.swift"), "d", "1", "1000", CNT])
    blank = f"{CNT}/blank.png"
    if not os.path.exists(blank):
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black@0.0:s=1920x1080,format=rgba",
             "-frames:v", "1", blank])
    rows = list(csv.DictReader(open(os.path.join(ROOT, "docs/video/counter.csv"))))
    L = ["ffconcat version 1.0", f"file {blank}", f"duration {float(rows[0]['start_s']):.3f}"]
    for i, r in enumerate(rows):
        e = float(rows[i + 1]["start_s"]) if i + 1 < len(rows) else float(r["end_s"])
        L += [f"file {CNT}/{int(r['count']):04d}.png", f"duration {e - float(r['start_s']):.3f}"]
    L += [f"file {blank}", "duration 60", f"file {blank}"]   # 最後一聲之後不顯示
    lst = f"{CNT}/list.txt"
    open(lst, "w").write("\n".join(L) + "\n")
    return lst


def main():
    out = sys.argv[1]
    total = dur(AUDIO)
    t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, total)
    opening, loops, flows, smask = prepare()
    lst = counter_pngs()

    # 段 0＝開頭，段 1～5＝畫面 1～5 的循環。S、E：在輸出時間軸上的起訖（含前後淡化）；X：淡入這段的秒數
    S = [0.0, dur(opening) - OPEN_X] + [c - SCENE_X / 2 for c in CHANGES]
    E = [dur(opening)] + [c + SCENE_X / 2 for c in CHANGES] + [total]
    X = [0, OPEN_X] + [SCENE_X] * 4
    # 只處理和 [t0, t1] 重疊的段（試聽不用從頭跑過 20 分鐘）。起點不能落在淡化中間。
    J = [j for j in range(6) if S[j] < t1 and E[j] > t0]
    assert not any(S[j] < t0 for j in J[1:]), "起點落在換場淡化中間，請挪開幾秒"

    inp, g, cnt = [], [AIR.SWS], 0
    def add(f, loop):
        nonlocal cnt
        inp.extend((["-stream_loop", "-1"] if loop else []) + ["-i", f]); cnt += 1
        return cnt - 1
    for j in J:
        d = max(0.0, t0 - S[j]); L = E[j] - S[j] - d
        cut = f"trim=start={d:.3f}:duration={L:.3f},setpts=PTS-STARTPTS,settb=1/{FPS},fps={FPS}"
        if j == 0:
            g.append(f"[{add(opening, False)}]{cut}[l0]")
            continue
        k = j - 1
        bi, fi = add(loops[k], True), add(flows[k], True)
        tag = "l5a" if j == 5 else f"l{j}"
        g.append(f"[{bi}]{cut},format=gbrp[b{j}];[{fi}]{cut},format=gbrp[f{j}];"
                 f"[b{j}][f{j}]blend=all_mode=screen,format=yuv420p[{tag}]")
        if j == 5:
            # 畫面 5 繼續動：從 END_AT 起 DIM_S 秒淡到「同一段、預先調暗調淡」的版本，最後 FADE_OUT 秒再淡到 END_FLOOR（不到全黑）。
            # 用 xfade／fade（逐格），不用逐像素算式（太慢）；lutyuv 要保留 16 的黑位，不然會壓成全黑。
            a = END_AT - S[5] - d
            assert a > 0, "結尾變暗開始前要留在窗內"
            # 暗的版本＝周圍暗到 DIM_TO、佛像只暗到 STATUE_DIM，用柔和橢圓遮罩合在一起
            def dim(r, src, dst):
                c2 = r * r   # 色度跟著亮度和飽和度一起縮
                return (f"[{src}]lutyuv=y='16+(val-16)*{r}':u='128+(val-128)*{c2:.4f}':v='128+(val-128)*{c2:.4f}',"
                        f"format=gbrp[{dst}]")
            mi = add(smask, False)
            g.append(f"[l5a]split[l5p][l5q];[l5q]trim=start={a:.3f},setpts=PTS-STARTPTS,format=yuv420p,split[q1][q2];"
                     + dim(DIM_TO, "q1", "dbg") + ";" + dim(STATUE_DIM, "q2", "dst") + ";"
                     f"[{mi}]format=gbrp[dm];[dbg][dst][dm]maskedmerge,format=yuv420p,settb=1/{FPS},fps={FPS}[l5d];"
                     f"[l5p][l5d]xfade=transition=fade:duration={DIM_S}:offset={a:.3f}"
                     + ("[l5]" if END_FLOOR >= 1 else
                        # 淡到 END_FLOOR，不到全黑：原畫面 × END_FLOOR ＋ 淡到黑的版本 × (1 − END_FLOOR)
                        f",split[e1][e2];[e2]fade=out:st={L - FADE_OUT:.3f}:d={FADE_OUT}[e3];"
                        f"[e3][e1]blend=all_mode=normal:all_opacity={1 - END_FLOOR:.3f}[l5]"))
    prev = f"l{J[0]}"
    for j in J[1:]:
        g.append(f"[{prev}][l{j}]xfade=transition=fade:duration={X[j]}:offset={S[j] - t0:.3f}[v{j}]")
        prev = f"v{j}"
    g.append(f"[{prev}]trim=duration={t1 - t0:.3f},setpts=PTS-STARTPTS,setsar=1[bg]")
    ci = add(lst, False); inp[-2:-2] = ["-safe", "0", "-f", "concat"]
    g.append(f"[{ci}]fps={FPS},trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS,crop=420:260:0:820,format=rgba[c]")
    if t0 > 0:
        g.append("[bg][c]overlay=0:820,format=yuv420p[v]")
    else:   # 從頭輸出：第 0 格換成封面
        fi = add(COVER, False)
        g.append(f"[bg][c]overlay=0:820[bc];[{fi}]scale=1920:1080:flags=lanczos,setsar=1[cv];"
                 "[bc][cv]overlay=0:0:enable='eq(n,0)',format=yuv420p[v]")
    ai = add(AUDIO, False); inp[-2:-2] = ["-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}"]
    run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(g),
         "-map", "[v]", "-map", f"{ai}:a", "-t", f"{t1 - t0:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out])


if __name__ == "__main__":
    main()
