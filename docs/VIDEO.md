# 影片製作：流程、審美、規範與坑（給 AI 助手）

把做好的共修音檔做成 YouTube 影片：靜止圖 → 封面 → 生成會動的循環片段 → 驗收、修片段 → 合成 → 上傳文案。這份是影片的唯一文件，聲音的部分看 [CRAFT.md](CRAFT.md)、[WORKFLOW.md](WORKFLOW.md)。

用地藏菩薩 1,000 聲（20 分 46.8 秒）示範；成品 `work/out/地藏菩薩聖號1000聲.mp4`（1920×1080、24 fps、AAC 320k，約 840 MB）。指令都在 repo 根目錄執行；影像素材都在 `work/img/`，不進 git。

## 一、要做的是什麼

一句話：**畫面陪著聲音，讓人 20 分鐘都不被畫面打斷。**

- 影片是給人跟著念、閉眼也可以的；畫面只要安靜地在那裡。任何讓人「注意到畫面本身」的東西都是缺陷：跳動、變形、閃、看得出的遮罩或塗抹、AI 畫錯的手指和煙、文字。
- 但也不能像一張靜止圖：要有很淡的空氣流動，像真的在一個清晨的大殿裡。
- 結構跟著聲音走：從暗慢慢亮起，換場只在引磬處，唱完後慢慢暗下來。

## 二、審美（創作者確認過）

### 結構與節奏
- **開頭 → 5 個畫面 → 結尾**。每個畫面約 4 分鐘，是一段 15 秒片段做成的 13 秒無縫循環。
- **換場只在引磬處**（每 200 聲一次，3 秒淡化，以引磬為中心）。畫面變化慢而少。
- 時間軸（地藏版）：開頭 0～0:15 → 畫面 1 到 4:16.8 → 畫面 2 到 8:16.8 → 畫面 3 到 12:16.8 → 畫面 4 到 16:16.8 → 畫面 5 到結束。換場時間在 `build_video.py` 的 `CHANGES`，取自 `docs/video/events.csv` 的引磬。

### 畫面與構圖
- 同一座大殿、同一個暖金色調、寫實電影感；五個畫面一看就是同一個地方。
- 1 晨光大殿（全景，前景供桌）→ 2 地藏像近景 → 3 蓮花池（池邊站立的地藏像，鏡頭拉遠、蓮花多、晨霧）→ 4 菩薩背影望向殿門（供桌被佛像擋住只露左右兩端，門外蓮花池佔比大、有霧）→ 5 黃昏大殿。
- 畫面 1、5 的供桌照同一張「道具設定稿」（`work/img/video/桌子設定稿.png`），桌上有頌缽、香爐和一縷煙。
- 不要的：頌缽特寫、窗格樹影、燈海特寫（候選試過沒選）。

### 動態
- **只有細小的環境動態**：煙、燭火、光束微微閃動、光中微塵、窗外葉子輕輕擺、水面微波、霧。
- **鏡頭完全不動**：不推、不拉、不搖，也不能偷偷慢慢放大（見〈五〉）。
- **佛菩薩像完全靜止**：本體（含錫杖、蓮座）不能有呼吸、晃動；頭後光環、光、煙、燭火保留動態。
- **光環**：畫面 2 頭後要是一圈亮環，有一點亮光沿著環慢慢走（第一版生成的那種）；新生成的環暗而不動時，從舊片段把環的光搬過來（XE，創作者說喜歡）。
- **空氣流動層**：每個畫面都疊「很淡很淡」的流動薄霧＋光中微塵，兩者都要有。微塵要像真的灰塵時亮時淡，不是規律閃；點不能大、不能亮到邊緣銳利。定案：薄霧 0.012、微塵 300 顆（WJ＋WM）。比這濃的薄霧（VT／VZ／WA）太明顯；太淡的微塵完全看不見（WB）。

