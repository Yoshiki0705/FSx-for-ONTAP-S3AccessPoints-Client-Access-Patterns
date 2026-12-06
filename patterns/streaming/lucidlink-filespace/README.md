# LucidLink のファイルスペース（利用者のストレージに置く形）: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: 仕組みと料金の扱いは公式の文書で確認（`D`、2026-12-06）。FSx for ONTAP のアクセスポイントを置き場にする構成は試していません（`C`）。下の理由で、FSx for ONTAP にデータを集める目的には合いません。

## 概要と対象の利用場面

LucidLink のファイルスペースは、デスクトップにドライブとしてマウントする共有ドライブです。データはオブジェクトストレージに置かれ、Enterprise プランでは、その置き場を利用者自身のオブジェクトストレージにできます（料金ページの Bring your own storage。[Plans and pricing](https://www.lucidlink.com/pricing)、2026-12-06 に閲覧）。FSx for ONTAP のアクセスポイントは S3 の形で読み書きできるので、置き場の候補に見えます。

## 前提

S3 Access Points の前提と上限は [Playbook の S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。このページには書き写しません。

## 構成と流れ

ファイルスペースは、データをブロックに分けてオブジェクトストレージに置き、各クライアントは必要なブロックだけを取り寄せます（[Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway)、2026-12-06 に閲覧）。LucidLink Connect の FAQ は、通常のファイルを「ブロックに分け、クライアント側で暗号化した LucidLink 独自の形式」とし、データをバケットに直接置くことも、バケットから直接読むこともできず、すべて LucidLink のクライアントを通すと書いています（[LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)、2026-12-06 に閲覧）。

このため、仮に FSx for ONTAP のアクセスポイントを置き場にできたとしても、ボリュームに入るのは LucidLink の暗号化されたブロックで、元のファイルではありません。NFS や SMB の利用者は、それをファイルとして読めません。S3 の形で読み書きできることと、中身が NAS の利用者に使える形であることは、別の条件です。

## 設定手順

未記入。試していないため書きません。

## 確認手順

試す場合は、[手動チェックリスト](../../../checklists/vendor/lucidlink-filespace/CHECKLIST.md)に、利用者が手元で記入します。LucidLink がアクセスポイントのエイリアスを置き場として受け付けるかは、確かめていません。

## 既知の制約

- ボリュームに入るデータは LucidLink 独自の形式で、NFS や SMB からはファイルとして使えません（上の「構成と流れ」）。
- 利用者のストレージに置く形は、Enterprise プランの機能です（料金ページ）。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | FSx for ONTAP にデータを集める目的には向かない。NAS の利用者と同じデータを LucidLink から使うなら、[LucidLink Connect](../lucidlink-connect/README.md) の形を検討する |
| 制約 | 上の「既知の制約」 |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

未記入。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| データの置き方 | `D` | [LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)、[Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway)、2026-12-06 |
| 料金の扱い | `D` | [Plans and pricing](https://www.lucidlink.com/pricing)、2026-12-06 |
| 設定手順 | `C` | - |
| 確認手順 | `C` | - |
