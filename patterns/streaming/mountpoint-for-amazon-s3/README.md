# Mountpoint for Amazon S3: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: ファイル操作の挙動は公式文書で確認（`D`、2026-12-24）。Amazon FSx for NetApp ONTAP（以下、FSx for ONTAP）のアクセスポイントでの動作は、Linux の EC2 から 1 回ずつ実測（`M`）しました。`M` は自分で実行して確認したこと、`D` は公式文書に書かれていること、`C` はどちらでもないことを指します（[凡例](../../../docs/compatibility-matrix.md)）。
>
> **結果**（Mountpoint 1.24.0 は 2026-11-24、1.25.0 は 2026-12-06、各 1 回）:
>
> - マウント: エイリアスと ARN のどちらでもマウントできました。成否は、同じ測定で試した S3 汎用バケットのマウントと一致しました（1.25.0 は 20 項目、[記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md#mountpoint-1250)）。
> - 既定のフラグ: 新規ファイルの作成と読み出しだけが成功し、上書き、追記、削除は `Operation not permitted` で失敗しました。
> - `--allow-overwrite --allow-delete`: 上書きと削除が成功しました。名前の変更（`Function not implemented`）と追記（`Operation not permitted`）は、この 2 つのフラグを付けても失敗しました。
> - NFS で書いたファイルを Mountpoint 1.26.0 の `--read-only` マウントから読む操作は、1 回測りました（8 MiB の SHA-256 が一致。[記録](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。SMB は測っていません。FSx for ONTAP のアクセスポイントが Mountpoint のサポート対象かは、文書に記載がありません。

## 概要と対象の利用場面

S3 のオブジェクトを、`open` や `read` のファイル操作で扱うためのクライアントです。FSx for ONTAP のデータには、S3 Access Points 経由のマウント、S3 API を直接使うツール、NFS または SMB の直接マウントの 3 つの経路があります。使い分けは [Mountpoint for Amazon S3 と S3 Access Points の使い分け](../../../docs/mountpoint-vs-s3-access-points.md) にあります。

想定する使い方は、IAM ロールで S3 を読むように組んだ Linux の計算環境から、NAS 側（NFS や SMB のクライアント）が書いたボリュームのデータを読む場面です。この使い方のうち、NFS で書いたファイルの読み取りは Mountpoint 1.26.0 の `--read-only` で 1 回測りました（[記録](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。SMB は測っていません。この使い方を FSx for ONTAP について示した AWS と Mountpoint の公式文書は、2026-12-06 の確認では見つかっていません（探した範囲は[根拠の有無](../../../docs/mountpoint-vs-s3-access-points.md#fsx-for-ontap-のデータに-mountpoint-を使う根拠の有無)）。ファイルのパスを使うアプリで NFS や SMB が使えるなら、NFS か SMB でボリュームをマウントする方が、Mountpoint の書き込みの制約を受けません。データの正本が S3 の汎用バケットにあるなら、そのバケットを Mountpoint でマウントします。

## 前提

S3 Access Points の前提と上限は、Playbook（FSx-for-ONTAP-Adoption-Playbook。このリポジトリの上位の索引で、S3 Access Points の仕様と上限を持つ）の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。このページには書き写しません。

Mountpoint は Linux に導入します。Amazon Linux 2023 では `sudo dnf install mount-s3` です（[Mountpoint の README](https://github.com/awslabs/mountpoint-s3/blob/main/README.md)、2026-12-24 に閲覧）。実測したのは Amazon Linux 2023 の EC2 だけで、ほかの OS は測っていません（理由: 範囲外。記録の目的は成否の確認）。Mountpoint を動かすロールの最小権限は、次の「必要な IAM 権限」にあります。

## 必要な IAM 権限

Mountpoint の文書（[CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md) の「IAM permissions」、2026-12-24 に閲覧）は、S3 汎用バケットについて、次の権限を挙げています。

| 操作 | 必要な権限 |
|---|---|
| マウントと一覧 | `s3:ListBucket` |
| ファイルの読み出し | `s3:GetObject` |
| 新規ファイルの書き込み（既定で有効） | `s3:PutObject`、`s3:AbortMultipartUpload` |
| 削除（`--allow-delete` を付けたとき） | `s3:DeleteObject` |

読み出しだけにするなら `s3:ListBucket` と `s3:GetObject` です。SSE-KMS で暗号化したオブジェクトには、別に KMS の権限（`kms:Decrypt`、書き込みには `kms:GenerateDataKey` も）が要ります。

アクセスポイントでは、AWS の文書（[アクセスポイントの IAM ポリシー](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-points-policies.html)、2026-12-24 に閲覧）の形に合わせ、`s3:ListBucket` の対象はアクセスポイントの ARN、オブジェクトの権限の対象は `<アクセスポイントの ARN>/object/*` にします。上の表をこの形に読み替えた最小権限のポリシーを、FSx for ONTAP のアクセスポイントで 1 つずつ外して確かめた記録はありません（理由: 時間。測定のロールは、全ツール共通のより広い権限でした。[stage3-instance-policy.json](../../../benchmarks/stage3-instance-policy.json)）。これらの IAM の判定に通っても、最後は、アクセスポイントに設定したファイルシステムユーザーの権限で判定されます（次の「構成と流れ」）。

プレフィックスだけをマウントするとき、`s3:ListBucket` は `Resource` ではなく `s3:prefix` 条件キーで絞ります（Mountpoint の文書）。アクセスポイントでの動作は、測っていません（理由: 範囲外）。

Mountpoint の文書によると、Mountpoint は IAM Identity Center（SSO）の認証に対応していません。EC2 のインスタンスロールなど、短期の認証情報を使います。

## 構成と流れ

Mountpoint は、ファイル操作を S3 の API 呼び出しに変換します。S3 の IAM の判定の後に、アクセスポイントに設定したファイルシステムユーザーの権限で判定されます（[FSx for ONTAP ユーザーガイド](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html)、2026-11-24 に閲覧）。新しいファイルは、書いたプロセスが `close` するまで、読めるようになりません（[SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md)、2026-12-24 に閲覧）。

## 設定手順

Mountpoint の文書は、S3 標準バケットのアクセスポイントを、ARN かエイリアスで指定できると書いています（[CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md)、2026-12-24 に閲覧）。FSx for ONTAP のアクセスポイントのエイリアス（`-ext-s3alias`）をこの形で渡せるかは、文書に記載がありません。2026-11-24 に、エイリアスと ARN のどちらでもマウントできました（[記録](../../../benchmarks/records/2026-11-24-client-tools-stage3.md)）。測定では、`--region` を付け、`--debug --log-directory` でログを取りました（[測定のスクリプト](../../../benchmarks/scripts/stage3-measure.sh)）。

| 値 | 意味 | 取得方法 |
|---|---|---|
| `<エイリアス>` | アクセスポイントのエイリアス（`<名前>-<メタデータ>-ext-s3alias` の形） | `aws fsx describe-s3-access-point-attachments --region <リージョン> --names <アクセスポイント名> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text`（[AWS CLI のパターン](../../ingest/aws-cli/README.md)の「置き換える値」の表と同じコマンド） |
| `<リージョン>` | アクセスポイントのあるリージョン。測定は `ap-northeast-1` | FSx for ONTAP のコンソールか、ファイルシステムを作ったときの指定 |
| `<アクセスポイント名>` | アクセスポイントを作ったときの名前 | 自分で決めた値。忘れたときは、上のコマンドと同じ `aws fsx describe-s3-access-point-attachments` の出力の `Name` |
| `<アカウント ID>` | アクセスポイントを持つ AWS アカウントの 12 桁の ID | `aws sts get-caller-identity --query Account --output text`（アクセスポイントを自分のアカウントに作った場合） |
| `/path/to/mount` | マウント先のディレクトリ | 空のディレクトリを先に `mkdir -p` で作ります。Mountpoint の文書は「マウント先にするディレクトリ」と書き、作成には触れていません。`mount-s3` が作るかは、確かめていません |

ARN は、`--query` を `S3AccessPointAttachments[0].S3AccessPoint.ResourceARN` にして、`aws fsx describe-s3-access-point-attachments` で取得することもできます。

```bash
# 既定のフラグ（新規ファイルの作成と読み出しだけ）。エイリアスで指定
mount-s3 <エイリアス> /path/to/mount --region <リージョン>
# アクセスポイントの ARN で指定
mount-s3 arn:aws:s3:<リージョン>:<アカウント ID>:accesspoint/<アクセスポイント名> /path/to/mount --region <リージョン>
# 上書きと削除を許可する
mount-s3 <エイリアス> /path/to/mount --region <リージョン> --allow-overwrite --allow-delete
# 読み出しだけに使う（S3 への変更をすべて禁じる）
mount-s3 <エイリアス> /path/to/mount --region <リージョン> --read-only
# 失敗の原因を調べる。ログを --log-directory のディレクトリへ出す
mount-s3 <エイリアス> /path/to/mount --region <リージョン> --debug --log-directory /path/to/logs
```

読み出しだけに使うときは `--read-only` を付けます。Mountpoint の文書は、このフラグを、マウントを通した S3 への変更をすべて禁じるものと書きます（[CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md)、2026-12-24 に閲覧）。`--read-only` を付けたマウントでの書き込みの失敗は、測っていません（理由: 範囲外）。

## 確認手順

自分のアクセスポイントで、次の順に確かめます。手順 2 から 5 の操作（`ls`、`cp`、`sha256sum`、`mv`、`rm`）は、記録の項目と同じです。

1. 対照（同じアクセスポイントを、Mountpoint を使わずに操作して成功することを確かめる）: `aws s3api list-objects-v2 --bucket <エイリアス> --max-keys 1` が成功すること。失敗するときは、IAM の権限、アクセスポイントのネットワーク起点（VPC 起点のアクセスポイントは VPC 内のクライアントから使う）、エイリアスの綴りを確かめます。
2. 既定のフラグでマウントし、`ls /path/to/mount` が成功すること。マウントに失敗したときは、`mount-s3` のエラーと、`--debug --log-directory` のログを見ます。
3. `head -c 1048576 /dev/urandom > ./1m.bin` で 1 MiB のファイルを作ります。`cp ./1m.bin /path/to/mount/check.bin` と `sha256sum /path/to/mount/check.bin` が成功し、ハッシュが元のファイルと一致すること。
4. 同じ名前へもう一度 `cp` する（上書き）と `Operation not permitted`、`mv /path/to/mount/check.bin /path/to/mount/renamed.bin` が `Function not implemented` で失敗すること。
5. `umount /path/to/mount` で外し、`--allow-overwrite --allow-delete` を付けてマウントし直し、上書きと `rm /path/to/mount/check.bin` が成功すること。

3 から 5 の結果が記録と同じなら、手元の構成は記録の条件と同じ動きをしています。違うときは、`mount-s3 --version` の出力とエラー全文を残します。手順 5 の前に止めたときは、アクセスポイントに `check.bin` が残ります。`--allow-delete` を付けて消すか、`aws s3 rm s3://<エイリアス>/check.bin` で消します。

## 既知の制約

フラグごとに、できることとできないことは次のとおりです。測定は、1.24.0（2026-11-24）と 1.25.0（2026-12-06）で、各 1 回です。

- 既定のフラグ: 新規ファイルの作成と読み出しだけができます。上書き、追記、削除は `Operation not permitted` で失敗します。
- `--allow-overwrite`: 既存のファイルの上書きを許可します。Mountpoint の文書では、既存のファイルを `O_TRUNC` で開き、先頭から順に書く必要があります。`--allow-delete` と一緒に付けて、64 MiB のファイルでの上書きが成功しました。
- `--allow-delete`: `rm` を許可します。Mountpoint の文書では、削除はオブジェクトにすぐ反映されます。`--allow-overwrite` と一緒に付けて、`rm` が成功しました。
- 名前の変更: 測った 2 つのフラグを付けても、`Function not implemented` で失敗しました。1.25.0 のログには、名前の変更の要求に対してサービスが HTTP 501 `NotImplemented` を返した記録があります。Mountpoint の文書は、名前の変更を S3 Express One Zone のオブジェクトだけが対象と書きます。S3 Express One Zone では測っていません（理由: 対象外の製品）。
- 追記: 測った 2 つのフラグを付けても、`Operation not permitted` で失敗しました。Mountpoint の文書は、追記を S3 Express One Zone のディレクトリバケット（Availability Zone 内）だけが対象とし、`--incremental-upload` も要ると書きます。`--incremental-upload` を付けた測定はありません（理由: 対象外の製品）。
- `mkdir` は、既定のフラグのマウントでは成功し、`--allow-overwrite --allow-delete` を付けたマウントでは、同名のプレフィックスが既にあると失敗しました。
  - 根拠: Mountpoint の文書では、`mkdir` は S3 に変更を加えないローカルの操作で、ファイルを書いてアップロードするまで他のクライアントから見えません。
  - 観測: 既定のフラグのマウントでは、`mkdir` とその下への書き込みが成功しました（1.24.0）。フラグ付きのマウントでは、`mkdir` が失敗しました（終了コードは 1.24.0 と 1.25.0 のどちらも 1）。1.25.0 のメッセージは `File exists` でした。直前の既定のフラグのマウントが同じ名前のディレクトリの下にファイルを書いていて、そのキーのプレフィックスが既にあったためです（汎用バケットのマウントも同じ。[記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)の追記）。成功したのは既定のフラグのマウント、失敗したのは同名のプレフィックスが既にあるフラグ付きのマウントで、版の差ではありません。
  - 測っていないこと: 1.24.0 のメッセージ（ログが残っておらず確認できていません）。
- NFS で書いたファイルは、Mountpoint 1.26.0 の `--read-only` マウントから読めました（8 MiB の SHA-256 が一致）。あとから書いたファイルは 2 秒後に見え、書き込みは `Read-only file system` で失敗しました（1 回、[記録](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。SMB は測っていません。
  - 根拠: Mountpoint の文書では、既定では、ほかのクライアントが作った新しいオブジェクトはすぐに見えます。既存のオブジェクトを変えたときは、`stat` が古い情報を最大 1 秒（既定）返すことがあります。キャッシュを有効にすると、見え方は `--metadata-ttl`（既定 1 分）まで古くなりえます（SEMANTICS.md、2026-12-24 に閲覧）。
  - 測っていないこと: これは S3 の汎用バケットについての記述で、NFS で書いたファイルに当たるかは確かめていません（理由: 範囲外）。
- 上書きの防止: `--allow-overwrite` を付けなくても、新しいファイルの作成の確認と書き込みの完了の間に別のクライアントが同じキーを作ると、Mountpoint はそれを置き換えます（Mountpoint の文書）。
- ファイルの所有者と権限: Mountpoint の文書では、既定ではマウントしたローカルのユーザーだけが読めます。ほかのユーザーに許すには `--allow-other` を付けます。所有者と権限は、マウントの後に `chmod` や `chown` では変えられず、`--uid`、`--gid`、`--file-mode`、`--dir-mode` で指定します。この判定は、アクセスポイントのファイルシステムユーザーの権限とは別の層です。この組み合わせは測っていません（理由: 範囲外）。
- アクセスポイント側の制約は Playbook にあります。
- Mountpoint の README は、Amazon S3 のために設計されていると書いています。S3 に似た API を持つ他のストレージでは動く場合があるが、サポートの対象外としています。FSx for ONTAP のアクセスポイントがこれに当たるかは書かれていません。

名前の変更と追記が失敗する根拠は、上の 2026-11-24 と 2026-12-06 の測定と、Mountpoint の文書（[SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md) と [CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md)、該当の節を 2026-12-24 に閲覧）です。1.24.0 と 1.25.0 の比較は、`mp-` で始まる 42 件の確認項目の終了コードが同じだったことまでです（[記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)の追記）。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | Mountpoint 一般では、大きなオブジェクトの読み出しが中心のアプリケーションと、新規ファイルを 1 つのクライアントから順に書く用途。FSx for ONTAP のアクセスポイントに使う用途は、公式文書が見つからない（[根拠の有無](../../../docs/mountpoint-vs-s3-access-points.md#fsx-for-ontap-のデータに-mountpoint-を使う根拠の有無)） |
| 制約 | サポートの対象かは文書に記載がない。名前の変更と追記は、`--allow-overwrite --allow-delete` を付けても、汎用バケットと同じく失敗した（2026-11-24、2026-12-06） |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

マウントを外す前に、書き込み中のファイルを `close` します。書いたプロセスが `close` すると、通常はアップロードが完了します。空のファイルや、別のプロセスが閉じた場合は、非同期に完了します（SEMANTICS.md）。アップロードが成功したことを確かめたいときは、`close` の前に `fsync` を呼びます。`fsync` がエラーを返したときは、ファイルがアップロードされていない可能性があります（SEMANTICS.md）。そのあと、`umount /path/to/mount` で外します（`sudo` が要る場合があります。Mountpoint の README）。

`--allow-delete` を付けた `rm` は、オブジェクトをすぐ削除します。FSx for ONTAP のアクセスポイントは S3 のオブジェクトのバージョニングに対応しないため（[Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)、2026-12-24 に閲覧）、S3 側では戻せません。ボリュームの Snapshot で戻せるかは、このリポジトリでは測っていません（理由: 範囲外）。

実機確認のために作ったアクセスポイントとバケットは、[実機確認の手順書](../../../benchmarks/stage3-runbook.md)の後片付けの台本で削除します。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| 公開されている版と測った版 | `D` | [Mountpoint のリリース](https://github.com/awslabs/mountpoint-s3/releases)。2026-12-24 に 1.26.0（2026-12-10 公開）が最新でした（2026-12-04 は 1.25.0）。測った版は 1.24.0 と 1.25.0 で、1.26.0 は測っていません |
| ファイル操作の挙動 | `D` | [SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md)、[CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md)、2026-12-24 |
| 設定手順 | `M` | [2026-11-24 の記録](../../../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-06 の記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
| 確認手順 | `M` | [2026-11-24 の記録](../../../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-06 の記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