### 明暗與質感
- **開頭**：從約三分之一亮度慢慢亮起，不從全黑開始；暗的時候飽和度低一點，但 0.35 太低，選 0.6（WU；0.85 的 WY 沒選）。
- **結尾**：唱完（第 1,000 聲結束）後畫面 5 繼續動、慢慢變暗，不能停格；18 秒暗到 35%，最後 10 秒淡出到黑。**佛像要比周圍亮**：周圍暗到 35%、佛像一帶只暗到 80%（WZ；60% 的 WX 沒選）。
- **質感**：放大到 1080p，再疊一層「淡」的空氣感＋景深（用深度圖讓遠處柔一點、帶點光霧），減少 AI 感；強的版本不要。

### 細節要對
- 佛手是「1 拇指＋4 手指」，拇指看得出和手指不同。
- 煙從香爐升起、彎彎地飄，不能從花上冒出來，也不要直線往上。
- 光束是直的：窗光照原本的角度一路直到佛手，不能折。
- 屋瓦、窗格這類規則的紋理要整齊，不能變成波浪亂紋。

### 文字與計數器
- 生成的圖和影片都不能有任何文字（prompt 一律寫 no text、no Chinese characters、no calligraphy、no plaques、no couplets）。
- 計數器最後才在本機疊上去：左下角、只有數字（不放「/ 1000」），數字後面墊淡淡的暗光暈（`counter_png.swift d`）。

### 封面（YouTube 縮圖，也是影片第一幀）
封面是影片的承諾：點進來看到的，就是封面上那個安靜的大殿。要一眼認出「這是地藏菩薩聖號」，莊嚴、安靜，不是吸引點擊的花招。
- **用影片自己的畫面**，不另外畫：選佛像最大、最清楚的畫面 2，手機上縮成小圖也認得出。蓮花池（顏色多但佛像小）、晨光大殿（佛像太遠）沒選。
- **字少、橫書、從左到右**（YouTube 封面的閱讀習慣，直書沒選）：大字「地藏菩薩聖號」，小字「一千聲」，下方置中（定稿 E；右側兩行的 D 沒選）。不加「共修」之類的多餘字。
- **字的樣子**：魏碑，暖金色，和佛像同色調；字後一圈深色光暈，底部再壓一層暗漸層。右下角留給 YouTube 的時間標。
- **細節要對**：封面會被放大看，煙、手指都要修好。
- **靜止圖和字分開**：修好的靜止圖不壓字，之後可以直接拿去重新生成影片；字最後才疊。
- **封面放在影片第一幀**，之後才接開頭的慢慢亮起。

### 模型與花費
- 用便宜的模型：圖用 GPT Image 2.6（2K、`--quality low`），影片用 Seedance 2.0 Mini（720p），放大用 Bytedance Video Upscale。一開始就定用 Mini 不用 Seedance 2.5；後來創作者說 2.5 也可以試，但 15 秒 720p 要 105 點（480p 或 draft 45、1080p 240），Mini 只要 15，重抽一次 Mini 就解決的話不用 2.5。

## 三、規範（和創作者一起做影片）

- **先確認靜止圖，再生成影片**；**先看 720p，確認後才放大到 1080p**。生成前一定先報點數（`higgsfield generate cost` 同樣參數查）。
- **試聽片段只渲染一段**：`build_video.py OUT 起 訖`，約 30 秒，選在要檢查的畫面裡（避開換場淡化中間，程式會擋）。完整 20 分鐘要創作者明確同意才做。
- **一次改一件事**：說清楚「要改／不動／點數」。檔案放 `work/listen/`，字母編號加中文說明（例如 `XG-畫面2-重新生成-不縮放-佛像固定加光圈-本機放大預覽.mp4`）。
- **直接把檔案傳給創作者**，一個檔案一則、各自附說明（編號＋改了什麼＋新／舊），連同對照檔一起傳。
- **送出前自己先看**：抽幾格放大看手指、煙、光、屋瓦、光環；新片段一定先跑 `video_check.py` 量縮放和頭尾差。
- **形容詞不照字面理解**：「飽和度太低」「要亮一點」拿不準時做 2～3 個方向（例如開頭 WO／WU／WY、結尾 WT／WX／WZ），附量到的數字。
- **修不好就重生成，不要硬修**：本機塗抹、搬煙、把縮放拉回去，創作者都看得出「痕跡」或「很奇怪」。靜止圖有錯先修靜止圖（局部重繪），再用它重新生成。
- **音訊用定稿的 wav**：影片不重新處理聲音；如果有改到聲音，照 AGENTS.md 去雜點並報數字。
- **記錄**：影片的新取捨、新坑、流程改動都寫在這份文件。

