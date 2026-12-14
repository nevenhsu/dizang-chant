# 製作流程

說明：
- 指令都在 repo 根目錄執行，素材都在 `work/`。
- 每一步都標了「為什麼這樣做」。要改流程之前，先看 [LESSONS.md](LESSONS.md)，確認不會重踩舊坑。

## 總覽

```
一句念誦（Seed TTS，女 / 男）
  → psola2：排成旋律、節奏（子音不拉長，只拉母音）               work/nat2/
  → Seed-VC S3：轉成自然人聲，保留音高（100 步、cfg 0）           work/svc/s3/
  → psola4ji：修回旋律＋改純律＋調到 A=432（一次完成）            work/clean/p_*
  → declick：補平爆點                                             work/clean/*
  → layer_filters pre：男聲 4k 低通、Evie 閘門                    work/clean/v_*
  → DeepFilterNet：逐層降噪                                       work/dfn/*
  → layer_filters post：女 6k／男 4k 低通＋字間閘門               work/dfn/w_*
  → SRS ×2：人聲修復（去收音機感、削弱電磁聲）
  → layer_filters lp：再低通（SRS 會長回高頻）
  → layer_filters cons：子音氣音 −10 dB
  → mensoft：男聲聲門脈衝抹開 4 ms（去「麻」）
  → pu_intro：開頭慢起的「菩」整字高頻 −8 dB
     （以上一次跑完：scripts/clean_layers.sh，循環層 w_ 和開頭層 w_i_ 都做）
  → build_variant：每人依遠近放進同一個大殿 → 薩柔化 → 去刺耳 → 左右平衡   work/var/f*.wav（14.4 秒無縫循環）
  → build_intro：開頭慢起混音                                     work/var/intro_f.wav
  → render：時間軸（頌缽、引磬、帶唱輪替、漸深、補高頻、頭尾）
  → fixstereo（PAD=1）→ deblip → finalize（−16 LUFS、−1.5 dBTP）  成品：scripts/build_full.sh
```

## 1. 旋律與節奏（已定）

- **來源**：分析法鼓山「阿彌陀佛四字佛號」（https://youtu.be/lbHBOmmYDmY），結果是四句一組、A 大調五聲音階：

  | 句 | 地 | 藏 | 菩 | 薩 |
  |---|---|---|---|---|
  | 1 | A3 | A3 | A3 | F#3 |
  | 2 | A3 | A3 | A3 | B3 |
  | 3 | C#4 | C#4 | E4 | C#4 |
  | 4 | B3 | B3 | C#4 | B3 |

  女聲唱這個音域，男聲唱低八度，只有同度或八度齊唱，沒有和弦。
- **節奏**：每聲 1.2 秒，1,000 聲剛好 20 分鐘。四句是一個循環，共 4.8 秒。
  - 一聲裡四個字的時間比例是 0.22／0.31／0.20／0.27，合計 1.08 秒，句尾留 0.12 秒換氣。
- **調音**：
  - 先改成以 A 為主音的純律：B +3.9、C# −13.7、E +2.0、F# −15.6 音分。
  - 在 `psola4ji` 就把音高乘 0.981818，調到 A=432（原本在混音後用 asetrate＋atempo，會多出雜音，已改掉）。
- **「地」是第四聲**：保留部分自然下滑（DEV 0.5）。整個拉平會變成電子音。

## 2. 素材生成（Higgsfield，`scripts/gen/`）

- **單句念誦**：`tts_female.sh` 和 `tts_male.sh`，模型 `seed_audio_1_5`，每次 0.08 點。
  - 提示詞：「地藏菩薩」
  - 女聲風格：「平靜溫和的女聲，柔和、清楚、虔誠地念誦佛號」
  - 男聲風格：「成熟男聲，低沉、穩重、溫和，緩慢莊嚴地念誦佛號」
- **Seed-VC 參考音色**：`ref_clip.sh`，約 10 秒的自然念誦句子。聲音 ID 見 `ref_voices.txt`。
- **頌缽**：`bowl.sh`，模型 `seed_audio`，每次 0.1 點。選用的是 `work/bowl/b1.wav`：主音約 250 Hz，乘 0.864 後變成 216 Hz，也就是 432 調音的 A。

## 3. 排旋律：psola2

```bash
.venv/bin/python scripts/psola2.py work/nat2/fem_Elena.wav work/hf/fem_Elena.wav 1.0   # 女：1.0；男：0.5（低八度）
```

- 用 TD-PSOLA，不用 WORLD，因為 WORLD 會有電子音。
- 子音 1:1 搬過去，只有母音吸收拉長的時間，避免吐氣聲。
- 輸出是 3 個循環（14.4 秒），之後混音取中間一個循環，接縫才會無縫。

## 4. 自然人聲：Seed-VC

- **安裝**：clone https://github.com/Plachtaa/seed-vc，commit 見 `patches/seed-vc.commit`，放在 `ext/seed-vc`。接著套用修改並建立環境：
  ```bash
  git -C ext/seed-vc apply ../../patches/seed-vc.patch
  uv venv --python 3.11 .venv-svc && uv pip install --python .venv-svc/bin/python -r requirements-svc.txt
  ```
- **Seed-VC 本身的修改**（`patches/seed-vc.patch`）：
  - `inference.py` 強制用 CPU，因為 Mac 的 MPS 不支援 vocoder 的 `conv_transpose1d`（輸出通道超過 65536）。
  - F0 補上 `.float()`，因為 MPS 不支援 float64。
