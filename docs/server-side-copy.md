# サーバー側コピーとクライアントツール

🌐 **言語**: **日本語** | [English](server-side-copy.en.md)

> **区分**: このページは、サーバー側コピーを起こす指定と、実機で確かめた結果を持ちます。256 MiB のコピーは 2026-11-24 に、コピー元が 5 GiB を超えるコピーは 2026-11-27 と 2026-12-06 に、AWS CLI、s5cmd、rclone で各 1 回確かめました。実機の確認は、ap-northeast-1 の第 1 世代 `SINGLE_AZ_1` ファイルシステム（UNIX セキュリティスタイルのボリューム、クライアントは Amazon Linux 2023 の EC2）での結果です。AWS に接続しない 2026-12-24 の確認は、クライアントが送るヘッダーだけを示し、アクセスポイントの応答は示しません。
> **Playbook の別の観測（2026-12-21）**: Access Point をコピー元、汎用バケットをコピー先とする `CopyObject` と `UploadPartCopy` が、別の検証で試した 9 条件のすべてで `403 AccessDenied` になったと、Playbook の[ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/access-point-to-bucket-copy-denied.md)が記録しています（バケットから Access Point へのコピーは成功）。このページの、コピー先がバケットの結果（2026-11-27 の rclone など）は、それより前の 1 回ずつの観測です。コピー元をアクセスポイントとするコピーを使うときは、先に自分の環境で 1 回試してください。このリポジトリの 2027-01-01 の再実行（[記録](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)）でも、同じ向きの `CopyObject` と `UploadPartCopy` は `AccessDenied` で、取得とバケットからアクセスポイントへのコピーは成功しました（各 1 回）。

2026-11 に、S3 Access Points を使って Amazon S3 の汎用バケットと FSx for ONTAP のボリュームの間を、`CopyObject` と `UploadPartCopy` でサーバー側コピーできるようになりました（同一リージョン。[What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/s3-access-points-server-side-copy-fsx/)、2026-11-24 に閲覧）。それまでは、サーバー側コピーができず、オブジェクトを一度取得してアップロードし直す必要がありました。このページは、クライアントツールがその新しい経路を使うのか、取得とアップロードに戻るのかを整理します。

根拠の記録は次のとおりです。