## 四、流程

```
起始參考圖 ─→ 1 靜止圖（GPT Image 2.6）→ 2 檢查、局部重繪（Nano Banana）→ work/img/video/final/
                                              └→ 3 封面（cover.swift）→ work/img/cover/封面-定稿.jpg
final/ 的靜止圖 → 4 生成 15 秒片段（Seedance 2.0 Mini 720p，頭尾同一張圖）→ clips/
             → 5 驗收（video_check.py、看細節）→ 不行就重生成
             → 6 放大（Bytedance Upscale 1080p）→ up/
             → 7 修片段（佛像固定、光環、背景）→ up/*-靜像.mp4、*-修背景.mp4
深度圖 → 8 空氣感、流動層（build_video 第一次跑時做，放 pre/）
音檔＋計數器時間 → 9 合成（build_video.py）→ work/out/*.mp4（第一幀＝封面）
             → 10 上傳文案（標題、簡介、章節、AI 標示）
```

### 1. 靜止圖（GPT Image 2.6，每張 1.25 點）
- 設定：`higgsfield generate create gpt_image_2_6 --aspect_ratio 16:9 --resolution 2k --quality low --image 參考圖 --prompt "..." --wait`。
- **一張接一張用參考圖**，保持同一座大殿：先把起始參考圖重畫一次（順便去掉上面的書法字），之後每張都用它（或前一張）當參考。
- **道具先做設定稿**：供桌一組（矮木桌、頌缽與蓮花墊、木槌、蓮花香爐和一縷煙）做成「同一組物件的正面＋四分之三視角」設定稿，畫面 1、5 用「第一張參考圖保持不變，只把前景的桌子換成第二張參考圖的那一組」。
- Prompt 的固定結尾：`Keep the same temple hall, the same warm golden palette and the same photoreal cinematic style as the reference image. Calm, serene, still composition. Absolutely no text, no letters, no Chinese characters, no calligraphy, no signs, no plaques, no watermark, no logo.`
- 要改構圖就寫清楚「保持參考圖不變，只改這兩件事：1)… 2)…」，例如畫面 4：把供桌移到佛像前面只露兩端、門外加霧。
- 每個畫面做 2～4 個候選給創作者選；定稿複製到 `work/img/video/final/k-名稱.png`。

### 2. 檢查與局部重繪
放大看：煙從哪裡出來、手指數、光線方向、規則紋理、有沒有字。有錯就局部重繪，**不要**用 GPT Image 2.6 修（它會整張重畫，位置偏移、手指排成五根一樣的）。

**Nano Banana 3 局部重繪**（2k 0.75 點、4k 2 點；格式錯誤被拒不扣點）：
1. 遮罩：和原圖同尺寸的灰階 PNG，白＝重畫、黑＝不動。只蓋要改的區域，避開花、燭台、佛身；煙要彎就留夠寬的空間（太窄的直條只會長出直線）。先半透明疊在原圖上看過再送。
2. 上傳遮罩：`higgsfield upload create mask.png --json`，取得 id 和 url。
3. `--mask` 是物件，不能直接給檔名（會報 `mask should be object`）。寫成 JSON 檔，`type` 一定要是 `media_input`：`{"id":"<上傳id>","type":"media_input","url":"<上傳url>"}`。
4. `higgsfield generate create nano_banana_3 --prompt "..." --image-references 原圖.png --mask @mask.json --resolution 2k --aspect_ratio 16:9 --wait`。
5. Prompt 分項寫每一塊要改成什麼，最後寫「遮罩外保持不變」「No text」。
- 舊的 Nano Banana 2（`nano_banana_flash`，1.5 點）寫法是 `--is_inpaint true` 加 mask 媒體；512×512 裁切修手也可以。
- 地藏版修過：去掉蓮花苞上的煙、從左香爐升起一縷往左上彎的煙、右手 1 拇指＋4 手指 → `final/2-地藏像近景-煙手修正.png`。
- **本機可以修的**：只有「把某個東西照原本的樣子延伸」這種。畫面 2 第一道窗光在靜止圖就折了，用 `video_ray_fix.py` 沿光取剖面、減掉折下去的那段、照第一段角度補畫回去（不花點數）。

