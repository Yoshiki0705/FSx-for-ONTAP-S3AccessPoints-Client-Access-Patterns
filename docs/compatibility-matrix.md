# 互換性マトリクス

クライアントツールが FSx for ONTAP の S3 Access Points に対して行う操作について、一覧・取得・書き込み・削除をどこまで実行できたかを、確かめた記録と並べて確認できます。実機で確認したセルは `M` で、記録へリンクしています。確認していないセルは `C` です。マトリクスに数値はありません。`C` のセルの操作を使うなら、先に自分の環境で 1 回試してください。`M（失敗）` は、その環境でその操作が 1 回失敗した記録です。失敗は「使えない」と同じではありません。原因がサービスの仕様のこともツールの設定のこともあり、次に取る手が変わります。原因は行の出典欄に書いてあります。

`M` は、次の 1 つの構成で、各操作を 1 回ずつ実行した結果です。リージョンは ap-northeast-1、ファイルシステムは第 1 世代の `SINGLE_AZ_1`（スループットキャパシティ 128 MBps）、ボリュームは UNIX セキュリティスタイル、クライアントは Amazon Linux 2023 の EC2 です。NTFS のボリューム、Windows のファイルシステムユーザー、第 2 世代のファイルシステム、他のリージョンでは測っていません（理由: 範囲外）。日ごとの違いは、各記録の環境欄にあります。

> **読み方**: セルの先頭の記号が確認水準です。`C` は未確認（公式ドキュメントでも実機でも確かめていない）、`D` は公式ドキュメントで確認（URL と確認日）、`M` は実機で実行して結果を記録に残したもの（記録へのリンク）、`-` は対象外です。S3 Access Points 自体の上限は、このマトリクスに書かず、Playbook（FSx-for-ONTAP-Adoption-Playbook リポジトリ）の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)を参照してください。「マルチパート」の列はアップロードの記録です。バケットとボリュームの間のサーバー側コピーは、[サーバー側コピー](server-side-copy.md)にあります。

## 凡例

| 記号 | 確認水準 | セルの書き方 |
|---|---|---|
| `C` | 未確認（公式ドキュメントでも実機でも確かめていない） | `C` だけを書く。数値は書かない |
| `D` | 公式ドキュメントで確認 | `D` と公式 URL と確認日（YYYY-MM-DD）。このマトリクスのセルには、まだ使っていない |
| `M` | 実機で確認 | `M` と記録へのリンク。実機で実行し、結果（成功か失敗か）を記録に残した。成功は意味しない。失敗したセルは `M（失敗）` と書き、内容は出典欄か記録で読める |

## 取り込み・転送ツール