- 256 MiB のコピー（AWS CLI、s5cmd、rclone）: [2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md#サーバー側コピーの結果)。
- コピー元が 5 GiB を超えるコピー: [2026-11-27 の記録](../benchmarks/records/2026-11-27-client-tools-additional.md)と、[2026-12-06 の記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md#ボリュームとバケットの間の-6-gib-のサーバー側コピー)。5 GiB の境界は、Playbook（FSx-for-ONTAP-Adoption-Playbook）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にもあります。
- s5cmd の 6 GiB のコピーで CloudTrail に `CopyObject` が出たこと: [2026-11-30 の記録](../benchmarks/records/2026-11-30-client-tools-followup.md#s5cmd-のバケットからアクセスポイントへのコピー6-gib)。
- rclone がコピー元のストレージクラスを送ること（模擬エンドポイント、つまり AWS に接続せず手元で立てた S3 エンドポイントへ送る要求のヘッダー）: [2026-12-24 の記録](../benchmarks/records/2026-12-24-client-request-check.md)。
- Mountpoint for Amazon S3 は、サーバー側コピーを起こす指定がありません（文書の読み取り。`C`）。マウントとファイル操作の結果は [2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)にあります。

## Playbook との分担

| 論点 | 持つ場所 | 内容 |
|---|---|---|
| API の可否と制約（コピーの組み合わせ、暗号化は SSE-FSX、ストレージクラスは `FSX_ONTAP`、API 単位の実測） | Playbook | 制約ノートの[「バケットと別の Access Point の間のサーバー側のコピー」](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md#バケットと別の-access-point-の間のサーバー側のコピー) |
| どのツールが、どの指定で、サーバー側コピーを発行するか | このリポジトリ | 下の表と、判定に使った証拠の節 |
| ファイルレベルとブロックレベルの汎用のコピー・移行ツール（DataSync、rsync、robocopy、XCP など）の実機確認 | Playbook の Issue（コピー・移行ツールの実機確認） | このリポジトリは扱わない |

境界は、使う経路にあります。Playbook の Issue は NFS、SMB、iSCSI を通すツールが対象です。このリポジトリは、S3 API で S3 Access Points を使うクライアントツール（AWS CLI、s5cmd、rclone、Mountpoint for Amazon S3 など）だけを扱います。

## ツールごとの測定結果

| ツール | サーバー側コピーを起こす指定 | 測定の結果 | 確認水準 |
|---|---|---|---|
| AWS CLI | `aws s3 cp s3://<バケット>/<キー> s3://<エイリアス>/<キー>`（コピー先がバケットなら、コピー元とコピー先を入れ替える） | 256 MiB のバケットからアクセスポイントへのコピーでは、`aws s3 cp` が `UploadPartCopy` を 32 回、`aws s3api copy-object` が `CopyObject` を発行し、どちらも成功した。アクセスポイントからバケットへの 256 MiB も、どちらも成功した。コピー元が 6 GiB のときは、`aws s3 cp` が両方向で成功し、`aws s3api copy-object` が両方向で `InvalidRequest` で失敗した。指定しなくても、256 MiB と 6 GiB のコピーは成功した。ここまでの結果は AWS CLI 2.38.0 の実機の結果。AWS に接続しない確認（AWS CLI 2.38.3）では、`aws s3 cp` は `--storage-class FSX_ONTAP` を受け付けず、要求を送る前に CLI の検証で失敗する。`aws s3api` は受け付ける（[記録](../benchmarks/records/2026-12-24-client-request-check.md)） | `M` |
| s5cmd | `s5cmd cp s3://<バケット>/<キー> s3://<エイリアス>/<キー>` | 256 MiB のコピーは両方向で成功した。ログに API 名が出ないため、クライアントの送受信バイト数がオブジェクトの大きさよりずっと小さいことと、ハッシュの一致で判定した。コピー元が 6 GiB のときは、両方向で `InvalidRequest` で失敗した。バケットからアクセスポイントへの 6 GiB は、CloudTrail で `CopyObject` が 1 回出ていた。s5cmd の README は、5GB を超えるコピーを未対応と書く | `M`（256 MiB: クライアントの送受信バイト数とハッシュで判定。6 GiB: CloudTrail で `CopyObject` が 1 回、`InvalidRequest` で失敗） |
| rclone | コピー先がアクセスポイントのとき: `rclone copyto <リモート>:<バケット>/<キー> <リモート>:<エイリアス>/<キー> --s3-storage-class FSX_ONTAP`。コピー先がバケットのとき: `rclone copyto <リモート>:<エイリアス>/<キー> <リモート>:<バケット>/<キー> --s3-storage-class STANDARD`。どちらも同じリモートの中で行う | `--s3-storage-class` を付けない既定のコマンドは、両方向で失敗した（256 MiB。バケットからアクセスポイントは `InvalidStorageClass`、アクセスポイントからバケットは `InvalidArgument: FSX_ONTAP is not allowed`）。rclone は、サーバー側コピーでコピー元のストレージクラスを、コピー先への要求にそのまま付けて送る（2026-11-24 の既定のコマンドで失敗した `CopyObject` に `X-Amz-Storage-Class: STANDARD` が付いていた。2026-12-24 の模擬エンドポイントで、コピー元の `HEAD` が返した値をそのまま送ることも確かめた）。バケットのオブジェクトは `STANDARD`、アクセスポイントのオブジェクトは `FSX_ONTAP` として送られ、コピー先が受け付けない。`--s3-storage-class` を付けると、その値が優先されて成功した（256 MiB と 6 GiB、両方向） | `M`（指定なしは失敗） |
| Mountpoint for Amazon S3 | なし | サーバー側コピーを起こす指定が文書にない。マウント先どうしの `cp` は、読み出して書く操作になると見込む（未確認）。リネームは S3 Express One Zone だけが対象 | `C` |

コピー元が 5 GiB（5,368,709,120 バイト）を超えるとき、`aws s3api copy-object` と `s5cmd cp` は、単一の `CopyObject` で `InvalidRequest` になりました。`aws s3 cp` と `rclone copyto` は成功しました（6 GiB、両方向、各 1 回）。バケットからアクセスポイントへの 6 GiB では、`aws s3 cp` が `UploadPartCopy` を使い、rclone のログには 2 パートのマルチパートコピーが出ました。大きなオブジェクトを `aws s3api copy-object` か `s5cmd cp` でコピーするなら、5 GiB 以下に収まるかを先に確かめます。

## 判定に使った証拠

2026-11-24 の確認では、発行された API を、次の 3 つの証拠のうち、ツールごとに使えるものを組み合わせて確かめました。AWS CLI と rclone は 1 と 2、s5cmd はログに API 名が出ないため 2 だけで判定しました。3 は、s5cmd の 6 GiB のコピーだけで読みました。手順は、このリポジトリの実機確認の手順書（[stage3-runbook.md](../benchmarks/stage3-runbook.md)）にあります。

1. クライアントのデバッグ出力: AWS CLI は `--debug`、rclone は `-vv --dump headers`。
2. クライアントの送受信バイト数と、コピー先の中身のハッシュ: コピーの前後で `/proc/net/dev` の差を取り、ハッシュを比べる。256 MiB のオブジェクトをサーバー側でコピーすると、差はオブジェクトの大きさよりずっと小さくなります。取得とアップロードなら、差が大きさの 2 倍に近づきます。
3. CloudTrail のデータイベント: `CopyObject` と `UploadPartCopy` の `eventName` を読む。s5cmd の 6 GiB のコピーで読みました（[2026-11-30 の記録](../benchmarks/records/2026-11-30-client-tools-followup.md#s5cmd-のバケットからアクセスポイントへのコピー6-gib)）。CloudTrail のデータイベントを読むには、そのための trail を作る必要があるので、手順書では承認項目にし、スクリプトには含めていません。

成功するはずの対照として、同じオブジェクトを `aws s3api copy-object` で直接コピーし、1 つ目と 2 つ目の証拠にサーバー側コピーの形が出ることを先に確かめました。同じ確認を繰り返すときは、次のドライランで、組み立てられるコマンドを先に読めます。

```bash
benchmarks/scripts/stage3-measure.sh --dry-run --case server-side-copy
```
