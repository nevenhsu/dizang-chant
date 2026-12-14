# 念仏・称名の共修音源づくり（dizang-chant）

![地蔵菩薩：夜明けの本堂、地蔵菩薩像と鈴](docs/img/cover.jpg)

[中文](README.md) ｜ [English](README.en.md) ｜ **日本語**

AI で、長く聴いても疲れない、質の高い称名の共修音源を作るプロジェクトです。AI の声を、本堂でみんなが斉唱しているように聴かせます。聴く人は一緒に唱えながら、少しずつ心が静まっていきます。

このリポジトリでは **「地藏菩薩」（地蔵菩薩）の御名 1,000 回** で、方法全体を実演しています。コード、美意識の原則、測定方法、つまずいた点をすべて収めているので、ほかの称名（阿弥陀仏「阿彌陀佛」、観世音菩薩「觀世音菩薩」など）にも使えます。

> `docs/` 以下の詳しい文書は繁体字中国語です。AI アシスタントはそのまま読めます。

## 試聴

- **YouTube 動画**：[地蔵菩薩 1,000 回](https://youtu.be/fv1zH3RHNPQ)（20 分 47 秒、左下に回数を表示）
- **完成音源（第 2 版）**：[地蔵菩薩 1,000 回（MP3、20 分 47 秒、約 50 MB）](https://github.com/nevenhsu/dizang-chant/releases/download/v2/dizang-chant-1000-v2.mp3)
- **調整の前後の比較**（同じ箇所）：

  | 箇所 | 初版 | 調整後 |
  |---|---|---|
  | 冒頭 0〜45 秒 | [v1-open](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-open.mp3) | [v2-open](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-open.mp3) |
  | 100 回目（引磬、組の交代） | [v1-line100](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-line100.mp3) | [v2-line100](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-line100.mp3) |
  | 結び 50 秒 | [v1-end](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-end.mp3) | [v2-end](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-end.mp3) |

- **調整の各段階の試聴ファイル**：[listening-trials](https://github.com/nevenhsu/dizang-chant/releases/tag/listening-trials)（205 本、各 30〜50 秒）。記号は [docs/LESSONS.md](docs/LESSONS.md) の選択に対応し、`-ref` はその回の比較用です。

## この実演の内容

- **声**：「地藏菩薩」を 1,000 回唱えます。女性 4 人が先唱し、男性 3 人が 1 オクターブ下で唱和します（和音ではなく斉唱）。
- **空間**：すべての声が同じ本堂の中にあり、唱える人ごとに遠近があります。
- **法具**：432 Hz に合わせた鈴（シンギングボウル）が下で響き、後半ほど間隔が空きます。100 回ごとに引磬（いんきん）を一打します。
- **構成**：
  1. ゆっくり唱え始め、一人ずつ加わる。
  2. 100 回ごとに先唱の組が交代する。
  3. 全体が少しずつ深まる。
  4. 最後の一字まで同じ音量で唱え、本堂の余韻、鈴、引磬を経て静寂へ。

声は AI で作っています：
1. 一句の読誦を生成する。
2. プログラムで旋律とリズムを付ける。
3. 自然な歌声に変換する。
4. 声を一人分ずつ整える。
5. 一つの本堂にまとめる。

旋律は法鼓山（台湾）の[「阿彌陀佛四字佛號」](https://youtu.be/lbHBOmmYDmY)の、四句一組の斉唱を参考にしています。

> 音声は称名のみで、ほかの言葉は入っていません。音源は AI 生成（Higgsfield Seed Audio とオープンソースのモデル）です。公開する際は AI 生成であることを明記してください。

## ほかの称名を作るには

- **AI アシスタント向けの手引き**：[docs/NEW_CHANT.md](docs/NEW_CHANT.md)。制作者に何を確認し、どのファイルをどの順で変えるかをまとめています。
- **美意識と音の調整の考え方**：[docs/CRAFT.md](docs/CRAFT.md)。「雑音」「ロボットっぽい」「しびれる」といった言葉を、測って直せるものに置き換える方法です。
- **つまずいた点**：[docs/LESSONS.md](docs/LESSONS.md)。試して捨てた方向、選んだ方向を、すべて数字付きで記録しています。

## 動画のカウンター

動画で「何回目」を表示するときは、[docs/video/](docs/video/) の時刻を使います。

| ファイル | 内容 |
|---|---|
| `counter.csv` | 各回の開始時刻（秒とタイムコード）。1 回目は 15.000 秒、1,000 回目は 1215.600 秒に始まります。その回の開始から次の回の開始まで、同じ数字を表示します。 |
| `counter.srt` | 同じ内容の字幕（「n / 1000」）。たいていの編集ソフトに読み込めます。 |
| `events.csv` | 鈴と引磬を打つ時刻。 |

これらは `scripts/timestamps.py` がミックスのタイムラインから計算します。`verify.py` が音声に照らして確認しているのと同じ時刻です。

## 動画

音声を YouTube 動画にします。同じ本堂の 5 つの場面を使い、それぞれ小さな動き（香の煙、ろうそくの炎、光の中の塵、窓の外の葉）だけの静かなシームレスループにしています。場面は引磬のところで切り替わり、左下に何回目かを表示し、最初のフレームはサムネイルです。

```
AI 静止画（同じ本堂。前の画像を参照して一枚ずつ）
  → 指、煙、光線を確認し、誤りは部分再生成で直す
  → サムネイル：静止画＋魏碑体の題字。動画の最初のフレームにも使う
  → 15 秒のクリップを生成（最初と最後は同じ画像）→ カメラの隠れたズームを測り、あれば再生成
  → 1080p に拡大 → 仏像を固定、光背を戻す → ごく淡い空気感、流れる霧、塵を重ねる
  → 合成：冒頭はゆっくり明るく → 5 場面 → 終わりは暗く（仏像は明るめのまま）＋カウンター＋音声
```

工程、美意識、ルール、つまずいた点、YouTube 概要欄のひな形は [docs/VIDEO.md](docs/VIDEO.md)（繁体字中国語）にあります。

## 直した問題

第 1 版の後、制作者がヘッドホンで区間ごとに聴き、次の問題を挙げました。どれも、まず原因を測り、2〜3 案を作って制作者に選んでもらいました。

| 聴こえた問題 | 原因 | 対処 |
|---|---|---|
| 電話・ラジオ・安いマイクのような声 | AI 声質変換（Seed-VC）由来の 2〜6 kHz の刺さり | Seed-VC を 100 ステップ・cfg 0 に変更し、最後に SRS で声を修復 |
| 「電磁音」、ロボットっぽい | 倍音の間の谷が深く、きれいすぎてシンセのよう | SRS を 2 回かける。倍音間の掃除をやめる。ミックス後に子音を削らない |
| プチプチ、チリチリ | 処理で残る孤立した小さな突起。SRS が高域を戻す | SRS の後にもう一度ローパス。毎回ノイズ除去し、前後の数字を出す |
| 「菩薩」の息の音 | 子音の気息の高域が、後段の高域補正で強まる | 各層の無声部分を −10 dB。冒頭のゆっくりした「菩」は高域をさらに −8 dB |
| 男声が「しびれる」 | 声門パルスが鋭すぎる | オールパスフィルターでパルスを 4 ms 広げ、男声を 3 dB 下げる |
| 斉唱がざらつく | 各層の音高の揺れが違い、うなりが出る | 各層を音符の方へ半分寄せる。揺れの最も大きい一人を外す |
| 耳元すぎる、こもる | 声が乾きすぎ、高域が足りない | 空気感を足し、本堂に置く |
| 響きが混ざってくらくらする | 種類の違うリバーブを重ねていた | 声、鈴、引磬をすべて同じ本堂に入れる |
| 全員が同じ距離にいる | 層ごとの音量・音色・響きが同じ | 距離に応じて直接音の大きさと高域、本堂へ送る量を変える |
| 冒頭が唐突 | テンポが速い（音量ではない） | 最初の 5 回をゆっくり唱え、一句ごとに一、二人ずつ加わる |
| 長く聴くと繰り返しに聞こえる | 同じ区間のループ | 先唱 5 組を 100 回ごとに交代、3 通りの唱え方を交互に、鈴の強さをランダムに |
| 結びが小さい | 本堂の変更で法具と余韻の音量がずれた | 全体を通して結びの鈴・引磬・余韻を合わせ直す |

失敗した方向も同じくらい大切です：
- **ミックス済みの冒頭をそのまま遅くする** → 子音も響きも伸びて、後から遅くしたのが分かる。
- **声質変換の後で母音を伸ばす** → 機械的なうなり。変換の前にゆっくりしたリズムを組み、モデルに長い母音を歌わせる。
- **ミックス後に「菩薩」の高域を削る** → 電磁音が露わになる。
- **倍音の間を掃除する** → よりシンセっぽくなる。
- **男声にローパスをかける** → かえって粗くなる。
- **パートごとに別のリバーブを重ねる** → くらくらする。
- **ノイズ除去後の数字で比べる** → 違う版を選んでしまう。

## 処理の流れ

```
一句の読誦（AI 生成）
  → 旋律とリズム（母音だけ伸ばし、子音はそのまま）
  → Seed-VC で自然な歌声に
  → 旋律に戻し、純正律、A=432
  → ノイズ除去 → SRS で声を修復 ×2 → その副作用の後始末（高域、子音、男声のパルス）
  → 一人ずつ距離に応じて同じ本堂へ。先唱 5 組
  → タイムライン：ゆっくりした冒頭、鈴、引磬、深まり、結び
  → ノイズ除去、ラウドネス −16 LUFS → 完成
```

## 再構築

```bash
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
brew install ffmpeg
```

`work/` にはすべての音素材と中間ファイルがあり、git には入れていません。`work/` があれば、ミックスの段階から始められます：

```bash
scripts/build_all_variants.sh          # 先唱 5 組 + 独唱 → work/var/f*.wav
scripts/build_intro.sh                 # ゆっくりした冒頭 → work/var/intro_f.wav
.venv/bin/python scripts/render.py OUT.wav 0 45      # 区間を書き出す（秒）。その後のノイズ除去と音量合わせは WORKFLOW §8
scripts/build_full.sh                  # 全編 + 検証 → work/out/
```

声を作り直す（`scripts/clean_layers.sh`）には Seed-VC、DeepFilterNet、SRS の環境が必要です。[docs/WORKFLOW.md](docs/WORKFLOW.md) を参照してください。

## 文書

- [AGENTS.md](AGENTS.md)：AI アシスタントの作業ルール（最初に読む）
- [docs/NEW_CHANT.md](docs/NEW_CHANT.md)：このプロジェクトでほかの称名を作る（AI アシスタント向け）
- [docs/CRAFT.md](docs/CRAFT.md)：美意識、音の調整の考え方、聴こえた問題を数字にする方法
- [docs/WORKFLOW.md](docs/WORKFLOW.md)：全工程、コマンドとパラメーター、ToDo
- [docs/VIDEO.md](docs/VIDEO.md)：動画（静止画、サムネイル、クリップの生成と修正、合成、YouTube 概要欄）の工程・美意識・つまずいた点
- [docs/LESSONS.md](docs/LESSONS.md)：つまずいた点と、制作者の選択すべて（数字付き）

## サードパーティーのツール

サードパーティーのコードは同梱していません。各ツールはそれぞれのライセンスに従って使っています：

- [Seed-VC](https://github.com/Plachtaa/seed-vc)：歌声変換。このプロジェクトでの変更は `patches/` にあります。
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet)：ノイズ除去
- [Smule Renaissance Small](https://huggingface.co/smulelabs/Smule-Renaissance-Small)：声の修復
- [pyworld](https://github.com/JeremyCCHsu/Python-Wrapper-for-World-Vocoder)：音高分析
- ffmpeg
