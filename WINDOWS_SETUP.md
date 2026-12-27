# Windows 11 初期設定 ｜ Workが実行する手順

READMEの初期設定を依頼された場合に使う。利用者にシェルの入力を求めず、以下の処理はWorkが行う。各手順の結果を確認し、失敗したまま成功を報告しない。コマンド例のパスは実際の場所に合わせる。

## 1. ローカル環境と権限

- 利用者のWindows 11 PCと選択フォルダを確認する。クラウド環境に代わりにインストールしない。ローカル操作が禁止されている場合は必要な権限を説明して止める。
- README.md、.agents/skills/short-drama-studio/SKILL.md、tools/check.py がそろうルートから作業する。PowerShellでは日本語ファイルをUTF-8として読む。
- 既存環境を尊重する。インストール前に不足分と配布元を示し、利用者の承認を得る。ソフト導入は生成・外部への素材送信・購入の許可を兼ねない。システムの保護機能や実行ポリシーは変更しない。

## 2. 必要なものだけを導入

PowerShellで `Get-Command python,py,ffmpeg,ffprobe,winget,dreamina-canvas -ErrorAction SilentlyContinue` を確認。Pythonはストアの実行エイリアスだけのことがあるため、実際にバージョンも確認する。Gitはclone方式でのみ必要。

| 必要なもの | 合格条件 | 不足時に承認を得て行う作業 |
|---|---|---|
| [WinGet](https://learn.microsoft.com/windows/package-manager/winget/) | winget --version が動作 | 必要な場合のみ、Microsoft Storeの「アプリ インストーラー」を案内。本人の操作が必要なら完了後に再確認 |
| [Python](https://www.python.org/downloads/windows/) | python または py -3 が3.10以上 | `winget install --id Python.Python.3.12 -e --source winget` |
| [FFmpeg](https://www.gyan.dev/ffmpeg/builds/) | ffmpeg と ffprobe が利用可能。ass、libx264、aacは手順3で検査 | `winget install --id Gyan.FFmpeg -e --source winget` |
| 日本語フォント | メイリオ等で日本語の字形が表示される | 既存の游ゴシック等を先に試す。なければ[Noto Sans JP](https://fonts.google.com/noto/specimen/Noto+Sans+JP)の導入を提案。承認後に公式配布を取得し、Windowsのフォント画面で必要な操作だけを案内 |

事前に `winget show --id パッケージID -e --source winget` で配布元を確認。利用条件や管理者確認は本人の操作を待つ。承認なく既存版を削除・更新しない。導入後は新しいプロセスのPATHか実際の実行ファイルを使う。アプリ再起動が必要な場合のみ利用者に依頼。Pythonの追加パッケージは不要。

## 3. PC内での動作確認

~~~powershell
python tools/check.py --demo --font "Meiryo"
~~~

利用できるPythonと日本語フォントに合わせて置換する。成功時に出力された work/test-…/demo.mp4 のリンクを提示し、日本語の表示を確認。字幕テストはDreaminaの認証なしで行える。

## 4. Dreamina CLI・公式スキル

- `dreamina-canvas version` と公式スキルの両方を確認する。既存環境が使える場合は導入を省略。スキルが見えない場合はインストール先を確認し、必要なら新しいチャットで再読込する。
- 不足時は [Dreamina公式手順](https://dreamina.capcut.com/resource/how-to-use-dreamina-cli) でWindows版の配布元を確認する。承認後、公式の `https://dreamina.capcut.com/canvas-cli/install.ps1` を一時ファイルに取得する。例は以下のとおり。

~~~powershell
$installer = Join-Path ([IO.Path]::GetTempPath()) ("dreamina-" + [guid]::NewGuid().ToString() + ".ps1")
Invoke-WebRequest -Uri 'https://dreamina.capcut.com/canvas-cli/install.ps1' -UseBasicParsing -OutFile $installer
Get-Content -LiteralPath $installer -Encoding UTF8
~~~

- 配布内容・対象・書き込み先を確認し、承認範囲内でのみ、同じセッションで `& $installer` を実行する。取得した内容が不明、配布方法が変わった、実行制限がある場合は停止して説明する。実行制限の回避や無断での権限昇格は行わない。
- 導入結果を確認し、公式スキルの指示を読む。以下はCLIの現行ヘルプ・公式手順に合わせて実行する。

## 5. 認証とログイン待ち

1. 公式CLIで briefing、auth account、canvas current を確認。利用できる認証は再利用。接続エラーや未選択のキャンバスを未ログイン扱いしない。
2. 未認証のときだけ `dreamina-canvas auth login --non-interactive --format json` を実行。返された公式の認証リンクを本人に提示。自動で開いた画面を二重に開かない。本人がブラウザでログインし、連携を許可する。
3. authorization_required の場合は同じプロファイルで直ちに auth wait を開始。data.challenge.deviceCode を内部で受け渡し、最大5分待つ。端末コード・トークン・生の応答を会話や共有ファイルに転記しない。パスワードやワンタイムコードを聞かない。
4. auth account で完了を確認し、個人・チームの利用先、残高、model ls --type video と選択モデルの詳細で対応画質や秒数を確認する。モデルが使えない場合は代替案を提示し、選択を待つ。
5. ローカルテストの結果、Dreamina連携の成否、未完了項目を簡潔に返す。セットアップだけの依頼ならここで終了。自動生成や素材登録はしない。

## 制作時のローカル操作例

実制作を依頼された場合に使用。時刻、入力、フォントは素材の実測と手順3に合わせる。最初の音声が悠斗、二つ目が陸。既存の出力を上書きしない。

~~~powershell
python .agents/skills/short-drama-studio/scripts/studio.py bridge work/A.mp4 work/refs --voice 9.05 11.95 --voice 0.05 2.95
python .agents/skills/short-drama-studio/scripts/studio.py finish work/A.mp4 work/B.mp4 --csv work/lines.csv --font "Meiryo" --out work/final.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact work/final.mp4
~~~

全話の本編生成後にチャットで確認し、西新宿個別指導塾の3秒Vを希望された話だけ、finishに `--end work/end.mp4` を追加する。テストと同じフォントで字幕を検証する。