- **matplotlib 修改**：這處改在 `.venv-svc` 的 site-packages 裡，不在 patch 檔內，要手動改。把 `font_manager.py` 中讀 `_items` 的那一行改成：
  ```python
  return [Path(entry["path"]) for entry in d.get("_items", []) if "path" in entry]
  ```
- **執行**：參數 `--f0-condition True --auto-f0-adjust False --diffusion-steps 100 --inference-cfg-rate 0.0`（S3，創作者說「明顯較乾淨」），輸出到 `work/svc/s3/`。`scripts/seedvc_batch.sh` 是舊的 40 步、cfg 0.7，只供比較（`clean_layers.sh` 用 `VC=old` 讀舊檔）。
- **選用的層**：
  - 女聲：Elena、Isla、Faye、Una（Evie 音高起伏最大，FJ-b 起不用）
  - 男聲：Nolan、Ian、Dylan（參考音色是 Leo）
  - 不用 Opal，因為偏沙、偏右。Nadine、Vera 的音高不穩，也不用。

## 5. 逐層清理

```bash
.venv/bin/python scripts/psola4ji.py work/svc/out/vc_fem_Isla_Isla_1.0_40_0.7.wav work/clean/p_fem_Isla.wav work/nat2/fem_Isla.wav
.venv/bin/python scripts/declick.py work/clean/p_fem_Isla.wav work/clean/fem_Isla.wav
.venv/bin/python scripts/layer_filters.py pre
.venv-svc/bin/python scripts/dfn.py work/clean/v_fem_Isla.wav work/dfn/fem_Isla.wav   # 可一次傳多組 in out
.venv/bin/python scripts/layer_filters.py post
```

- `layer_filters post` 的 `harmclean`（女聲諧波之間的氣音）預設關（`HARM_CUT` 0，創作者選 HA-b）：它會加深諧波縫隙，讓聲音像電磁聲；SRS 兩次之後已不需要。要開時遮罩一定要在時間上平滑（`MSMOOTH` 24），否則逐格閃動會變成吱吱喳喳的音樂性雜音。
- **post 之後**（都在 `clean_layers.sh` 裡）：
  - `srs.py`（Smule Renaissance Small，`SRSPY`、`SRS_DIR` 指向它的環境）處理 `SRS_PASSES` 次，預設 2（GY）。
    - 安裝：從 Hugging Face `smulelabs/Smule-Renaissance-Small` 下載（約 42 MB，含 `spectral_ops.py`）；torch 2.7.1，`torch.load` 加 `weights_only=True`。模型吃 48 kHz 單聲道，`srs.py` 會轉回原取樣率和長度。
  - `layer_filters lp`：SRS 會長回高頻，再低通女 6k／男 4k（`LP_FEM`、`LP_MEN`，GM-a）。
  - `layer_filters cons`：無聲格 2.5k 以上壓 `CONS_DB` 10 dB（GQ-b）。
  - `mensoft.py`：男聲全通濾波，把每個聲門脈衝抹開 `DISP_MS` 4 ms，音色、音量不變（HC-b）。
  - `pu_intro.py`：開頭層每行「菩」字範圍內 2.5k 以上壓 `PU_DB` 8 dB（HD-b）。
- 一次清理全部 8 層（循環 `w_` 和開頭 `w_i_`）：`scripts/clean_layers.sh`（`SVCPY` 指向有 DeepFilterNet 的 python）。
- `TIGHT`（`psola4ji` 的環境變數，預設 0.5，創作者選 FI-a）：把「藏菩薩」的聲調起伏收攏到原本的幾成，讓各層唱同一個音；「地」不動。
- `psola4ji` 直接調到 A=432（創作者選 FM-b）；`build_variant`、`build_intro` 不再做 asetrate＋atempo。`PRE432=0` 可回到舊做法，只供比較。
- `MEN_TIGHT`、`MEN_SMOOTH`（毫秒）：只對男聲層，收攏更多、把偏離音符的部分平滑掉（去 3～9 Hz 的抖動）；音符轉換不受影響。創作者選 FK-c：預設 0.25／150。男聲音量 `MEN_G` 0.25（原本 0.55；FK-c 0.35，HC 再小 3 dB），`build_all_variants.sh` 和 `intro_nat.py` 共用。
- `psola4ji` 在同一次處理裡做兩件事：把 Seed-VC 的音高修回原層，並改成純律。分兩次做會累積爆點。
- 量測工具：
  - `clicks.py`：計算每 10 秒的爆點數，以及 8 kHz 以上能量的比例。
  - `hz.py`：每個字的中位音高（Hz）。
  - `notes6.py`：每個字的音名。

## 6. 聲部組合：build_variant

```bash
scripts/build_all_variants.sh     # f0–f4：5 組帶唱輪替；f9：領唱 Elena 獨唱
```

`build_variant.sh` 的步驟：
1. **`mix.py`**：混音。
   - 每層照「檔案:音量:左右:lead」配置。
   - 非 lead 層的 s 氣音壓到 5%。
   - 每位歌者依距離放進同一個大殿（`depth.py`、`room.py`）：越遠直達聲越小、高頻越少（`DEPTH` 2），送進大殿的量越多（`REV_NEAR` −9、`REV_FAR` −6 dB）。大殿迴響 3 秒，脈衝在 200～4000 Hz 正規化成單位增益。
   - 5 kHz 以上降 6 dB。
