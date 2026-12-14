# 佛號共修音檔製作（dizang-chant）

![地藏菩薩：清晨大殿、地藏菩薩像與頌缽](docs/img/cover.jpg)

**中文** ｜ [English](README.en.md) ｜ [日本語](README.ja.md)

用 AI 製作品質好、聽得久的佛號共修音檔：讓 AI 人聲聽起來像一群真人在大殿裡齊唱，聽的人跟著念，漸漸專心。

這個 repo 用 **「地藏菩薩」聖號 1,000 聲** 示範整套做法。程式、審美原則、量測方法和踩過的坑都在這裡，可以拿來做其他佛號（阿彌陀佛、觀世音菩薩等）。

## 試聽

- **YouTube 影片**：[地藏菩薩聖號 1000 聲｜千聲千日 共修念誦](https://youtu.be/7wQwbNA7Tf4)（20 分 47 秒，左下角有計數）
- **完成的音檔（第 2 版）**：[地藏菩薩聖號 1000 聲（MP3，20 分 47 秒，約 50 MB）](https://github.com/nevenhsu/dizang-chant/releases/download/v2/dizang-chant-1000-v2.mp3)
- **優化前後對照**（同一段落）：

  | 段落 | 原始 | 優化後 |
  |---|---|---|
  | 開頭 0～45 秒 | [v1-open](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-open.mp3) | [v2-open](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-open.mp3) |
  | 第 100 聲（引磬、換組） | [v1-line100](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-line100.mp3) | [v2-line100](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-line100.mp3) |
  | 結尾 50 秒 | [v1-end](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-end.mp3) | [v2-end](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-end.mp3) |

- **每一輪優化的試聽檔**：[listening-trials](https://github.com/nevenhsu/dizang-chant/releases/tag/listening-trials)（205 個，約 30～50 秒）。代號對應 [docs/LESSONS.md](docs/LESSONS.md) 的取捨，`-ref` 是那一輪的對照組。

## 這個示範

- 「地藏菩薩」佛號唱誦 1,000 聲：女眾 4 位領唱與帶唱，男眾 3 位低八度相和。
- 所有聲音在同一個大殿裡，每位歌者有自己的遠近。
- 頌缽襯底（432 調音），越到後面越疏；每 100 聲一聲引磬提示。
- 結構：慢唱起頭、一位一位加入 → 每 100 聲換一組帶唱 → 整體慢慢變深 → 唱完最後一字，接餘響、頌缽、引磬，然後安靜。

人聲是 AI 生成的：先生成一句念誦，用程式排出旋律和節奏，再轉換成自然人聲、逐層修復，最後混進大殿。旋律參考法鼓山[「阿彌陀佛四字佛號」](https://youtu.be/lbHBOmmYDmY)的四句一組齊唱。

> 全程只有佛號，沒有其他文字。音源由 AI 生成（Higgsfield Seed Audio 與開源模型），公開發布時請標示 AI 生成。

## 做其他佛號

- **給 AI 助手的教學**：[docs/NEW_CHANT.md](docs/NEW_CHANT.md)：要問創作者什麼、要改哪些檔案、照什麼順序做。
- **審美和優化邏輯**：[docs/CRAFT.md](docs/CRAFT.md)：怎麼把「雜音」「機器人」「麻」翻成可以量、可以修的東西。
- **踩過的坑**：[docs/LESSONS.md](docs/LESSONS.md)：每一次試過、放棄、選定的做法，都附數字。

## 影片計數器

做影片時，畫面上的「第幾聲」用 [docs/video/](docs/video/) 的時間點：
- `counter.csv`：每一聲的開始秒數和時間碼（第 1 聲從 15.000 秒開始，第 1,000 聲 1215.600 秒）。在這一聲開始時顯示這個數字，到下一聲開始前都不變。
- `counter.srt`：同樣的內容做成字幕（「n / 1000」），可以直接匯入大部分剪輯軟體。
- `events.csv`：頌缽和引磬敲響的時間。

這些時間由 `scripts/timestamps.py` 從混音的時間軸算出，和 `verify.py` 檢查每聲開頭用的是同一組時間。

## 現況（2026-12-13）

| 部分 | 狀態 |
|---|---|
| 旋律、節奏（四句一組、每聲 1.2 秒、純律、A=432） | 已確認 |
| 人聲：Seed-VC 換聲（S3）＋ SRS 人聲修復兩次，電磁聲最少 | 已確認（GK-c、GY、HA-b） |
| 男聲：小聲、抹開脈衝，不「麻」 | 已確認（HC-b） |
| 子音：「菩薩」氣音逐層壓低；開頭慢起的「菩」另外壓 | 已確認（GQ-b、HD-b） |
| 空間：同一個大殿，每人依遠近送迴響，補高頻不貼耳 | 已確認（GN-b、GO-a、GP-b、GF） |
| 結構：慢唱起頭、三遍唱法輪流、漸深、頌缽漸疏、不淡出的結尾 | 已確認 |
| 1,000 聲完整輸出（−16 LUFS）、程式驗證 | 第 2 版已輸出（2026-12-11），已上傳 Release |
| YouTube 影片（5 個畫面、封面第一幀、計數器） | 已發布（2026-12-14，[YouTube](https://youtu.be/7wQwbNA7Tf4)）；做法見 [docs/VIDEO.md](docs/VIDEO.md) |
| 影片計數器時間點 | 已完成（`docs/video/`） |

下一步見 [docs/WORKFLOW.md 的〈待辦〉](docs/WORKFLOW.md#待辦)。

## 做法一覽

```
一句念誦（AI 生成）
  → 排旋律、節奏（只拉母音，子音不動）
  → Seed-VC 轉成自然人聲
  → 修回旋律、改純律、調到 432
  → 降噪 → SRS 人聲修復兩次 → 收拾修復的副作用（高頻、子音、男聲脈衝）
  → 每人依遠近放進同一個大殿，組成 5 組帶唱
  → 時間軸：開頭慢起、頌缽、引磬、漸深、結尾
  → 去雜點、響度 −16 LUFS → 成品
```

## 影片

音檔做成 YouTube 影片：5 個大殿畫面，每個是一段很安靜、會微微動的無縫循環（煙、燭火、光中微塵、窗外葉子），在引磬處換場；左下角是第幾聲；第一幀是封面。

```
AI 靜止圖（同一座大殿，一張接一張用參考圖）
  → 檢查手指、煙、光線，有錯用局部重繪修
  → 封面：靜止圖＋魏碑字，也是影片第一幀
  → 生成 15 秒片段（頭尾同一張圖）→ 量鏡頭有沒有偷偷縮放，有就重生成
  → 放大 1080p → 佛像固定、光環修回來 → 疊很淡的空氣感、流動薄霧、微塵
  → 合成：開頭慢慢亮起 → 5 個畫面 → 結尾變暗（佛像保持較亮）＋計數器＋音檔
```

流程、審美、規範、踩過的坑和 YouTube 簡介範本見 [docs/VIDEO.md](docs/VIDEO.md)。

## 優化過的問題

第 1 版完成後，創作者戴耳機逐段聽，提出下面這些問題。每一項都先量出來源，再做 2～3 個方向讓創作者選。

| 聽到的問題 | 原因 | 做法 |
|---|---|---|
| 電話聲、收音機聲、破麥克風 | AI 換聲（Seed-VC）帶來 2～6 kHz 的刺耳 | 換聲改用 100 步、cfg 0 的設定；最後加 SRS 人聲修復 |
| 電磁聲、像機器人 | 諧波之間的縫隙太深、太乾淨，像合成器 | SRS 處理兩次；關掉會加深縫隙的「諧波間清理」；不在混音後挖子音 |
| 雜點、吱吱聲 | 處理過程留下的孤立小尖峰；SRS 又長回高頻 | SRS 後再低通；每次輸出都去雜點，並報去雜點前後的數字 |
| 氣音、吐氣聲（「菩薩」） | 子音送氣的高頻；後面補高頻時又被放大 | 每層在無聲的片段壓 10 dB；開頭慢唱的「菩」整字高頻再壓 8 dB |
| 男聲「磁性太麻」 | 男聲每個聲門脈衝太尖 | 全通濾波把脈衝抹開 4 毫秒，男聲再小 3 dB |
| 齊唱「麻麻的」 | 各層音高起伏不同，彼此拍頻 | 各層往音符收攏一半；拿掉起伏最大的一位 |
| 貼耳、悶 | 人聲太乾、高頻不足 | 補高頻的空氣感，再放進大殿 |
| 共鳴混在一起、暈 | 好幾種迴響疊在一起 | 所有聲音（人聲、頌缽、引磬）放進同一個大殿 |
| 每個人站在同一個距離 | 每層的音量、音色、迴響都一樣 | 依距離調直達聲的音量和高頻，遠的人送進大殿多一點；最近的人也不太乾 |
| 開頭像突然出現 | 節奏太快（不是音量） | 前 5 聲慢唱，一句加入一兩位 |
| 久聽有重複感 | 同一段反覆 | 5 組帶唱每 100 聲輪替，三遍唱法輪流，頌缽力道隨機 |
| 結尾太小聲 | 改大殿後法器和餘響的音量跑掉 | 全片重新校準結尾的頌缽、引磬、餘響 |

試過但失敗的方向（踩過的坑）同樣重要，例如：
- 開頭直接把整段混好的唱誦減速 → 一聽就是後製減速（子音、迴響也被拉長）。
- 換聲之後再拉長母音 → 機械聲、嗡嗡聲。改成換聲之前就排好慢的節奏，讓模型自己唱出長母音。
- 混音後挖「菩薩」的高頻 → 帶出電磁聲，像機器人。
- 女聲「諧波間清理」→ 聲音更像合成器。
- 男聲低通 → 反而更粗糙。
- 每段各疊一層迴響 → 很暈。
- 用去雜點後的數字比雜音 → 選錯版本。

完整的坑和量測數字見 [docs/LESSONS.md](docs/LESSONS.md)（第 2 版精修的坑在〈二之一〉）。

每一步的指令和參數見 [docs/WORKFLOW.md](docs/WORKFLOW.md)，每一步為什麼這樣做見 [docs/CRAFT.md](docs/CRAFT.md)。

## 重建

```bash
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
brew install ffmpeg
```

`work/` 放所有音檔素材和中間檔，不進 git。有現成的 `work/`，就可以從「組合聲部」開始：

```bash
scripts/build_all_variants.sh          # 5 組帶唱 + 領唱 → work/var/f*.wav
scripts/build_intro.sh                 # 開頭慢起 → work/var/intro_f.wav
.venv/bin/python scripts/render.py OUT.wav 0 45      # 試聽一段（秒），之後照 WORKFLOW〈8〉去雜點、對齊響度
scripts/build_full.sh                  # 全長成品＋驗證 → work/out/地藏菩薩聖號1000聲.{wav,mp3}
```

從頭重做人聲（`scripts/clean_layers.sh`）需要 Seed-VC、DeepFilterNet 和 SRS 的環境，見 [docs/WORKFLOW.md](docs/WORKFLOW.md)。

## 文件

- [AGENTS.md](AGENTS.md)：給 AI 助手的工作守則（先讀）
- [docs/NEW_CHANT.md](docs/NEW_CHANT.md)：用這個專案做其他佛號（給 AI 助手）
- [docs/CRAFT.md](docs/CRAFT.md)：品味、審美和聲音優化的邏輯；聽到的問題怎麼翻成數字
- [docs/WORKFLOW.md](docs/WORKFLOW.md)：完整流程、每步指令與參數、待辦
- [docs/VIDEO.md](docs/VIDEO.md)：影片（靜止圖、封面、生成與修片段、合成、YouTube 簡介）的流程、審美與坑
- [docs/LESSONS.md](docs/LESSONS.md)：踩過的坑、創作者每一次的取捨和數字

## 第三方工具

這個 repo 沒有內附第三方程式碼，各工具依各自授權使用：

- [Seed-VC](https://github.com/Plachtaa/seed-vc)：歌聲轉換。本專案的修改見 `patches/`。
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet)：降噪。
- [Smule Renaissance Small](https://huggingface.co/smulelabs/Smule-Renaissance-Small)：人聲修復。
- [pyworld](https://github.com/JeremyCCHsu/Python-Wrapper-for-World-Vocoder)：音高分析。
- ffmpeg