### 3. 封面
1. 選畫面：佛像最大、最清楚的那張修好的靜止圖。
2. 疊字：`swift scripts/cover.swift LAYOUT 靜止圖 OUT.jpg`，等比裁成 1280×720，魏碑暖金字＋深色光暈＋暗漸層。版型 `e` 下方置中橫書（定稿）；`d` 右側兩行橫書；`a` 右側直書；`b`、`c` 是蓮花池、大殿的版型。換佛號改 `cover.swift` 裡的字。
3. 做 2～3 個方向給創作者比較，選定的複製成 `work/img/cover/封面-定稿.jpg`（約 300 KB，YouTube 上限 2 MB）。
- 字型魏碑（WeibeiTC-Bold）是系統下載字型，腳本直接註冊字型檔，PostScript 名稱沒有連字號。ffmpeg 沒有 drawtext，字一律用 Swift（AppKit）畫。

### 4. 生成片段（Seedance 2.0 Mini，720p，1 點／秒）
- `higgsfield generate create seedance_2_0_mini --prompt "..." --start-image 靜止圖 --end-image 靜止圖 --duration 15 --resolution 720p --aspect_ratio 16:9 --generate_audio false --wait`。頭尾格用同一張圖，片段才接得回去。
- Prompt 範本：`Only subtle ambient motion in an otherwise still scene: <每個會動的東西，一項一項寫，越具體越好>. The <佛像，連臉、手、手指、錫杖、寶珠>, <其他不動的東西> stay perfectly still and unchanged. Locked-off static camera, absolutely no camera movement, no zoom, no pan. No people, no text, no letters, no watermark. Photoreal, calm, meditative, slow, subtle.`
- 開頭片段：`starts in near darkness and slowly, gradually brightens as warm morning sunlight grows through the lattice windows...`；但生成的亮法不好控制，地藏版用本機 `video_ramp.py` 重做亮度曲線：從約 1/3 亮度平滑亮到全亮（11 秒，暗時低飽和），存成 `clips/開頭-慢亮.mp4` 再拿去放大。生成的結尾片段變暗太快，不用；結尾在合成時做。
- 地藏版：開頭＋循環 1～5 共 105 點；畫面 2 後來重生成兩次（各 15 點）。

### 5. 驗收新片段（每段都做，不花點數）
1. `.venv/bin/python scripts/video_check.py clips/片段.mp4 [佛像遮罩.png]`：印出每 2 秒的水平／垂直縮放和頭尾差。14 秒時縮放 ≤0.5%、頭尾差 ≤8 可以用；超過就重生成（同 prompt 再抽一次通常就好）。
2. 抽 3 格（開頭、中間、結尾）放大看：佛像有沒有「呼吸」、手指、煙的位置、光束、屋瓦。
3. 再看 prompt 要求的動態有沒有出來（例如窗外葉子每半秒有變化）。

### 6. 放大（Bytedance Video Upscale，約 3 點／段）
`higgsfield generate create bytedance_video_upscale --video clips/片段.mp4 --resolution 1080p --fps 24 --model_version standard --preset aigc --wait`，放 `work/img/video/up/`。放大後格數可能和 720p 不同（地藏版舊的 `up/循環2.mp4` 只有 313 格，720p 有 361 格），要逐格對應兩段片段時先 `ffprobe -count_frames` 對過。

### 7. 修片段
- **佛像固定＋搬光環**（`video_scene2b.py [preview]`）：佛像本體用遮罩（`depth/mask_still_2.png`）固定成某一格；頭後光環只搬「環本身多出來的光」：環帶裡每個角度用帶內外兩緣的亮度拉一條直線當底，亮度 − 底＝環的光，新片段減掉自己的環光、加上舊片段同一格的環光。兩緣剛好是 0，不會有接縫。顏色只搬亮度、乘舊環的暖色，只在最亮處稍微偏黃白、直接加。`preview` 用 720p 在本機放大，放大前就能先給創作者看。
- **換回不動的背景**（`video_bg_still.py k`）：輸出＝每格＋遮罩×（靜止圖−片段的時間中位數），只換 Seedance 畫壞的靜態區域（畫面 3 的屋瓦），會動的煙、葉子照留。影片是靜止圖直接拉成 16:9 再平移幾 px（相位相關自動找）；顏色對平均和標準差。
- 每個畫面要用哪個檔，寫在 `build_video.py` 的 `loop_src`。換了來源要刪掉 `work/img/video/pre/` 裡那個畫面的快取（`循環k.mp4`、`流動k.mp4`、`refk.png`）。