2. **`sasoft.py`**：「薩」開頭 −80～+300 毫秒，3 kHz 以上壓 10 dB。
3. **調到 432**：已在 `psola4ji` 完成，這一步只剩循環接縫的 20 毫秒交叉淡化。
4. **`dyneq.py`**：動態壓 2～3.6 kHz（「地」的 i 母音）和 4.5～10 kHz（s 氣音）。
5. **`fixstereo.py`**：每 1/3 個八度平衡左右，兩側（side）2.5 kHz 以上壓 6 dB。它是循環式的（給帶唱組用）；用在渲染出來的段落或成品時要加 `PAD=1`，不然結尾會繞回開頭，多一個小喀噠聲。
6. **`deblip.py`**（最後一步，試聽檔和成品都要）：壓掉孤立的吱吱小峰，見〈待辦〉1。用 `noise.py` 報前後數字。

所有處理都是循環式的，所以可以無縫重複。`mix.py` 預設 `FULL=1`（創作者選 FP）：每層 psola2 排出的三遍（各 4.8 秒，經 Seed-VC 後唱法略有不同）全部用上，循環 14.4 秒；`FULL=0` 是舊做法，只用中間一遍，循環 4.8 秒。

## 7. 開頭慢起：build_intro_layers ＋ build_intro

```bash
SEEDVC=ext/seed-vc SVCPY=.venv-svc/bin/python scripts/build_intro_layers.sh   # 8 層，CPU 約 20 分鐘，不花點數
scripts/build_intro.sh
```

- **節奏**：前 5 聲依序 2.0、1.7、1.5、1.35、1.25 秒，第 6 聲起回到 1.2 秒。時間表寫在 `scripts/timing.py`，`psola2`、`psola4ji`、`intro_nat` 共用（`INTRO=1` 切換）。
- **做法**：慢起的節奏在 `psola2` 就排好，子音 1:1、母音吸收多出的時間（地 20%、藏 30%、菩 15%、薩 35%），再走一次 Seed-VC → psola4ji → declick → 濾波 → DeepFilterNet。Seed-VC 重新生成長母音，聲音自然，不是事後拉長。
- **混音**：`intro_nat.py` 直接用 `dfn/w_i_*`，不再拉長（`NATIVE=0` 可回到舊的事後拉長，只供比較）。每層音量對齊循環層；慢唱的 5 聲再個別對齊正常聲的音量，因為長母音能量較大。
- **音量**：混音後峰值正規化到 0.8 再交給後面的步驟（`dyneq`、`fixstereo` 存 PCM_24，超過 1 會削波）。`render.py` 會再用 RMS 對齊正常段落。
- **起唱**：一句一句加入，寫在 `intro_nat.py` 的 `ENTRY`：第 1 句 Elena 獨唱 → 第 2 句 +Isla → 第 3 句 +Evie、Faye → 第 4 句 +Una → 第 5 句 +3 位男聲。新加入的人在那一句裡由小聲漸強（創作者選 FH-b，`FADEIN=1` 是預設；`FADEIN=0` 從句首直接唱）。`ONLY` 可以只留某幾層拆開聽。
- **接回循環**：在第 6 聲用 1.2 秒交叉淡化接回循環。不需要時間校正（`render.py` 的 `INTRO_OFS` 預設 0；原本 112 個樣本是 atempo 的延遲）。

## 8. 時間軸：render

`scripts/render.py`，所有時間都已寫進程式：

| 時間 | 內容 |
|---|---|
| 1 秒 | 開頭頌缽（+1 dB） |
| 12 秒 | 引磬一聲（−14 dB），提示起唱 |
| 15 秒 | 起唱：前 5 聲慢起，第 1 聲領唱獨唱 |
| 每 20 聲起，漸疏 | 頌缽，比人聲低 4 dB，每次隨機 ±1.5 dB；`BOWL_MAX`（創作者選 FO-a：40，已是預設）讓間隔從第 100 聲起跟著漸深曲線拉長，第 800 聲到位，都落在四句一組的第一句；結尾頌缽前 20 聲不敲 |
| 每 100 聲 | 引磬一聲（−16 dB），同時換一組帶唱，2.4 秒交叉淡化 |
| 第 1～100 聲 | 人聲 −5 dB 漸入到 0 dB |
| 第 901～1000 聲 | 不淡出（FT-a），原音量唱到最後一個字，在下一聲「地」出來前收完 |
| 第 1000 聲後 | 殿堂餘響（RT 3 秒）接上，同時敲結尾頌缽和引磬；之後 30 秒安靜（最後 6 秒的安靜段再做數位淡出，聽不到） |

