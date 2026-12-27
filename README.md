# Short Drama Studio ｜ Codex と Dreamina で初めてのショートドラマ

**ChatGPT の有料プランを契約したばかりで、PC には何も入っていない人向けの手順です。** 例として、パン屋を舞台にした前半・後半各15秒の縦型ドラマを作ります。題材は自由に変更できます。

- **まず動作確認**　[手順1〜3](#start) で、アカウント連携なし・追加料金なしで4秒の字幕テストを作れます。
- **本番**　[手順4〜9](#production) で、台本、人物画像、演技と会話、字幕、MP4まで進めます。先に **前半だけ** 生成し、その最後の画と声を後半に渡すのがポイントです。
- **ゴール**　`work/final.mp4`。縦1080×1920、24fps、H.264＋AAC。素材が15秒ずつなら本編30秒。既存の3秒告知を足す場合は33秒です。

> **ChatGPT のプランだけで全工程が無料になるわけではありません。** Codex は ChatGPT アカウントで使います。動画生成は Dreamina の別アカウントと利用権・クレジットが必要です。Codex 経由で操作しても、Dreamina の料金は Dreamina 側で決まります。最初に追加契約する必要はありません。自分のアカウントで利用可否と見積もりを確認してから決めます。

## 必要なもの

| 用意するもの | 用途・費用の考え方 |
|---|---|
| ネット接続のあるPC、ブラウザ、作業用フォルダ | Windows 11を中心に説明。macOSとUbuntuのコマンドも掲載。動画と中間ファイルの空き容量を確保 |
| [ChatGPT / Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) | 台本・プロンプト作成とPC上の作業。プランの利用上限、組織の設定に従う |
| このリポジトリの [制作スキル](.agents/skills/short-drama-studio/SKILL.md) | 制作手順と編集ツール。プロジェクト内に配置済み |
| [Python](https://www.python.org/downloads/) 3.10以上、[FFmpeg・ffprobe](https://ffmpeg.org/download.html)、日本語フォント | ローカル編集。FFmpegはassフィルター、libx264、AACを含むビルドを使用 |
| [Dreamina](https://dreamina.capcut.com/) | 映像と台詞の生成。地域・契約・モデル・混雑等で利用条件が変わる |
| [Dreamina公式CLIと公式スキル](https://dreamina.capcut.com/resource/how-to-use-dreamina-cli) | Codexから生成する場合に追加。ブラウザで生成してMP4を保存する場合は省略可 |
| 人物画像2枚 | 作り方は手順5。声は前半の生成結果から抽出可能。告知動画、BGMは任意 |

この手順では、OpenAI APIキー、Pythonの追加パッケージ、Node.js、有料編集ソフト、専用GPU、GitHubアカウントは不要です。動画モデルはクラウドで動きます。制作スキル単体には動画生成モデルや自動文字起こし機能は含まれません。

<a id="start"></a>
## 1. このキットを開く

1. [main のZIPをダウンロード](https://github.com/DYamada1k/short-drama-studio/archive/refs/heads/main.zip)し、**すべて展開**します。Windowsでは例として `C:\Users\自分のユーザー名\Documents\short-drama-studio-main` に置きます。ZIPの中で直接作業しません。
2. README.md と tools が並ぶフォルダが作業の起点です。隠しフォルダ `.agents` も必要です。中身を一部だけコピーしないでください。Git を使える場合は `git clone https://github.com/DYamada1k/short-drama-studio.git` でも取得できます。
3. [公式のデスクトップアプリ](https://developers.openai.com/codex/app/)をインストールし、契約中のChatGPTアカウントでログイン。Codexを選び、上のフォルダをローカルで開きます。ファイルとコマンドを使えるモードを選んでください。管理されたPCでは組織の制限があります。
4. 新規チャットで次を送ります。スキルが見つからないときは、開いた階層を確認し、アプリを再起動します。[公式のスキル配置先](https://learn.chatgpt.com/docs/build-skills)

~~~
$short-drama-studio を使います。このフォルダの SKILL.md と references/plan.md を読み、
台本作成、素材の切り出し、字幕編集のどこまで使えるか確認してください。
まだソフトの導入、素材の送信、動画生成はしないでください。
~~~

**どこに何を入力する？** 「Codexへ」はチャット欄に、「コマンド」はPCのターミナルに入力します。WindowsはエクスプローラーでREADMEのあるフォルダを開き、アドレス欄に `powershell` と入力してEnter。macOSはターミナルで `cd ` の後に展開したフォルダをドラッグしてEnter。以下の全コマンドはこの階層から実行します。

## 2. 編集に必要なものを入れる

既に入っていれば手順3へ進み、不足したものだけ追加します。インストール後はターミナルとCodexを開き直してください。

### Windows 11 / PowerShell

1. [Python公式Windows版](https://www.python.org/downloads/windows/)から Python install manager を入れます。新しいPowerShellで以下を実行します。既存の `python --version` が3.10以上ならPythonの追加は不要です。
2. FFmpegは [Gyan のビルド](https://www.gyan.dev/ffmpeg/builds/) を使います。winget が見つからない場合は Microsoft Store の「アプリ インストーラー」を更新するか、配布元から古くない release essentials ZIP を展開し、ffmpeg.exe と ffprobe.exe がある bin をユーザー環境変数 Path に追加します。

~~~powershell
py install 3.12
winget install --id Gyan.FFmpeg -e
~~~

日本語フォントはメイリオを想定しています。入っていない場合は [Noto Sans JP](https://fonts.google.com/noto/specimen/Noto+Sans+JP) をダウンロードして展開、フォントファイルを開いてインストールし、以降の `--font` に `"Noto Sans JP"` を指定します。

### macOS / ターミナル

[Homebrew公式](https://brew.sh/ja/)の手順で導入し、表示される Next steps の設定まで済ませます。[ffmpeg-full](https://formulae.brew.sh/formula/ffmpeg-full) のbinにPATHを通します。以下のexportは現在のターミナル用です。再起動した場合は再実行してください。

~~~bash
brew install python ffmpeg-full
export PATH="$(brew --prefix ffmpeg-full)/bin:$PATH"
~~~

この後の `python` は `python3`、フォントは `"Hiragino Sans"` に読み替えます。Codex側で見つからない場合はこのターミナルで編集コマンドを実行できます。

### Ubuntu 22.04以降

~~~bash
sudo apt update
sudo apt install python3 ffmpeg fonts-noto-cjk
~~~

この後の `python` は `python3`、フォントは `"Noto Sans CJK JP"` に読み替えます。

## 3. 生成費を使う前に4秒の動画で確認する

~~~bash
python --version
ffmpeg -version
ffprobe -version
python tools/check.py --demo
~~~

Windowsで `python` が使えなければ `py -3.12` を使います。`pip install` は不要です。テストはネットワークもDreaminaも使いません。日本語フォント指定例は `python tools/check.py --demo --font "Noto Sans JP"` です。

**成功の目印**　最後に表示された `work/test-…/demo.mp4` を再生します。無音で、青緑から茶色に切り替わり、2秒付近に日本語字幕が二段で読めれば成功です。`refs/last.png` と無音の `refs/voice1.wav` も作られます。これは編集環境のテストです。本物の人物や台詞は次の工程で作ります。

<a id="production"></a>
## 4. Dreaminaにログインする

[Dreamina](https://dreamina.capcut.com/)を開いてアカウントを作成またはログインします。利用するアカウント、個人・チームの区別、残高、使えるモデルを確認してください。**次の二通りから一つ**を選びます。

### A. Codexから操作する

[Dreaminaの公式インストールガイド](https://dreamina.capcut.com/resource/how-to-use-dreamina-cli)を開き、配布元とコマンドを確認します。下の例はネット上の公式スクリプトを実行します。内容を確認して、自分のOSの行だけ使います。組織で実行が禁止されている場合はBに進みます。

Windows PowerShell

~~~powershell
irm https://dreamina.capcut.com/canvas-cli/install.ps1 | iex
~~~

macOS / Linux

~~~bash
curl -fsSL https://dreamina.capcut.com/canvas-cli/install.sh | bash
~~~

ターミナルとCodexを開き直し、`dreamina-canvas version` が動くことを確認します。次を **Codexへ** 送ります。

~~~
Dreaminaの公式CLIと公式スキルが使えるか確認し、未認証なら auth login を開始してください。
ブラウザで私がログインして許可する間、auth wait で完了を待ってください。
認証後は auth account で利用先・クレジット残高と、使える動画モデルを確認してください。
トークンや認証コードは表示せず、生成は行わないでください。
~~~

公式の認証画面でアカウントと権限を確認し、自分で許可します。パスワードや認証情報をチャットに貼る必要はありません。`dreamina-canvas auth status` でも確認できます。制作スキルが脚本と編集を担当し、公式CLIがDreaminaとの通信を担当します。

### B. ブラウザで生成する

公式CLIを使わず、手順6と7の入力文をDreaminaの動画生成画面に貼ります。素材を参照欄に登録し、設定後の消費表示を確認してから生成します。採用した動画をPCに保存すれば、共通の手順8に進めます。ブラウザとCLIの特典や料金が同じとは限りません。

## 5. ゼロから台本と人物を用意する

以下を **Codexへ**。題材は、誰が何を誤解して、最後にどう見え方が変わるかで差し替えられます。

~~~
$short-drama-studio で、閉店間際のパン屋の姉弟を描く30秒の縦型ドラマを作ります。
最後のパンを売ろうとした弟を姉が止める。実は母の誕生日用。
弟もそれを知っていて、最後に赤いリボンを出す。温かい驚きで終えたいです。
姉は画面左で白シャツと紺エプロン。弟は画面右でベージュのシャツ。二人とも成人です。
縦9:16、前半Aと後半Bは各15秒。日本語の会話、音楽・生成字幕なし。告知はなし。
カット・時間／柱・ト書き／台詞・音／演技の間・編集の四列で台本を作り、
work 内に台本.md、A.txt、B案.txt、素材一覧.mdを保存してください。
各入力文の時刻は0から。Aの最後に紙袋を開いて止め、Bでパンを入れます。
まず台本と入力文だけ。素材の外部送信・生成・課金はしないでください。
~~~

**人物画像を持っていないとき**　ChatGPTの画像作成が使える場合は次の2件を別々に送ります。各画像をダウンロードして `work` に保存します。例はPNG。JPEG等なら実際の拡張子を使い、Codexにファイル名を伝えます。手持ちの許諾済み画像でも構いません。

~~~
架空の成人女性、30歳のパン屋の姉。黒髪を低い位置で結び、白いシャツと紺のエプロン。
自然光、無地の背景、実写風、一人だけの胸上写真。顔全体と服が分かる。無表情、文字なし。
~~~

~~~
架空の成人男性、25歳のパン屋の弟。短い黒髪、ベージュのシャツ。
自然光、無地の背景、実写風、一人だけの胸上写真。顔全体と服が分かる。無表情、文字なし。
~~~

姉を `work/sister.png`、弟を `work/brother.png` にします。二人の見分けがつくか、顔や服が隠れていないかを確認。生成・外部送信・公開に必要な許可を得た素材だけを使います。台詞を声に出して読み、長ければ先に削ります。今回の例では前半の動画と一緒に声を作るため、事前収録や音声合成ソフトは不要です。

## 6. 前半だけ作る

**CLIの場合はCodexへ**。送信してよい素材と、まだ許可していない処理を分けて指定します。

~~~
Dreaminaの個人スペースに、この作品用の新規キャンバスを用意してください。
work/sister.png を画像1、work/brother.png を画像2としてこのキャンバスに送信し、
work/A.txt の人物参照と実際に結び付けてください。
Seedance 2.5 Draft、480p、縦9:16、15秒、複数参照、音声あり、出力1本を希望します。
使えない設定があれば変更する前に教えてください。
前半の下書きを保存し、node quote で消費上限と参照の順番を確認して止めてください。
~~~

**ブラウザの場合**　動画生成で同じ設定を選び、A.txtを貼り、参照画像を選びます。`@Image 1` などの文字を書いただけでは素材が紐付かない場合があります。人物と登録順を確認します。

<details>
<summary>前半の入力例をそのまま試す</summary>

~~~
縦9:16、15秒。夕方のパン屋。木のカウンター、丸パン一つ、左から暖かい光。
画像1の姉は左、画像2の弟は右。成人の姉弟。実写風、日本語。
0〜4秒　パンを取ろうとする弟に、姉「これ、売っちゃだめ」。袋の音が止まる。
4〜9秒　弟「最後の一個だよ？」姉「うん。だから」。姉はパンから目を離さない。
9〜15秒　弟「また自分で食べんの？」。姉は黙って茶色い紙袋を開く。
最後は袋が左、トレーのパンは中央。会話と環境音のみ。字幕、文字、音楽なし。
~~~
</details>

**見積もりを見てから**、実行する場合だけ、以下の数字を自分で決めて送ります。ブラウザでは自分で生成ボタンを押します。

~~~
前半Aだけ、最大○○クレジットで1本だけ生成してください。
完了を確認して work/A.mp4 に保存してください。再生成と後半はまだです。
~~~

保存したAを再生して声・顔・台詞・手元を確認。声が混ざる部分、崩れた手、途中で切れた言葉を記録します。タイムアウト時は同じ受付番号で結果を確認し、重複生成を避けます。

## 7. 前半の実物を使って後半を作る

前半の最後で姉が既にパンを袋に入れていたら、後半は袋の口を折るところから。最初の台本と映像が違うときは実物を優先します。

**Codexへ**

~~~
$short-drama-studio で work/A.mp4 の最後の画と、姉と弟が一人ずつ話す区間を確認してください。
bridge で work/refs に最終画像と姉・弟の順に声を切り出してください。
音を確認できない場合は時刻を推測せず、私に開始・終了秒を聞いてください。
B案.txt を実際の手・紙袋・パンの位置に合わせて work/B.txt に直してください。
ここまで手元で作業し、生成はまだしないでください。
~~~

手動の場合は次のコマンドを使います。**時刻は仮の例**で、`--voice 開始秒 終了秒` を実際の単独発話に変更します。出力先の refs は未作成の状態にします。

~~~bash
python .agents/skills/short-drama-studio/scripts/studio.py bridge work/A.mp4 work/refs --voice 0.5 2.6 --voice 4.2 6.35
~~~

| 後半の参照 | 登録するファイル | 引き継ぐもの |
|---|---|---|
| 画像1・2 | sister.png、brother.png | 二人の顔・服 |
| 画像3 | work/refs/last.png | 前半最後の構図・手・光 |
| 音声1・2 | work/refs/voice1.wav、voice2.wav | 声質。元の台詞は繰り返さない |

実際に各WAVを聴きます。声が使えなければ `--voice` を省き画像だけ切り出し、入力文から音声の指示も外します。参照要件はモデルごとに確認してください。声が完全に一致する保証はありません。

<details>
<summary>後半の入力例（前半の実物に合わせて修正）</summary>

~~~
縦9:16、15秒、日本語。画像3の直後から。画像1は左の姉、画像2は右の弟。
音声1は姉、音声2は弟の声質だけに使う。夕方のパン屋。光は左から。
0〜6秒　姉がパンを袋に入れながら「今日、母さんの誕生日でしょ」。一拍。
6〜11秒　弟「知ってる。はい」。赤いリボンをポケットから出す。姉が目を丸くする。
11〜15秒　姉「なんだ、覚えてたんだ」。二人が笑う。最後の1秒は紙の音だけ。
字幕、文字、音楽、指定以外の台詞は入れない。
~~~
</details>

前半と同じキャンバスに上表の参照を登録し、B.txt で後半を見積もります。CLIの場合は次の2行を**別々に**送ります。2行目は金額を確認後、○○を置き換えます。

~~~
後半B用に、画像1・2は姉・弟の元画像、画像3は work/refs/last.png、音声1・2は work/refs/voice1.wav と voice2.wav の順で同じキャンバスに登録してください。work/B.txt で前半と同じ設定の下書きを保存。参照順と見積もりを提示して停止してください。
~~~

~~~
後半Bだけ最大○○クレジットで1本生成し、完了後に work/B.mp4 に保存してください。追加生成はしません。
~~~

## 8. 台詞を確認し、字幕付きMP4にする

**Codexへ**

~~~
$short-drama-studio で work/A.mp4、work/B.mp4 をこの順に聴き、
実際の会話を本編の通算秒で work/lines.csv にしてください。
聞き取れない区間は時刻を知らせ、確認できるまで仮字幕を確定しないでください。
字幕は発話後1秒まで、重なりは二段。告知なし。日本語フォントを確認し、
finish で work/final.mp4 を作って、映像と音声の総尺、つなぎ、発音、字幕を点検してください。
外部への送信や再生成は行わないでください。
~~~

**自分で実行する場合**　メモ帳などで `work/lines.csv` をUTF-8で保存します。拡張子が .csv.txt にならないよう注意します。下は仮の時刻です。Aの実尺が14.8秒でBの最初の声が1.2秒からなら、後半の開始は16.0秒です。終了秒には余韻を足しません。

~~~csv
start,end,text
0.5,2.6,これ、売っちゃだめ
4.2,6.35,最後の一個だよ？
7.2,8.6,うん。だから
9.6,11.9,また自分で食べんの？
16.0,19.0,今日、母さんの誕生日でしょ
21.4,23.0,知ってる。はい
26.1,28.4,なんだ、覚えてたんだ
~~~

1行16文字以内。半角カンマを含む文は二重引用符で囲みます。台詞が長ければ意味の切れ目で時刻も分けます。AとBの両方に映像と音声トラックが必要です。

~~~bash
python .agents/skills/short-drama-studio/scripts/studio.py finish work/A.mp4 work/B.mp4 --csv work/lines.csv --font "Meiryo" --out work/final.mp4
~~~

3秒の告知を足す場合は、音声トラック付きの動画を `work/end.mp4` として用意し、上のコマンドの末尾に `--end work/end.mp4` を追加します。既にfinal.mp4がある場合は `--out work/final-ad.mp4` に変えます。字幕は本編で終了します。

## 9. 完成を確認する

~~~bash
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact work/final.mp4
~~~

- [ ] H.264の映像とAACの音声があり、最初から最後までスマホでも再生できる。
- [ ] 前半と後半のつなぎで、声、服、左右、持ち物、台詞が自然につながる。
- [ ] 固有名詞の読みを確認した。字幕が先に結末を明かさず、顔や投稿画面のボタンを隠さない。
- [ ] 実際の素材尺の合計になっている。告知の二重挿入、音割れ、不要な文字がない。
- [ ] 公開前に画像・声・音源の使用条件、必要な表記、投稿先のAI表示ルールを確認した。

編集ツールは**入力素材の長さをつなぎます**。12秒＋15秒なら約27秒で、自動的に30秒へ引き伸ばしません。音量差、誤読、不要音の修正は個別の作業です。480p素材を1080pで書き出しても、元の細部は480p相当です。

## 予算と再現性

ある制作例ではSeedance 2.5 Draftの前半12秒に204、後半15秒に255、合計459クレジットを使用しました。同じ単価なら15秒×2本で510ですが、固定料金ではありません。画像・撮り直し・本生成は別に見積もります。[Draftの仕組み](https://dreamina.capcut.com/ai-video/seedance-2-5-standard-flash-draft)を確認し、採用した動画は手元にも保存してください。CLIのサンプル保存期間は最大7日間で、期限後はそのサンプルから本生成できません。

同じ入力でも映像は変化します。採用した台本、入力文、素材順、実尺、モデル、費用、修正箇所を work 内に保存します。work はGitの追跡対象外です。認証情報や一時的なダウンロードURLは共有しないでください。

## つまずいたら

| 症状 | 対処 |
|---|---|
| スキルを選べない | READMEと同じ階層の `.agents/skills/short-drama-studio/SKILL.md` が存在するか確認。展開先の親フォルダを開いていないか確認 |
| コマンドが見つからない | インストール後にターミナルとCodexを再起動。Windowsは `Get-Command python,ffmpeg,ffprobe`、Macは `which python3 ffmpeg ffprobe` で確認 |
| assがない／文字が□になる | libass対応版へ変更。日本語フォントを入れ、手順3で `--font` を指定 |
| Dreaminaにログインできない | アカウントと地域を確認。CLIが利用不可なら手順4のB。サービス自体が利用できない場合、手元素材での編集は可能 |
| 動画生成が遅い | キャンバスのタスク履歴と受付番号を確認。処理中に同じ依頼を再送しない |
| refsや出力が既にある | `refs2` や `final-v2.mp4` など新しい名前を指定。元素材は残す |
| Check cue / Three caption lines | CSVの開始・終了、16文字上限、3段重複を確認。必要なら `--hold 0.5` で余韻を短縮 |
| 入力動画に音声がない | まず元の書き出し設定を確認。無音でよいクリップには無音の音声トラックを加えてから結合 |

## 同梱ファイルと検証範囲

- [制作スキル](.agents/skills/short-drama-studio/SKILL.md) ／ [台本の設計シート](.agents/skills/short-drama-studio/references/plan.md)
- [環境チェック](tools/check.py) ／ [素材抽出・字幕編集](.agents/skills/short-drama-studio/scripts/studio.py)

Windows・Python 3.12で外部Pythonライブラリなしの4秒テストを検証。実素材で末尾画像・音声の抽出と字幕付き結合を確認しています。パン屋の台本は説明用です。新規アカウントでの有料生成や、macOS・Ubuntuでの実機検証は行っていません。第三者のスキル、認証情報、元の人物画像や音声は同梱していません。