### 8. 空氣感與流動層
- 深度圖：每個畫面一張（Higgsfield 的 Depth Anything，白＝近、黑＝遠），放 `work/img/video/depth/`。
- `video_air.py`：離焦點越遠越模糊（`BLUR` 2.2 px）、越遠越蓋一層畫面自身的大範圍柔光（`HAZE` 0.12）；每個畫面的焦點深度在 `FOCUS`。
- `video_flow.py`：每個畫面一段 60 秒流動層（薄霧 `FOG_A` 0.012、微塵 `DUST_N` 300、`DUST_A` 0.32），合成時用 screen 疊。
- 這兩步由 `build_video.py` 第一次跑時自動做，結果放 `pre/`，之後重用。

### 9. 合成（`build_video.py`）
```bash
.venv/bin/python scripts/timestamps.py                 # 計數器時間 → docs/video/（音檔定稿後做一次）
.venv/bin/python scripts/build_video.py work/listen/XX-說明.mp4 262 290   # 試看一段（約 2 分鐘）
.venv/bin/python scripts/build_video.py work/out/地藏菩薩聖號1000聲.mp4  # 全長（創作者同意後；約 10 分鐘）
```
- 結構：第一幀封面 → 開頭（2 秒淡進畫面 1）→ 5 個畫面的循環（每段 15 秒，尾巴 2 秒淡進開頭，做成 13 秒無縫循環，也蓋掉放大器第 0 格的跳動）→ 結尾。
- 主要參數：`OPEN_SAT0` 0.6（開頭暗時飽和度）、`SCENE_X` 3 秒（換場）、`CHANGES`（換場時間）、`END_AT` 1216.8（開始變暗）、`DIM_TO` 0.35、`STATUE_DIM` 0.8（佛像一帶用柔和橢圓遮罩 `STATUE_C`、`STATUE_R`）、`FADE_OUT` 10 秒。
- 第一幀：從 0 秒輸出時，把封面放大到 1920×1080，用 `overlay enable=eq(n,0)` 換掉第 0 格；不插入新格，長度和音畫同步不變。換封面只要換 `封面-定稿.jpg`。
- 計數器：`counter_png.swift d` 每一聲一張透明 PNG，照 `docs/video/counter.csv` 的時間疊在左下角。
- 出完檢查：`ffprobe` 看長度（要和音檔一樣）、解析度、fps、音訊；抽第 0、1 格確認第 0 格是封面（和封面圖的平均差只剩壓縮誤差，約 1）。

### 10. YouTube 上傳文案
- **標題**：佛號＋聲數＋用途，短。不放表情符號、不誇大。
- **簡介**第一段說這是什麼（佛號、聲數、長度、怎麼用），接著是章節、使用方式、AI 生成標示、製作說明。全程只有佛號，簡介也不加經文以外的宣傳字。
- **章節**：YouTube 規定第一個章節從 0:00 開始、至少 3 個、每個至少 10 秒。用每 100 聲（引磬）當章節，時間取 `docs/video/counter.csv`（第 1、101、201…901 聲的開始秒數，捨去到整秒）。
- **AI 標示**：上傳時在「變造或合成內容」勾選「是」，簡介也寫明畫面和聲音由 AI 生成。
- **縮圖**：上傳 `封面-定稿.jpg`（和第一幀相同）。
- **連到 GitHub**：簡介最後只放一行 GitHub 連結，不介紹工作流（創作者確認）；工作流的介紹放在 GitHub 的 README（繁中、英文、日文）。
- **發布後回填到 GitHub**：拿到影片網址後，
  1. 三個 README 的〈試聽〉（Listen／試聴）最上面加一行影片連結；〈現況〉表的影片那一行改成「已發布」。
  2. repo 的 About 網站欄設成影片網址：`gh repo edit nevenhsu/dizang-chant --homepage <影片網址>`（對外公開，先問創作者）。
  3. commit、push 前都先問創作者。