- **總長**：1246.8 秒，約 20 分 47 秒。
- **整體漸深**（創作者選 FN-b：`DEEP_DB` 2、`DEEP_HF` 4，已是預設）：`render.py` 的 `DEEP_DB`（整體音量，含頌缽引磬）、`DEEP_HF`（人聲 2.5 kHz 以上，線性相位分頻）。從第 100 聲開始，以餘弦曲線慢慢加深，第 800 聲到位，之後維持到結尾。設成 0 0 就是不漸深。
- **空間漸大**（創作者選 FQ-b：`SPACE` 0.22，已是預設）：`render.py` 的 `SPACE`（再送進同一個大殿的量，RT 跟 `ROOM_RT` 3 秒，只給人聲，L/R 不同種子），跟漸深同一條曲線。加了迴響會變大聲，用實測擬合的增益補回（+0.3／+0.8／+1.7 dB @ 0.12／0.22／0.35），整體音量照漸深的設定。`SPACE=0` 就是不加。
- **帶唱組音量**：`render.py` 把 5 組帶唱的 RMS 對齊到同一個值（原本差到 1.8 dB，每 100 聲換組時音量會跳）。
- **帶唱輪替**：第 1～500 聲依序用 f0→f4，第 501～1000 聲同樣順序但左右對調。
- **空間**：頌缽和引磬也送進同一個大殿（`ROOM_EV_DB` −12.6），和人聲在同一個空間。
- **補高頻**：人聲 4.5 kHz 以下 +10 dB 的空氣感（`AIR`、`AIR_HI`，GF）。混音後的子音壓制 `CONS_MIX` 預設關：會帶出電磁聲。
- **試聽**：

  ```bash
  .venv/bin/python scripts/render.py OUT.wav 起始秒 結束秒
  PAD=1 .venv/bin/python scripts/fixstereo.py OUT.wav OUTf.wav
  .venv/bin/python scripts/deblip.py OUTf.wav OUTd.wav
  .venv/bin/python scripts/noise.py OUTf.wav OUTd.wav      # 報去雜點前後、gap（電磁聲）
  .venv/bin/python scripts/finalize.py OUTd.wav OUTn.wav   # 對齊成品的 −16 LUFS 再給創作者聽
  ```
- **常用試聽段**：
  - 開頭：0～45 秒
  - 第 100 聲：124.8～148.8 秒（引磬在第 12 秒）
  - 結尾：1196.8～1246.8 秒

## 9. 影片與封面

影片（靜止圖、封面、生成片段、修片段、合成、YouTube 簡介）的流程、參數、審美和坑都在 [VIDEO.md](VIDEO.md)。


## 待辦

