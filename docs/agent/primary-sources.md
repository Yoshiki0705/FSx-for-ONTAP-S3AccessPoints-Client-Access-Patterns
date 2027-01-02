# 最初に読む AWS の一次情報

FSx for ONTAP の仕様、上限、性能について書く前、または「条件が分からない」「記載がない」と報告する前に、次の 2 ページを全文で読みます。Playbook や過去の記録の記述を根拠にして、一次情報を開かないまま未確認と書くことはしません。

| ページ | 読む理由 |
|---|---|
| [Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) | ファイルシステム、ボリューム、スナップショット、SVM、S3 Access Points の数の上限。S3 Access Points を使うときだけ変わる上限は、表の「Maximum number of volumes」の行にある |
| [Performance](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/performance.html) | スループットキャパシティごとのネットワークとディスクの基準値とバースト、世代とリージョンごとの違い。測定結果を読むときの上限の目安 |

## 手順

1. 2 ページとも、`web_fetch` の全文モードで読む。検索の抜粋やセレクティブモードの空振りを根拠にしない。
2. `performance.html` は、全文を取得すると本文が空に近いことがある。その場合は同じ URL の末尾を `.md` にして取り直す（2026-12-25 に、`.html` が 108 バイト、`.md` が約 28 KB だった）。
3. 読んだ日を、書く文書の環境欄か本文に残す。数値は文書に写さず、ページへのリンクにする（この Spoke の規則 1）。
4. 条件を問われた項目は、ページの該当行の文言をそのまま確かめてから答える。表の行に小見出しや「When using ...」の形の下位項目があるので、行の途中で読み止めない。
5. ページに書かれていない条件は、「ページには書かれていない」と、読んだ日付つきで書く。

## 仕様と観測の突き合わせ

2 ページに限らず、記録や手順書が前提にする仕様は、AWS のユーザーガイド、API リファレンス、AWS のブログ、What's New の該当ページを全文で読んで確かめます。読んだ結果と実機の観測は [docs/spec-crosscheck.md](../spec-crosscheck.md) の表に 1 行ずつ書き、一致、未測定、文書にない条件を分けます。よく使うページは次のとおりです。

- [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)（使える S3 の操作、使えない機能、マルチパートとコピーの条件）
- [Troubleshooting S3 access point issues](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/troubleshooting-access-points-for-fsxn.html)（前提を確かめる ONTAP CLI、`503` と `Service Unavailable` の扱い）
- [Creating access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/create-access-points.html) と [Access points restrictions and limitations](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-point-for-fsxn-restrictions-limitations-naming-rules.html)
- S3 の操作そのものの上限は、[S3 API リファレンス](https://docs.aws.amazon.com/AmazonS3/latest/API/Welcome.html)の各操作のページ

ONTAP CLI のコマンドを書くときは、実機で書いた形のまま実行し、必要な権限（admin か advanced）を確かめます。2026-12-25 に、トラブルシューティングのページの `show-creds` が advanced 権限でしか受け付けられないことを見つけました（[記録](../../benchmarks/records/2026-12-25-ontap-cli-prerequisite-commands.md)）。

## 見落としの実例

2026-12-25 に、ボリューム数の上限が S3 Access Points で下がる条件を「未確認」と報告した。実際には Quotas ページの「Maximum number of volumes」の行に、S3 Access Points を使う場合の値（1 HA ペアは 491、2 HA ペア以上は 2 ペアで 975、12 ペアで 903）が書かれていた。Playbook の制約ノートだけを読み、Quotas ページを開いていなかった。

次のゲートが、この手順書の存在と 2 ページへのリンクを守る（`make drift` の `check_first_read.py`）。