地藏版簡介草稿（**待創作者確認後才用**）：

```
地藏菩薩聖號 一千聲｜共修念誦 20 分鐘

「地藏菩薩」聖號 1,000 聲，每聲約 1.2 秒，共 20 分 47 秒。
女眾領唱、男眾低八度相和，頌缽襯底，每 100 聲一聲引磬提示。左下角的數字是第幾聲，可以跟著念、跟著數。

章節
0:00 開頭
0:15 第 1 聲
2:16 第 101 聲
4:16 第 201 聲
6:16 第 301 聲
8:16 第 401 聲
10:16 第 501 聲
12:16 第 601 聲
14:16 第 701 聲
16:16 第 801 聲
18:16 第 901 聲
20:16 圓滿

本影片的人聲、頌缽與畫面皆由 AI 生成（Higgsfield 與開源模型），並經人工逐段聆聽、修整。
製作方法與原始碼：https://github.com/nevenhsu/dizang-chant
```

### 點數（地藏版實際花費）
| 項目 | 單價 | 備註 |
|---|---|---|
| 靜止圖 GPT Image 2.6（2K、low） | 1.25／張 | 每個畫面 2～4 個候選 |
| 局部重繪 Nano Banana 3（2k） | 0.75／次 | Nano Banana 2 修手 1.5 |
| 片段 Seedance 2.0 Mini（720p） | 1／秒 | 開頭＋5 段 105；畫面 2 重生成 2×15 |
| 放大 Bytedance Upscale（1080p） | 約 3／段 | |
| 深度圖 Depth Anything | — | 放大＋深度合計約 24 |
| 合成、空氣感、計數器、封面字 | 0 | 都在本機 |

## 五、坑

### 生成
- **Seedance 會偷偷縮放**：prompt 寫了 locked-off、no zoom，頭尾格也同一張圖，畫面 2b 還是整段慢慢放大 1.6～2%（越右邊位移越大，柱子 13 px@720p）。佛像固定後周圍看起來被拉長，尾巴也接不回開頭。逐格擬合仿射拉回去（XF）數字很好看（頭尾差 20.5 → 8.5），創作者卻說「變很奇怪」；同 prompt 重生成一次（2c）就只剩 0.4%。**量到就重生成，不要硬拉。**
- **Seedance 會讓佛像「呼吸」、畫錯手指**：用遮罩固定成同一格（佛像本體含錫杖、蓮座），那一格的手修好；不必重新生成。其他畫面的佛像量過沒動。
- **Seedance 會畫壞靜態細節**：屋瓦變成波浪亂紋、光束被畫彎。只有背景壞時用 `video_bg_still.py` 換回靜止圖；但靜止圖本身的毛病（光在靜止圖就折了）換不掉，要先修靜止圖。
- **光環可能變暗、不動**：重生成的畫面 2 頭後光環變成一圈暗環。從舊片段搬光時，整條環帶換成舊版會留下明顯的「甜甜圈」帶（XD，「光圈遮罩太明顯」）；逐通道搬，亮點會偏青（舊環紅色已到頂 255）；越亮越白＋screen 會整圈變銀白。只搬亮度、乘暖色、直接加才對。
- **GPT Image 2.6 不適合局部修**：會整張重畫、位置偏移。局部修用 Nano Banana 局部重繪。
- **生成的開頭／結尾亮度變化不好控制**：結尾變暗太快。開頭用本機亮度曲線，結尾在合成時做。
- Higgsfield 偶爾回 503／520，不扣點，重試即可。