0. **進行中（2026-12-10 暫停）：人聲去「爛麥克風／收音機雜音」＋大殿空間**。創作者聽完第 1 版：人聲像很爛的麥克風收音、貼在耳邊；要像在大殿場域中、像自然錄音。
   - 量測：成品 4k／8k 只剩 −19／−37 dB（相對 1k；TTS 原聲 −6／−6）。高頻是一層一層被削掉的：Seed-VC、清理鏈（低通、harmclean），再加混音的 5k 以上 −6 dB。
   - 空間（試聽 GA～GF）：創作者說 GD「補高頻＋大殿」方向對，但有雜音。`render.py` 新增開關，預設全關，成品不受影響：
     - `AIR`：補高頻 dB，`AIR_HI` 是頂點頻率。GF 用 `AIR=10 AIR_HI=4500`，只補 2～4.5k。
     - `HALL`：12～90 ms 早期反射＋延後的殘響，等功率送出。GD／GF 用 0.45，`HALL_RT` 3.0。
     - `HALL_LP`：限制送進殘響的頻寬，試過沒有差別。
   - 雜音來源（逐步對照 GG）：創作者聽出從 **Seed-VC 換聲**開始。換聲把母音的「諧波刺度」（2～6k 頻段，最強幾格對中位數）從 20.3 拉到 24～26 dB，聽起來就像收音機；7k 以上的沙沙聲也多了 7 dB。
   - Seed-VC 設定（GH、GI）：創作者選 **S3**＝`--diffusion-steps 100 --inference-cfg-rate 0.0`（舊 40／0.7），清理後刺度 26.0 → 21.2。
     - 試過但沒採用：200 步（S4）和 S3 差不多，時間 2 倍；參考音先降噪（S5）刺度反而變高。
     - 檔案在 `work/svc/s3/`，16 層已完成 13 層。**還差開頭的 3 位男聲**：`i_seed_Nolan`、`i_seed_Ian`、`i_seed_Dylan`（參考音 Leo）。
   - 人聲修復模型（GJ，Isla 單人）：
     - **Smule Renaissance Small（SRS）**：唱歌用，MIT 授權，HF `smulelabs/Smule-Renaissance-Small`。刺度 18.5～18.8，比 TTS 原聲還低；放最後時 8k −10，和原聲一樣。每層只要幾秒。
     - **Resemble Enhance**：刺度 23～24，比較差；它是用說話聲訓練的。每層 65 秒。
     - 兩個模型都裝在 session 的 scratchpad，可能已被清掉，要重裝。SRS 輸出 48 kHz 單聲道，要轉回 44.1k。`torch.load` 要用 `weights_only=True`。Resemble Enhance 的模型要用 curl 下載，因為這台電腦沒有 git-lfs。
   - 合唱試聽（GK，5:00～5:30，GF 的 AIR／HALL，對照 GF）：`scripts/srs.py`（`SRS_DIR` 指向模型資料夾，用 SRS 的 python）。在 scratchpad 另開 `WORK` 只重做循環 8 層，正式 `work/` 沒動。SRS 跑 8 層約 4 分鐘（不是幾秒）。
     - 刺度：GF 24.5 → GK-a（S3）21.4 → GK-b（SRS 接換聲後）19.6 → GK-c（SRS 最後）19.3 dB。8k：−41.9／−39.6／−37.7／−33.0。去雜點後 blips 2.0～2.2／秒，clicks 0。
   - **創作者選 GK-c**（SRS 放最後）。2026-12-11 已完成：
     - 開頭 3 位男聲補完 S3 換聲，16 層到齊。
     - `clean_layers.sh` 預設讀 `svc/s3`（`VC=old` 回到舊的 40／0.7），最後一步對每個 `w_` 層跑 SRS（`SRS=0` 關掉；要設 `SRSPY`、`SRS_DIR`）。全部重做約 7.5 分鐘。
     - 重跑 `build_all_variants`、`build_intro`。舊的 clean／dfn／var 備份在 `work/bak/before-s3/`。
     - 試聽 GL（0～45 秒，`AIR=10 AIR_HI=4500 HALL=0.45`，對照第 1 版）：諧波／縫隙 27.0 → 20.3（慢起段）、25.3 → 19.1 dB；8k −36～−38 → −33；去雜點前 blips 5.4 → 4.7／秒，後 2.3／2.3，clicks 0.02 → 0。
   - 創作者聽 GL（2026-12-11）：(1) 覺得小聲；(2) 調大聲後雜點明顯；(3) 人聲要有遠近，現在每個人同一個距離。
     - 音量：GL 其實比第 1 版的試聽大 2.5 LU（−18.1 對 −20.6 LUFS），但試聽檔只用固定 −1.5 dB，比成品的 −16 LUFS 小。之後比較用的試聽一律對齊到 −16 LUFS（單一增益），和成品同音量。
     - 雜點：SRS 會把前面低通濾掉的高頻長回來。男聲 6～9k 從 −59 升到 −21 dB，9～14k 從 −98 升到 −25；女聲 9～14k 也升約 17 dB。`deblip` 只處理 9k 以下，9～12k 的雜點每秒 2.1 個沒有被處理到。新增 `layer_filters.py lp`（`LP_FEM`、`LP_MEN`），在 SRS 後重新低通。試聽 GM：a 女 6k 男 4k（9～12k 雜點 0.9／秒、全部 3.6）；b 女 8k 男 5k（1.6、4.4）；現狀 2.1、4.8。刺度 19.8／19.3／19.1，都還是低。
     - 遠近：新增 `scripts/depth.py`，`mix.py` 和 `intro_nat.py` 共用。每人一個距離（Elena 0.1、Isla 0.35、Faye 0.6、Una 0.85、Nolan 0.45、Ian 0.7、Dylan 0.95；當領唱時距離 ×0.3，站到前面）。越遠，直達聲越小、越悶，送進迴響的量不變。`DEPTH` 是強度（0 關閉＝和原本一樣；1：最遠的直達聲 −6 dB、2.5k 以上再 −6 dB；2：加倍）。試聽 GN（以 GM-b 為底）：a＝DEPTH 1、b＝DEPTH 2。
   - **創作者選 GM-a、GN-b**，已寫成預設（`clean_layers.sh` 在 SRS 後跑 `layer_filters.py lp` 6k／4k；`depth.py` 的 `DEPTH` 預設 2），`work/dfn`、`var` 已重做。
   - 創作者：迴響要跟著距離，現在各種迴響混在一起很暈，每個人的迴響都一樣大。
     - 原因：人聲疊了三種不同的迴響。合唱組內建 1.8 秒，render 的 HALL 3 秒疊在它上面，後段 SPACE 2.4 秒又疊一次。頌缽和引磬則是另一個 1.8 秒。另外迴響脈衝只做了「總能量＝1」的正規化，在人聲頻段實際放大約 +9 dB（低頻衰減慢，又只有 4.5k 以下有能量），迴響蓋過直達聲，遠近只剩音量差。
     - 新增 `scripts/room.py`，`ROOM=hall` 時全部用同一個大殿。脈衝在 200～4000 Hz 正規化成單位增益。合唱組在 `mix.py`／`intro_nat.py` 裡由每個人依距離送進大殿，送量 `REV_NEAR`→`REV_FAR` dB（相對各人原本的音量），render 的 HALL 自動關掉，SPACE 改用同一個大殿。頌缽和引磬也進同一個大殿（`ROOM_WET_EV` 0.35），整體 `ROOM_EV_DB` −12.6 dB，維持頌缽比人聲低約 5 dB（量到 −4.6，原本 −5.1）。`ROOM=old` 是舊做法，目前仍是預設。
     - 試聽 GO（開頭 0～45 秒＋13:00～13:30，都經過 `finalize.py` 到 −16 LUFS）：a＝近 −14／遠 −6 dB；b＝近 −18／遠 −2 dB。去雜點後 blips 1.7～2.2，現狀 2.4～2.5。新版比較乾，峰值較高，限制器作用 0.1～0.25 秒、最多 3.2 dB（現狀 0）。開頭 16.5 秒處 Elena 第 1 聲「藏」的起音被 `noise.py` 算成 clicks（1.5／秒）。這個起音在舊檔就有（`w_i_fem_Elena` 1.5 秒），以前被迴響蓋住，現在近處比較乾才露出來。
   - 創作者選 GO-a，但「最近的人不要太乾」。試聽 GP（以 GO-a 為底，只改 `REV_NEAR`，`REV_FAR` 維持 −6）：a＝−11、b＝−9 dB。量法：領唱 Elena（solo 組 f9）每聲換氣處比唱時低幾 dB，越小迴響越多。現狀 15.7，GO-a 25.8，GP-a 23.1，GP-b 21.5。
   - **創作者選 GP-b**，已寫成預設：`room.py` 的 `ROOM` 預設 hall，`depth.py` 的 `REV_NEAR` −9／`REV_FAR` −6。`work/var` 已重做，和試聽逐位元相同。重做前的 var 備份在 `work/bak/before-room-var/`。
   - 創作者：17 秒後有人的「菩薩」氣音太大聲。
     - 量測：`intro_nat.py` 加了 `DUMP`（把每個人混進去的直達聲存檔）。氣音來自兩位帶唱 Elena、Isla：她們最近、最乾，子音又沒有被壓（非帶唱的子音在混音時壓到 5%）。和 SRS 前比，字頭氣音大了 4～11 dB（相對各自的母音）。Elena 藏／菩／薩 −19／−48／−22 → −16／−38／−16；Isla −26／−42／−26 → −18／−30／−20。
     - 新增 `layer_filters.py cons`（`CONS_DB`，`CONS_R` 0.25 和混音壓子音用同一個判斷）：只在氣音格把 2.5k 以上壓低，母音不動（母音 3～6k 亮度 −26.0，不變）。試聽 GQ：a＝6、b＝10 dB。Isla 菩／薩 −30／−20 → −35／−23（a）、−36／−25（b）；Elena 薩 −16 → −22（a）、−25（b）。Elena 的「菩」和 Isla 的「地」沒有變。
   - **創作者選 GQ-b**，已寫進 `clean_layers.sh`（lp 之後跑 `cons`，`CONS_DB` 預設 10）。`work/dfn`、`var` 已重做，和試聽逐位元相同。
   - 試聽 GR（第 100 聲，124.8～148.8 秒，對照第 1 版同一段，都經 `finalize.py` 到 −16 LUFS）：引磬起音在 1.3k 頻帶比前一刻高 11.0 dB（第 1 版 18.4），引磬比較不突出；換組前後 6 秒音量 −18.7／−19.0（第 1 版 −17.9／−16.1，跳了 1.8 dB）。去雜點後 blips 1.9（第 1 版 2.2），clicks 0。
   - **創作者確認 GR**。`render.py` 的 `AIR` 預設 10、`AIR_HI` 4500（不帶參數跑出的結果和試聽逐位元相同）。`HALL` 在 `ROOM=hall` 時自動關掉。
   - 創作者問還有哪裡要精修，並要都修修看。用新設定量開頭、10 分、18 分、結尾：
     - **結尾太小聲**（相對結尾前人聲，第 1 版 → 新版）：頌缽 −1 → −10.5，引磬 −29 → −51，餘響 −20 → −33 dB。原因：`ROOM_EV_DB` −12.6 只用開頭的頌缽校準，引磬頻率高，在新大殿裡掉更多；結尾餘響還在用舊的另一種迴響。修法（`render.py`）：結尾頌缽和引磬用 `hall(..., keep_level=True)`，音量對齊舊版，再加 `END_EV_DB` 2、`END_MK_DB` 3；餘響改用同一個大殿（RT 3 秒），音量對齊舊版，再加 `END_TAIL_DB` 5。試聽 GS：頌缽 −1.3（第 1 版 −1.0），引磬 −31.0（−28.9），餘響 −22.6（−19.7）；每 2 秒的音量曲線幾乎相同；去雜點後 blips 1.2（1.7）。
     - **0:16.5「藏」的 clicks**：每 5.4 ms 一次，就是 Elena 唱「藏」母音的聲門脈衝（約 185 Hz），`noise.py` 的 clicks 把它誤判了，不是雜音，不用修。
     - **「菩薩」氣音**（創作者：GQ-b 改善不大）：量混音後的人聲，字頭 3～10k 峰值相對該字的母音。`cons` 只壓到薩 −4.6 dB，菩 −0.8 dB；render 的 AIR 又把所有子音拉高約 7.5 dB。新增 `render.py` 的 `CONS_MIX`（「地,藏,菩,薩」各自的 dB）：在 AIR 之後，依排好的字頭時間（−60～+150 ms）把 2.5k 以上壓低，壓多少就少多少。現狀 地／藏／菩／薩 −16.8／−13.8／−25.9／−29.9；GT-a（0,0,10,10）菩／薩 −35.9／−39.9；GT-b（0,0,16,16）−41.9／−45.9；GT-c（6,6,16,16）再加地／藏 −22.8／−19.8（第 3 項 Isla 的「地」也一起處理）。去雜點後 blips 1.8～2.7。
   - **創作者選 GT-a**（菩薩再壓 10 dB）；GT-b、GT-c「壓到像機器人」。`render.py` 的 `CONS_MIX` 預設 `0,0,10,10`（和試聽逐位元相同）。結尾的 GS 修正已是預設，等創作者確認。
   - 創作者聽結尾 GV 對照第 1 版：目前「地藏菩薩」的發音像機器人，有「電磁聲」；第 1 版沒有。
     - 逐步對照 GW（結尾 1190～1222 秒，都經 `finalize.py` 到 −16 LUFS），每一號只比上一號多改一件事：1 第 1 版 → 2 第 1 版人聲層＋新混音（大殿、遠近、補高頻）→ 3 換聲改 S3、無 SRS → 4 加 SRS（＋再低通）→ 5 加分層壓氣音 → 6 目前（再加混音後壓菩薩）。7＝目前但關掉大殿的早期反射（新增 `room.py` 的 `ROOM_ER`，預設 0.8）。
     - 數字分不出電磁聲：1～4k 峰谷差 目前 26.5／關早期反射 26.4／無 SRS 25.7／第 1 版 30.1。子音（地藏菩薩，相對母音）：第 1 版 −23／−29／−39／−39；加 SRS 後 −18／−20／−30／−33（SRS 讓地、藏的子音大了 5～9 dB）；目前 −18／−20／−40／−44。
   - 創作者：GW 1～3 有電磁聲（第 1 版就有，來自換聲），加 SRS（4）削弱了；混音後壓菩薩（6）又加強了。
     - `CONS_MIX` 預設改回 `0,0,0,0`（＝GW-5），GT-a 撤回。原因推測：GT-a 的時間窗到 +150 ms，挖掉母音開頭的高頻，底下換聲的嗡嗡聲就露出來。
     - 新增 `CONS_ALL`（1＝整個子音一起降，不只高頻）、`CONS_WIN`（字頭前／後 ms）。試聽 GX（結尾 1190～1222 秒）：a＝整體 −4 dB、40／90 ms；b＝高頻 −8 dB、30／80 ms。量到菩／薩只少 0.2～2.4 dB：短窗碰不到菩的送氣（大多在字頭 80 ms 之後，已經接進母音）。
     - GY：SRS 處理兩次（S3 → SRS → SRS → 再低通 → 分層壓氣音）。子音反而大 1.4～2.9 dB。電磁聲要聽了才知道。
   - **創作者選 GY**（SRS 處理兩次）。`clean_layers.sh` 加 `SRS_PASSES`（預設 2），16 層全部重做（約 15 分鐘）。循環層和結尾都和 GY 逐位元相同。重做前的 dfn 備份在 `work/bak/before-srs2-dfn/`。
     - 開頭試聽 GZ（0～45 秒，對照 SRS 一次）：諧波／縫隙 21.7 → 21.2；去雜點後 blips 1.8 → 1.9；clicks 1.13 → 1.47，都在 16.5～16.8 秒，間隔 6 ms，是 Elena「藏」母音的聲門脈衝（誤判，見上面）。
   - **創作者確認 GZ**（開頭 SRS 兩次可以）。創作者指出「收音機刺度」和去雜點後的雜點兩個指標不對：SRS 兩次明顯自然，數字卻沒變。`noise.py` 新增 gap（諧波縫隙深度，越深越像電磁聲），用 GW／GY 的順序驗證過，見 LESSONS〈四〉。
   - harmclean 試聽 HA（結尾 1190～1222 秒，對照 GY＝壓 20）：`layer_filters.py` 新增 `HARM_CUT`（預設 20）。只重做循環 8 層（post → SRS×2 → lp → cons），男聲不受影響（逐位元相同）。
     - 混音 gap（3～6k）：壓 20 24.8 → 壓 10 24.2 → 不壓 23.8。去雜點前 blips 5.4／5.2／4.6。
     - 乾的女聲層 gap（1～3k）：Elena 36.1／34.8／33.1，Isla 32.8／31.8／30.2，Una 37.7／36.4／34.5。
     - 當初要去的氣音、沙聲（唱母音時 4～6k，相對母音低頻，4 位女聲平均）：−26.0／−25.8／−25.2，只回來 0.2～0.8 dB。
   - **創作者選 HA-b**（harmclean 不壓）：`HARM_CUT` 預設 0，16 層全部重做。結尾和 HA-b 逐位元相同；重做前的 dfn 備份在 `work/bak/before-harm0-dfn/`。
     - 開頭試聽 HB（0～45 秒，對照 GZ）：gap 23.2 → 22.1，去雜點前 blips 5.0 → 4.2。clicks 1.47 → 2.00：16.5～16.8 秒還是聲門脈衝；多出的一個在 22.51 秒，GZ 同一處也有相同的波形，只是整體大一點，剛好跨過門檻，沒有 6k 以上的爆音，不是喀噠聲。
   - **創作者確認 HB**，另外提兩件：男聲「磁性太麻」、要小聲一點；開頭「菩」的氣音太大（後面有合音蓋住才不明顯）。
     - 男聲 HC（開頭 0～45 秒，都再降 3 dB：`MEN_G` 0.35 → 0.25，`build_all_variants.sh` 和 `intro_nat.py` 共用）：a 只降音量；b 加 `mensoft.py`（`DISP_MS=4`，全通濾波把每個聲門脈衝抹開 4 ms，音色和音量不變），男聲單層 clicks 14.8 → 0／秒；c 加 `MEN_LP=2500` 低通，1.5～4k 粗糙度反而 0.221 → 0.267。
     - 開頭「菩」HD（只動開頭慢起的 `w_i_` 層，在每行「菩」字範圍內，`scripts/pu_intro.py`）：a 只壓氣音格（`MODE=mask PU_DB=10`），氣音峰值 −24.5 → −25.4 dB，只少 0.9（送氣疊在母音上，判成有聲）；b 整字 2.5k 以上壓 8 dB（`MODE=hf PU_DB=8`），−24.5 → −31.4 dB。混音 gap 22.1 → 22.2，沒變深。
   - **創作者選 HC-b、HD-b**：`MEN_G` 預設 0.25；`clean_layers.sh` 最後加 `mensoft.py`（`DISP_MS` 4，男聲）和 `pu_intro.py`（`PU_MODE` hf、`PU_DB` 8，開頭層）。這兩步直接套到現有的人聲層（和試聽逐位元相同），沒有重跑 SRS；套之前的 dfn 備份在 `work/bak/before-men-pu-dfn/`。
     - 合起來的開頭 HE（對照 HB）：去雜點前 blips 4.2 → 4.2，gap 22.1 → 22.1；去雜點後 blips 1.8。
   - **創作者確認 HE。**
   - **第 2 版完整輸出**（2026-12-11，創作者同意）：第 1 版改名為 `work/out-v1/`，`build_full.sh` 約 7.5 分鐘。
     - 去雜點前 blips 5.3 → 後 1.8／秒，gap 22.8 dB；−16.0 LUFS、−1.6 dBTP、LRA 3.4；1246.8 秒。
     - `verify.py`：1,000 聲開頭都在（最弱 9.1 dB）；頌缽 38／38；引磬只報 6／10。逐一拆開量過，10 聲引磬都在（−47.5～−51.5 dB，隨漸深變小），另外 4 聲和頌缽同時敲，總能量被頌缽蓋過，但 1.5 kHz 以上引磬仍和頌缽相當或更大。這是檢查方法的限制，不是缺聲。
     - 上傳 GitHub Release：`v2`（成品 MP3）、`listening-trials`（所有試聽檔，ASCII 檔名，中文名放在標籤；另加第 1／2 版同段落 v1-*／v2-*）。
     - 影片計數器：`scripts/timestamps.py` → `docs/video/counter.csv`、`counter.srt`、`events.csv`。
   - **下一步**：創作者從頭聽第 2 版；之後做影片畫面。
