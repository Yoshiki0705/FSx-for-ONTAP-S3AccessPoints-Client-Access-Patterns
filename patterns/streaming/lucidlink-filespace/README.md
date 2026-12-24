# LucidLink のファイルスペース（利用者のストレージに置く形）: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: 仕組みと契約の条件は公式の文書で確認（`D`、2026-12-06）。FSx for ONTAP のアクセスポイントを置き場にする構成は試していません（`C`）。`D` は公式文書に書かれていること、`C` は実測も文書もないことを指します（[凡例](../../../docs/compatibility-matrix.md)）。試していない理由は、利用者のストレージに置く形が Enterprise プランの機能で、LucidLink との契約が要るためです（理由: 予算）。LucidLink の FAQ によると、データは LucidLink 独自の形式で置かれるため、ボリュームのファイルを NFS や SMB で使う目的には向かないと読めます。契約のある読者が手元で確かめる手順は「確認手順」にあります。

## 概要と対象の利用場面

LucidLink のファイルスペースは、デスクトップにドライブとしてマウントする共有ドライブです。データはオブジェクトストレージに置かれ、Enterprise プランでは、その置き場を利用者自身のオブジェクトストレージにできます（料金ページの Bring your own storage。[Plans and pricing](https://www.lucidlink.com/pricing)、2026-12-06 に閲覧）。FSx for ONTAP のアクセスポイントは S3 の形で読み書きできるので、置き場として使えるように見えます。

## 前提

S3 Access Points の前提と上限は、Playbook（FSx-for-ONTAP-Adoption-Playbook。このリポジトリの上位の索引で、S3 Access Points の仕様と上限を持つ）の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。このページには書き写しません。

## 構成と流れ

ファイルスペースは、データをブロックに分けてオブジェクトストレージに置き、各クライアントは必要なブロックだけを取り寄せます（[Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway)、2026-12-06 に閲覧）。LucidLink Connect の FAQ は、通常のファイルを「ブロックに分け、クライアント側で暗号化した LucidLink 独自の形式」とし、データをバケットに直接置くことも、バケットから直接読むこともできず、すべて LucidLink のクライアントを通すと書いています（[LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)、2026-12-06 に閲覧）。

このため、仮に FSx for ONTAP のアクセスポイントを置き場にできたとしても、ボリュームに入るのは LucidLink の暗号化されたブロックで、元のファイルではありません。NFS や SMB の利用者は、それをファイルとして読めません。S3 の形で読み書きできることと、中身が NAS の利用者に使える形であることは、別の条件です。

## 設定手順

未実施です（理由: 予算。Enterprise プランの契約が要る）。

## 確認手順

契約のある読者が、自分の環境で確かめる手順です。この手順は、LucidLink の Classic ヘルプセンターの「Initialize Other Cloud Filespace」（2026-12-24 に閲覧）に沿って組んだもので、現行の画面と一致するかは確かめておらず、このリポジトリでは実行していません。結果は、[手動チェックリスト](../../../checklists/vendor/lucidlink-filespace/CHECKLIST.md)に記入します。

1. 対照（LucidLink を使わずに、同じストレージへの読み書きが成功することを確かめる）: 登録に使うアクセスキーで、`aws s3api put-object --bucket <エイリアス> --key lucidlink-check/a.txt --body a.txt` と、`aws s3api get-object --bucket <エイリアス> --key lucidlink-check/a.txt b.txt` を実行します。両方成功し、`a.txt` と `b.txt` が同じ内容であることが合格の条件です。
2. 登録: ファイルスペースの作成で、Other Cloud を選び、エンドポイントの URL と、バケット名（アクセスポイントのエイリアス）、リージョンを入れて、初期化します。合格の条件は、初期化が完了することです。失敗したときは、エラーの全文を記録します。アクセスポイントは仮想ホスト形式だけを受け付けます。
3. 中身の見え方: 2 が成功したら、ファイルスペースにファイルを 1 つ書き、ボリュームを NFS か SMB でマウントして、置かれたものを見ます。FAQ の記述どおりなら、元のファイルは見えず、LucidLink のブロックだけが入ります。合格の条件は、見えたものと、元のファイルとして開けたかどうかを、そのまま記録することです。

## 既知の制約

- ボリュームに入るデータは LucidLink 独自の形式で、NFS や SMB からはファイルとして使えません（上の「構成と流れ」）。
- 利用者のストレージに置く形は、Enterprise プランの機能です（料金ページ）。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | FSx for ONTAP にデータを集める目的には向かないと読める。NAS の利用者と同じデータを LucidLink から使うなら、[LucidLink Connect](../lucidlink-connect/README.md) の形を検討する |
| 制約 | 上の「既知の制約」。FSx for ONTAP のアクセスポイントを置き場にできるかは、試していない（理由: 予算） |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

「確認手順」のあとに、確認用に作ったファイルスペースを LucidLink 側で削除し、アクセスポイントの `lucidlink-check/` のオブジェクトを `aws s3api delete-object` で削除します。確認用に作ったアクセスキーは、AWS 側で無効にして削除します。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| データの置き方 | `D` | [LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)、[Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway)、2026-12-06 |
| 契約の条件 | `D` | [Plans and pricing](https://www.lucidlink.com/pricing)、2026-12-06 |
| 設定手順 | `C` | - |
| 確認手順 | `C` | - |