| ツール | 一覧 | 取得 | 書き込み | マルチパート（アップロード） | 削除 | マウント時の挙動 | 確認日 | 参照した Playbook のコミット（SHA の先頭 12 桁） | 出典 |
|---|---|---|---|---|---|---|---|---|---|
| AWS CLI 2.38.0 | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | - | 2026-11-24 | 4ab21687cc62 | [2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)（64 MiB を 8 パートで送ったと記録した。使われた転送クライアントは記録していない） |
| AWS CLI 2.43.2 | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | C | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | - | 2026-12-05 | 4ab21687cc62 | [2026-12-05 の記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)（64 MiB の送信は転送クライアントが `crt` に決まり、パート数が読めないため、マルチパートは `C`。2.38.0 との違いが版によるのかは、記録では決まらない） |
| rclone v1.76.0 | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | C | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | - | 2026-11-24 から 2026-12-21 | 4ab21687cc62 | [2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-06 の記録（`sync`）](../benchmarks/records/2026-12-06-client-tools-aggregation.md)、[2026-12-06 の記録（`force_path_style`、6 GiB のコピー）](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)、[2026-12-21 の記録（Cloud Storage からのコピー）](../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md) |
| s5cmd v2.3.0 | M [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | C | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | - | 2026-11-24 から 2026-12-06 | 4ab21687cc62 | [2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-06 の記録（5,000 ファイルの取り込みと一覧）](../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| AWS Transfer Family（マネージドサービス。版の概念なし） | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | C | M [記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) | - | 2026-12-05 から 2026-12-06 | 4ab21687cc62 | [2026-12-05 の記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)、[2026-12-06 の記録（5.5 GiB のアップロード）](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)。SFTP の測定範囲は、Playbook（FSx-for-ONTAP-Adoption-Playbook）の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)にもある |
| File Mover Express 1.2.0 | C | M [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | M（失敗: `InvalidStorageClass`） [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | M（失敗: `InvalidStorageClass`） [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | C | - | 2026-12-06 | 4ab21687cc62 | [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)（アップロードは、設定のストレージクラスを 3 通りに変えても `InvalidStorageClass` で失敗。ダウンロードは成功） |

AWS Transfer Family のマルチパートが `C` なのは、SFTP の裏でサービスが発行した API を CloudTrail で読んでいないためです。

## ストリーミング・マウントツール

| ツール | 一覧 | 取得 | 書き込み | マルチパート（アップロード） | 削除 | マウント時の挙動 | 確認日 | 参照した Playbook のコミット（SHA の先頭 12 桁） | 出典 |
|---|---|---|---|---|---|---|---|---|---|
| Mountpoint for Amazon S3 1.25.0 | M [記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) | M [記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) | M [記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) | M [記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) | M [記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) | M [記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) | 2026-12-06 | 4ab21687cc62 | [2026-12-06 の記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)（マルチパートは、記録の追記（2026-12-24）の API の一覧に、1 MiB の新規ファイルの書き込みが `CreateMultipartUpload`、`UploadPart`、`CompleteMultipartUpload` で送られたとある。同じ一覧の `PutObject` 1 回は名前の変更の要求（HTTP 501）で、書き込みには使われていない。1.24.0 の結果は次の行） |
| Mountpoint for Amazon S3 1.24.0 | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | M [記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) | 2026-11-24 | 4ab21687cc62 | [2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md) |
| rclone mount（rclone v1.76.0） | C | M [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | M [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | C | M [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | M [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md) | 2026-12-06 | 4ab21687cc62 | [記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)（記録の表に一覧の結果の行がないため、一覧は `C`） |
| LucidLink Connect（版は未確認） | C | C | C | C | C | C | - | - | - |
| LucidLink のファイルスペース（利用者のストレージに置く形。版は未確認） | C | C | C | C | C | C | - | - | - |

## ツールが使う S3 操作と対応表の照合

2 列目は、AWS の対応表（[Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)、2026-11-24 に閲覧し、2026-12-24 に、この表の操作の対応と未対応の分類が変わっていないことを確かめた）の記載です。ツールの列は、そのツールがその操作を発行したかどうかです。ログで発行を確かめたか、その API を指すコマンド（`s3api` など）を実行して成功か失敗を読んだセルが `M`、どちらもないセルが `C` です。この表の `M` は、操作が成功したことを意味しません（例: AWS CLI の条件付き書き込みの `M` は、`aws s3 cp --no-overwrite` が `If-None-Match` を送り、アクセスポイントが `NotImplemented` を返したことを示します）。文書から読み取れた範囲は [ツールの事実確認](tool-facts.md) にあります。AWS CLI の列は 2.38.0 の結果を基にしています。2.43.2 を測ったのは一部の操作で、条件付き書き込みは両方の版で測りました。

| S3 操作 | AWS の対応表 | AWS CLI | s5cmd | rclone | Mountpoint for Amazon S3 |
|---|---|---|---|---|---|
| ListObjectsV2 | 対応 | M | C | C | M |
| GetObject と HeadObject | 対応 | M | C | C | M |
| PutObject | 対応 | M | C | M | M（1.25.0 のデバッグログに `PutObject` と出た 1 回は名前の変更の要求。書き込みには使われなかった） |
| マルチパート（CreateMultipartUpload、UploadPart、CompleteMultipartUpload） | 対応 | M | C | C | M |
| ListMultipartUploads と AbortMultipartUpload | 対応 | M | C | C | C |
| CopyObject（同一リージョン） | 対応 | M | M（6 GiB のみ。失敗） | M | C |
| UploadPartCopy（同一リージョン） | 対応 | M | C | M | C |
| DeleteObject と DeleteObjects | 対応 | C | C | C | M |
| GetObjectTagging | 対応 | M | C | C | C |
| PutObjectTagging | 対応 | C | C | C | C |
| HeadBucket と GetBucketLocation | 対応 | C | C | C | C |
| 条件付き書き込み（`If-None-Match`、`If-Match`） | 未対応 | M（失敗） | C | C | C |
| ListObjectVersions | 未対応 | C | C | C | C |

> **照合の読み方**
>
> - 原則: 「AWS の対応表」が未対応の操作をツールが発行すると、その操作は失敗するはずです。ただし、未対応の操作が必ず失敗するとは限りません。
> - `aws s3 cp --no-overwrite`: どの方式で上書きを防ぐかは、AWS CLI の文書に書かれていません。実機のアクセスポイントでは、2.38.0（2026-11-24）と 2.43.2（2026-12-05）のどちらも、デバッグログに `If-None-Match` を送る要求が出て、アクセスポイントが `NotImplemented` で拒否しました（2.43.2 のファイルは 1 MiB。2.38.0 のファイルの大きさは記録していません）。
> - 8 MiB を超えるファイル: 実機で 20 MiB の `--no-overwrite` を測ると、`UploadPart` は成功し、`CompleteMultipartUpload` が `NotImplemented` で失敗しました（AWS CLI 2.38.0、転送クライアントは `crt`、1 回、[記録](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。AWS に接続しない確認でも、この Mac の AWS CLI 2.38.3 が 20 MiB のアップロードで `If-None-Match: *` を CompleteMultipartUpload にだけ付けたことを確認しています（[記録](../benchmarks/records/2026-12-24-client-request-check.md)）。
> - ListObjectVersions: 対応表が未対応とするもう 1 つの行です。どのツールでも発行を確かめていません。別のリポジトリ（[fsxn-lakehouse-integrations の互換性マトリクス](https://github.com/Yoshiki0705/FSx-for-ONTAP-Lakehouse-Integrations/blob/f40466007701876965e6a7b9edc1387f6f5bf675/docs/en/compatibility-matrix.md)、英語）は、AWS の文書が未対応と書くのに、エラーにならず `VersionId` が `null` の結果を返した操作として載せています。このリポジトリでは再現していません。Playbook の制約ノートは未対応と書きます。<!-- spoke-checked: size-boundary -->

> **実測で埋めたセル**: `M` のセルの多くは、ツールがその操作を発行したことを、ツールのデバッグログで確かめた結果です（[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)）。例外と、`C` が残る理由は、ツールごとに次のとおりです。
>
> - s5cmd: ログに API 名が出ないため、`C` のセルが残っています。6 GiB のコピーだけは、CloudTrail で `CopyObject` が 1 回出たことを確かめました。コピー元が 5 GiB を超えるため、`InvalidRequest` で失敗しています（[2026-11-30 の記録](../benchmarks/records/2026-11-30-client-tools-followup.md#s5cmd-のバケットからアクセスポイントへのコピー6-gib)）。5 GiB の境界は、Playbook（FSx-for-ONTAP-Adoption-Playbook）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にもあります。
> - rclone の `UploadPartCopy`: 6 GiB のコピーのログに、`partNumber` と `uploadId` を持つ要求が 2 つ出たことで確かめました（[2026-12-06 の記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。
> - rclone のマルチパートの行: `C` のままです。6 GiB のサーバー側コピーのログで、CreateMultipartUpload（`POST ?uploads=`）と UploadPartCopy は読みました（[2026-12-06 の記録の追記](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。しかし、CompleteMultipartUpload を読んだ記録も、アップロードをマルチパートで行った実機の記録もありません（64 MiB は単一の PutObject。[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)）。
> - AWS CLI の `ListMultipartUploads` と `AbortMultipartUpload`: 片付けのスクリプトで一覧と中止を実行し、成功を読みました（[2026-12-21 の記録](../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md)）。
> - AWS CLI の `GetObjectTagging` と `PutObjectTagging`: `GetObjectTagging` は、`aws s3 cp`（既定）のコピーのログに出ました。`PutObjectTagging` は同じログに出ていないため `C` です（[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md#サーバー側コピーの結果)）。
> - AWS CLI の `DeleteObject`: `aws s3 rm` が成功しました（上の表の `M`）。しかし、発行をログで確かめた記録がないため、この表では `C` です。
> - `CopyObject` と `UploadPartCopy` の `M`: バケットからアクセスポイントへのコピーの結果です。アクセスポイントをコピー元にする向きは、2026-11-27 に成功しましたが、2027-01-01 の再実行では AWS CLI で `AccessDenied` でした（各 1 回。[記録](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)）。
> - Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)は、5 GiB と 50 GiB の境界を扱います。rclone と Mountpoint が発行する API の記録は扱いません。<!-- spoke-checked: size-boundary -->

## 更新の手順

1. 確認した操作のセルを `C` から `D` または `M` に変え、確認日と参照した Playbook のコミット（SHA の先頭 12 桁）を同じ行に書く。
2. `make drift` の `check_matrix` を通す。
3. Playbook の参照するコミットを更新したときは、影響を受けた行を要再確認として扱い、再確認する（[docs/reference-pins.md](reference-pins.md) では `stale` と呼ぶ）。