1. **創作者試聽完整版（2026-12-10 輸出第 1 版）**：`work/out/地藏菩薩聖號1000聲.wav`（24-bit，剪輯用）和 `.mp3`（320 kbps）。創作者聽到問題時請他指出分秒，從那裡改，再用 `scripts/build_full.sh` 重出。
   - 設定（都已是預設）：開頭 FH-b 等、FN-b 漸深、FO-a 頌缽漸疏、FP 三遍輪流、FQ-b 空間漸大、FR-c 去雜點強、FT-a 結尾不淡出。
   - 第 1 版驗證（`verify.py`）：
     - 1,000 個預定開頭都有「地」的起音（升 4.9～13.5 dB，中位數 13.5；一句中間的參考值 4.6）；第 1 聲前靜音，第 1,000 聲後只剩餘響（−52 dB），沒有多出的「地」。
     - 頌缽 37 聲都在；排程外的突然起音 0。
     - 引磬 11 聲都在（單獨量 −35～−39 dB）；其中 4 聲剛好有頌缽在響（頌缽大 10～15 dB），所以起音量不出來，不是缺。
     - 總長 1246.8 秒（20 分 46.8 秒）；WAV 和 MP3 都是 −16.0 LUFS、真峰值 −1.6 dBFS、LRA 3.8。整首只用一個增益（+0.90 dB），限制器全長只作用 0.31 秒、最多 1.72 dB。
     - 吱吱聲每秒：去雜點前 5.2 → 後 1.8（每分鐘 1.7～2.7）；喀噠聲 0。最大的樣本跳動在 111.98 秒，是第 80 聲「藏」的子音，原始渲染就有。
   - 備份（確認成品後可刪）：`work/bak/` 底下各資料夾。