### 本機處理
- **本機搬東西看得出痕跡**：把會動的煙從花後面搬到香爐（XB），創作者說「有明顯的痕跡」；煙疊在金色佛座上也幾乎看不見（要 ×2.5 才看得到）。本機修煙（形態學抽出再搬或另畫）也一樣。改成修靜止圖再重生成。
- **平移不能用 np.roll**：底部會捲到頂端，畫面頂端出現一條細帶。用 `scipy.ndimage.shift(..., mode="nearest")`。
- **顏色對齊用平均和標準差**：用線性回歸會把對比壓低（增益 0.83）。
- **yuv↔rgb 每轉一次會暗**：所有 ffmpeg 濾鏡串開頭加 `sws_flags=bicubic+accurate_rnd+full_chroma_int`，rgb24 管線的 scale 也要加 `accurate_rnd+full_chroma_int`；不加的話每轉一次暗 0.25～1.2。
- **逐像素 blend 算式太慢**：20 分鐘跑不完。變暗用「預先調暗的同一段」做 xfade；lutyuv 調暗要保留 16 的黑位。
- **遮罩圖接 xfade 會報「Failed to configure output pad」**：maskedmerge 之後加 `format=yuv420p,settb=1/24,fps=24`，時間基準才對得上。
- **`up/開頭.mp4` 燒進去的飽和度是 0.35**：要改開頭飽和度，用 `hue=s` 照同一條曲線補回（`OPEN_SAT0`），不用重做開頭片段。
- **ffmpeg 沒有 drawtext／subtitles 濾鏡**：字用 Swift（AppKit）畫成 PNG 再疊。
- **1080p 整段讀進記憶體約 9 GB**：一格一格串流處理。
- 從管線讀第一格就關掉時，ffmpeg 會印「Broken pipe」，無害。

## 六、做另一部影片要改什麼

1. **靜止圖**：換成新佛號的佛菩薩像（例如阿彌陀佛、觀世音菩薩），照〈四〉1 一張接一張做；五個畫面的構圖可以沿用（大殿全景、佛像近景、戶外水景、背影望門、黃昏）。
2. **封面**：`cover.swift` 裡的字改成新佛號和聲數。
3. **計數器**：音檔定稿後跑 `timestamps.py`，`build_video.py` 的 `CHANGES`（換場時間）、`END_AT`（最後一聲結束）照新的 `events.csv`、`counter.csv` 改。
4. **佛像遮罩**：每個有佛像的畫面量過會不會「呼吸」；會的話做遮罩、固定成一格。`STATUE_C`、`STATUE_R`（結尾佛像較亮的範圍）照新構圖改。
5. **焦點深度**：`video_air.py` 的 `FOCUS` 照新畫面改。
6. **簡介**：照〈四〉10 換佛號、聲數、章節時間。

## 七、檔案

| 腳本 | 做什麼 |
|---|---|
| `scripts/build_video.py` | 合成：封面第一幀、開頭、5 個循環、換場、結尾、計數器、音檔 |
| `scripts/video_check.py` | 驗收新片段：整體縮放、頭尾差 |
| `scripts/video_scene2b.py` | 畫面 2：佛像固定、光環從舊片段搬過來 |
| `scripts/video_bg_still.py` | 用靜止圖換回 Seedance 畫壞的靜態背景（畫面 3 屋瓦） |
| `scripts/video_ray_fix.py` | 靜止圖：把折掉的窗光照原角度拉直 |
| `scripts/video_ramp.py` | 開頭：從約 1/3 亮度平滑亮起、暗時低飽和（做出來再拿去放大） |
| `scripts/video_air.py` | 空氣感＋景深（用深度圖） |
| `scripts/video_flow.py` | 流動薄霧＋微塵層 |
| `scripts/counter_png.swift` | 計數器透明 PNG |
| `scripts/cover.swift` | 封面疊字 |
| `scripts/timestamps.py` | 計數器與法器時間 → `docs/video/` |

| 資料夾（`work/img/`） | 內容 |
|---|---|
| `video/final/` | 定稿靜止圖（不壓字） |
| `video/clips/` | Seedance 720p 原檔 |
| `video/up/` | 1080p 放大與修好的片段 |
| `video/depth/` | 深度圖、佛像遮罩 |
| `video/pre/` | 合成用快取（換來源就刪掉對應的檔） |
| `cover/` | 封面候選與 `封面-定稿.jpg` |

已不用的做法：`video_statue_still.py`（舊畫面 2 固定佛像＋貼修好的手，改由重生成＋`video_scene2b.py`）、`video_smoke_move.py`（搬煙，痕跡明顯）。
