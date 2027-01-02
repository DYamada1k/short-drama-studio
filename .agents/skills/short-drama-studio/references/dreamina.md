# Dreamina CLIで各話を作る

見積もりと承認後の生成はWorkが実行する。コマンドは `dreamina-canvas` に続く引数の例。手元のバージョンの `--help` と照合し、構造化応答には `--non-interactive --format json` を使う。山括弧の値は実際の値に置き換え、プロンプトやファイル名はシェルのコードに連結せず独立した引数として渡す。各回の終了コードとJSONの `ok` を確認する。

## 見積もりまで

1. `version`、`auth status`、`briefing`、`auth account`、`space current` で実行環境と利用先を確認する。未認証のときだけ本人に公式ログインを依頼する。`model ls --type video --refresh` でモデルIDとモード、参照数、縦9:16、解像度、30秒・1本の組み合わせを確認する。第一候補はSeedance 2.5 Draft、480P。
2. 新作だけ `canvas create <作品名>` を実行し、プロジェクトIDを記録する。以降は対象のIDを毎回指定する。承認された新規の架空人物画像だけを `resource upload --project-id <P> --file <画像> --type image --import-kind external_generated` で登録する。同じ素材はIDを再利用する。宣伝Vはアップロードしない。
3. `30s.txt` の「画像1」などの初出直後に対応する `{{res:画像ID}}` を入れ、同じ順序で画像ごとに `--ref res:<画像ID>` を1つずつ指定する。次の例で最初に `--dry-run` を付けて構文・参照順・保存のみの計画を検査し、成功したらそのフラグを外して下書きを1回保存する。`--run` は付けない。画像なしの場合は、許可とモデル対応を確認して `--mode t2v` にし、参照指定を省く。

~~~text
node create video --project-id <P> --title <話名> --mode m2v --model <モデルID> --ratio 9:16 --resolution 480P --duration 30 --count 1 --prompt <全文> --ref res:<画像ID>
~~~

4. `node show --project-id <P> --node-id <N>` で台本、参照順、モデル、`durationSeconds=30`、`outputCount=1`、既存結果がないことを確認する。`node quote --project-id <P> --node-id <N>` で見積もる。対象IDと下書きの版（draftVersion）を照合する。各話の maxCredits と合計を提示して停止する。値が不明なら推測しない。**見積もりだけの依頼では次の工程を実行しない。**

## 利用者が制作と予算を承認した後

1. 話ごとに `node show` と `node quote` を再実行し、承認された内容、話別上限、合計の残額を照合する。変更・超過・結果不明のときは実行しない。
2. `node confirm --project-id <P> --node-id <N> --credit-ceiling <話別の承認上限>` で上限を指定する。応答の上限を照合し、creditConfirmationToken はプロセス内だけで扱う。応答原文、トークン、署名付きURLはチャットやログに出さない。
3. 送信前に当該話のUUIDを進行記録に保存し、`node run --project-id <P> --node-id <N> --submit-id <UUID> --credit-token <トークン>` を1回実行する。続いて `operation wait <UUID> --project-id <P> --timeout 30m --interval 10s` で同じ処理を確認する。通信断や時間切れなら `operation status <UUID> --project-id <P>` で照会する。新しい送信はしない。
4. 成功した対象話の映像1本を照合し、`resource download <動画ID> --project-id <P> --output <話別フォルダ/raw.mp4>` で取得する。映像・音声・実尺を確認してから字幕編集に進む。

<a id="trouble"></a>
## CLIが動かない場合

- 起動できない場合は、実行権限、`Get-Command dreamina-canvas`、PATH、実体、バージョンを確認する。引数エラーなら該当コマンドの `--help` を調べる。
- 認証情報を読み取れない場合と未ログイン、DNS・ネットワーク障害、利用先の相違、モデルの未対応を区別する。実行制限を回避せず、原因を特定できなければ調査済みの事実と不明点を分ける。
- 許可範囲で修正可能ならWorkが対応する。本人の認証や権限が必要な工程だけ止め、完了範囲と必要な最小限の操作を伝える。画面操作への切り替え、無断の分割・モデル変更・再生成は行わない。
