# LucidLink Connect: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: 機能と契約の条件は公式の文書で確認（`D`、2026-12-24）。FSx for ONTAP のアクセスポイントでの動作は試していません（`C`）。`D` は公式文書に書かれていること、`C` は実測も文書もないことを指します（[凡例](../../../docs/compatibility-matrix.md)）。試していない理由は、Connect が Enterprise プランの追加機能で、LucidLink との契約が要るためです（理由: 予算）。契約のある読者が手元で確かめる手順は「確認手順」にあります。

## 概要と対象の利用場面

LucidLink は、デスクトップにドライブとしてマウントするファイルスペースで、離れた拠点の編集者が大きな素材をダウンロードせずに開けるようにする製品です。LucidLink Connect は、既存の S3 互換ストレージのオブジェクトを、コピーせずにファイルスペースへリンクする機能です（[LucidLink Connect Overview](https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview)、2026-12-24 に閲覧）。FSx for ONTAP では、NAS 側で作られたボリュームのデータを、アクセスポイント経由でリンクし、離れた拠点の編集者へ見せる形が考えられます。ほかのツールとの比較は[ツールごとの確認結果の表](../../../docs/tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。

## 前提

S3 Access Points の前提と上限は、Playbook（FSx-for-ONTAP-Adoption-Playbook。このリポジトリの上位の索引で、S3 Access Points の仕様と上限を持つ）の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。このページには書き写しません。

LucidLink 側の前提は、Overview によると次のとおりです。操作する人は、ワークスペースの Owner か Admin、またはファイルスペースの管理者です。ファイルスペースの形式は 3.6 以上です。接続先には、`https://` で始まるエンドポイントと、`s3:GetObject`（一覧を見るなら `s3:ListBucket` も）だけを許す読み取り専用のアクセスキーが要ります。

読み取り専用のアクセスキーの権限の範囲は、LucidLink の文書で全文を確認できていません。再確認しようとしたとき、Overview のページは HTTP 403 で開けませんでした。上の `s3:GetObject` と `s3:ListBucket` は、以前に読んだ Overview の記述です。LucidLink が、これ以外の権限を要求するかは、確認していません。

AWS 側では、このキーを専用の IAM ユーザーに作り、権限をアクセスポイントに限ります。AWS の文書（[アクセスポイントの IAM ポリシー](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-points-policies.html)、2026-12-24 に閲覧）の形では、次のようになります。この例を LucidLink に登録して確かめた記録はありません（理由: 予算）。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:<リージョン>:<アカウント ID>:accesspoint/<アクセスポイント名>"
    },
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:<リージョン>:<アカウント ID>:accesspoint/<アクセスポイント名>/object/*"
    }
  ]
}
```


契約については、LucidLink Connect の FAQ が、Connect を Enterprise プランの追加機能として購入するもので、営業担当に問い合わせるよう書いています（[LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)、2026-12-06 に閲覧）。料金は、[料金ページ](https://www.lucidlink.com/pricing)を参照してください。2026-12-06 の料金ページでは、Starter と Business のプランに Connect は含まれていませんでした。

## 構成と流れ

Connect は、LucidLink のアプリの LucidLink Connect 画面で、データストア（接続先のストレージ）を追加し、ファイルを選んでリンクします（Overview）。リンクしたあとは、LucidLink のクライアントから開けます（FAQ）。リンクしたファイルは元のオブジェクトの形のまま外部のストレージに残り、ほかのアプリケーションもそのストレージから直接使えます（FAQ）。

## 設定手順

未実施です（理由: 予算。Enterprise プランの契約が要る）。FSx for ONTAP のアクセスポイントに対する設定の値は、次の「確認手順」の 2 で、自分の契約で確かめます。

## 確認手順

契約のある読者が、自分の環境で確かめる手順です。この手順は、Overview の画面の項目に沿って組んだもので、このリポジトリでは実行していません。結果は、[手動チェックリスト](../../../checklists/vendor/lucidlink-connect/CHECKLIST.md)に記入します。

1. 対照（LucidLink を使わずに、同じ読み取りが成功することを確かめる）: 登録に使うアクセスキーで、`aws s3api list-objects-v2 --bucket <エイリアス> --max-keys 1` と `aws s3api get-object --bucket <エイリアス> --key <キー> --range bytes=0-99 part.bin` を実行します。両方成功することが合格の条件です。失敗するときは、LucidLink より先に、IAM の権限、アクセスポイントのポリシーとネットワーク起点、エイリアスの綴りを直します。
2. 登録: LucidLink Connect 画面の Add data store で、S3 のデータストアを追加します。バケット名にはアクセスポイントのエイリアスを入れます。Provider は、Amazon AWS と Other のどちらで受け付けられるかを確かめます。Other のときは、エンドポイントに `https://` で始まる S3 のエンドポイントを入れます。アクセスポイントは仮想ホスト形式だけを受け付けるので、Advanced settings の Use virtual-hosted-style addressing を有効にします。合格の条件は、データストアを作ったあと、バケットの中のファイルが一覧に出ることです。Overview によると、鍵が違うか、エンドポイントに届かないと `Can't reach` と出ます。
3. 範囲指定の読み取り: 一覧から大きなファイル（動画など）を 1 つ選び、Connect files でファイルスペースにリンクします。LucidLink のデスクトップのクライアントで開き、途中の位置へ移動して読みます。合格の条件は、ファイル全体をダウンロードする前に、途中から読めることです。
4. 更新の見え方: ボリュームを NFS か SMB でマウントして、リンク済みのファイルを同じ名前で書き換えます。そのあと、LucidLink のクライアントで同じファイルを開きます。FAQ の記述どおりなら、読めなくなり、リンクを作り直す必要があります。合格の条件は、開けたか開けなかったかと、エラーの文面を、そのまま記録することです。

## 既知の制約

LucidLink の文書に書かれている制約です。FSx for ONTAP で確かめたものではありません。

- リンクしたファイルは読み取り専用です。開いて上書きしたものは、LucidLink 独自の形式でファイルスペースに保存され、元のオブジェクトは変わりません（FAQ）。編集の結果はボリュームに戻りません。
- 元のオブジェクトが変わるか消えると、リンクは残りますが読めなくなり、リンクを作り直す必要があります（FAQ）。NAS 側で更新が続くファイルには向きません。
- リンクしたファイルは、LucidLink のゼロ知識の暗号化の対象外です。LucidLink のスナップショットにはリンクの情報だけが入り、データは入りません（FAQ）。データの保護は、ボリューム側（FSx for ONTAP のスナップショットなど）で行います。
- LucidLink がデータへのアクセス用に作る URL の有効期間は、既定で 7 日で、LucidLink が自動で更新します。スナップショットの中の URL は更新されないので、期限のあとは、スナップショットからは開けなくなります（Overview）。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 完成した素材やアーカイブのように更新が少ないボリュームのデータを、コピーせずに離れた拠点の編集者へ見せる |
| 制約 | 上の「既知の制約」。FSx for ONTAP のアクセスポイントで動くかは、試していない（理由: 予算） |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

「確認手順」のあとに、LucidLink Connect 画面で、確認用のデータストアを削除します（Delete data store）。Overview によると、データストアから作ったリンクは LucidLink から消え、ストレージの中のファイルは消えません。確認用に作った読み取り専用のアクセスキーは、AWS 側で無効にして削除し、専用の IAM ユーザーも削除します。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| 機能と制約 | `D` | [LucidLink Connect Overview](https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview)（2026-12-24）、[LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)（2026-12-06） |
| 契約の条件 | `D` | [Plans and pricing](https://www.lucidlink.com/pricing)、2026-12-06 |
| 設定手順 | `C` | - |
| 確認手順 | `C` | - |