2. **完整輸出的做法**：`scripts/build_full.sh`（約 3 分鐘）。依序 `render.py` 全長 → `PAD=1 fixstereo.py` → `deblip.py`（強）→ `finalize.py`（整首同一個增益到 −16 LUFS，再用幾毫秒的真峰值限制器把少數尖峰壓到 −1.5 dBTP 以下）→ WAV（24-bit）／MP3（320 kbps）→ `verify.py`。同樣的設定重跑，輸出逐位元相同。
   - 不用 ffmpeg loudnorm：一個增益同時達不到 −16 LUFS 和 TP −1.5 時，它會自動改成動態模式，把第 1～2 分鐘拉高 2.5 dB、其他地方只拉 0.4～1.0 dB，抹平前 100 聲的漸入和整體漸深。
   - 驗證法的坑：自由偵測起音不可靠（頌缽拍頻、同一句裡其他字的起音都會被當成開頭），所以改在每個預定時間點量起音。
3. **結尾的參數（FT-a）**：`render.py` 的 `END100_DB` 0（舊 −5）、`END_LINES`／`END_DB` 0 dB（舊 4 聲 −12 dB）、`END_AT` 0.02／`END_REL` 0.3（舊 0.6／0.9）、`TAIL_RT` 3.0／`TAIL_G` 0.5。下一聲的「地」在第 1,000 聲結束後 0.04 秒就開始，`END_AT` 要小於 0.04 才不會漏。
4. **去雜點的參數（FR-c）**：`deblip.py IN OUT [T]`，T 預設 6。找 1.2～9 kHz 裡時間、頻率兩邊都比鄰居高 T dB 的孤立小峰，壓到鄰居的高度。量測和去除用的是同一種偵測，數字會偏好看，以創作者試聽為準。雜點主要來自女聲（每層 7～10 個／秒，男聲 1.5～2）。
5. **YouTube 影片**：2026-12-14 已發布第 5 版（https://youtu.be/bURSrEwf25M，公開）。第 1～4 版（-NcyLIXVIXI、PWpErQEU0A4、7wQwbNA7Tf4、fv1zH3RHNPQ）發布後才發現問題，YouTube 不能換檔，都重傳成新影片、舊的改私人。第 4 版修了第 3 版畫面 4 門外雲霧每秒頓一下（貼左臉頰時圖片以 25 fps 進濾鏡、每秒多一格），雲霧再修一次。完整影片流程見 [VIDEO.md](VIDEO.md)〈四〉1～12；repo About 網站欄也設成這個網址。
   - 第 5 版（2026-12-14 發布，v4 改私人）：創作者看到畫面 4 錫杖有斷痕、背影的頭後光環下半圈被肩膀擋住。這時本機 `work/` 已被刪，改成直接修 v4 成品：Nano Banana 重畫錫杖和光環（ZB），用 `video_paste_fix.py` 只重做 729.17～979.17 秒那一截，其他部分從 v4 原樣複製 。做法見 VIDEO.md〈四〉8。發布後創作者確認是最終版，`work/` 等不在 git 的檔案都刪除；成品只留在創作者自己的備份。
