# 2026-12-21 ほかのクラウドからの rclone のコピーと、完了していないアップロードの片付け

🌐 **言語**: **日本語** | [English](2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md)

> **区分**: サンプル測定です。1 構成で各操作を 1 回ずつ実行し、成否、件数、中身のハッシュの一致だけを記録しました。性能の数値は記録していません。ID、アカウント ID、アクセスポイントのエイリアス、IP アドレスは伏せています。

AWS が公開している rclone の移行ガイドは、Google Drive、Dropbox、Azure Blob から S3 のバケットへ移す手順です。移行先を FSx for ONTAP のボリュームにした場合を確かめました。また、アクセスポイントは S3 Lifecycle に対応しないので、完了していないマルチパートアップロードを片付けるスクリプト（[abort-incomplete-uploads.sh](../../patterns/ingest/aws-cli/abort-incomplete-uploads.sh)）を書き、実機で動かしました。

## 環境欄

| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261221-v6 |
| 測定日 | 2026-12-21（UTC 10:37〜10:38 に各操作。作成から撤去まで約 1 時間） |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 既存の検証用ファイルシステム（第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、SSD 1,024 GiB）。この検証のためだけに 40 GiB の UNIX セキュリティスタイルのボリュームを作り、撤去で削除 |
| ONTAP バージョン | 今回は読んでいない（ONTAP REST は呼んでいない） |
| S3 Access Points の設定 | 1 つ。ファイルシステムユーザーは UNIX の `root`、ネットワーク起点は VPC、アクセスポイントのポリシーなし |
| クライアント | EC2 t3.large、Amazon Linux 2023、ファイルシステムと同じサブネット。同じボリュームを NFS v4.1 でマウントして結果を確かめた |
| ツールと版 | rclone 1.76.0、AWS CLI 2.38.0（AMI に同梱） |
| 移行元 | Google Cloud Storage の公開バケット `cloud-samples-data` の `storage/` 以下（7 ファイル、637 バイト）。rclone の `anonymous = true` で、アカウントなしで読んだ |
| 繰り返し回数と集計 | 各操作 1 回。集計なし |
| 測定区分 | サンプル測定 |
| 後片付け | ボリューム、アクセスポイント、EC2、IAM ロールとインスタンスプロファイル、比較用バケットを削除し、describe で読み戻した |

## Google Cloud Storage からアクセスポイントへの直接のコピー

rclone の設定は、環境変数で 2 つのリモートを定義しました。`gcs`（`type = google cloud storage`、`anonymous = true`）と、`ap`（`type = s3`、`provider = AWS`、`env_auth = true`、`region = ap-northeast-1`）です。

| 操作 | 結果 |
|---|---|
| 対照: `rclone copy gcs:cloud-samples-data/storage ap:<比較用バケット>/gcs-import/storage` | 成功。7 ファイル、637 バイト |
| `rclone copy gcs:cloud-samples-data/storage ap:<エイリアス>/gcs-import/storage` | 成功。`Copied (new)` が 7 件、エラーなし |
| NFS でマウントして各ファイルの md5 を求め、`rclone md5sum gcs:...`（Cloud Storage が返す md5）と比べる | 7 ファイルすべて一致 |
| 同じ向きで `rclone sync` をもう一度 | 成功。`There was nothing to transfer`、コピーと削除は 0 件 |

コピーしたディレクトリは、NFS から見て所有者が `root:daemon`、モードが 777 でした。データは Cloud Storage からクライアントを通ってアクセスポイントへ送られ、S3 のバケットは経由していません。移行元は 7 ファイルと小さく、件数の多い移行や大きなファイルの移行は測っていません（理由: 範囲外。成否の確認が目的）。

## 完了していないアップロードの片付け

アクセスポイントは Object Lifecycle に対応しません（[Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)、2026-12-21 に閲覧）。バケットなら、Lifecycle の `AbortIncompleteMultipartUpload` で、完了していないアップロードを自動で中止できます（[S3 のユーザーガイド](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html)）。同じ表は、`ListMultipartUploads` と `AbortMultipartUpload` を対応としています。スクリプトは、この 2 つの操作で、指定した時間より前に始まったアップロードを一覧し、`--apply` を付けたときだけ中止します。

各アップロードは、`create-multipart-upload` のあとに 5 MiB のパートを 1 つ送り、完了させずに残しました。

| 操作 | 結果 |
|---|---|
| 対照: 比較用バケットに 1 つ作り、`--older-than-hours 0 --apply` | 1 件を中止。終了コード 0。そのあとの一覧は 0 件 |
| アクセスポイントに 2 つ作り、`list-multipart-uploads` | 2 件 |
| NFS で、キーのプレフィックスのディレクトリを見る | ディレクトリはなかった |
| `--older-than-hours 24`（一覧だけ） | 0 件。始まったばかりのアップロードは選ばれなかった |
| `--older-than-hours 0`（一覧だけ） | 2 件を `would-abort` と表示。そのあとの一覧は 2 件のまま |
| `--older-than-hours 0 --apply` | 2 件を中止。終了コード 0 |
| 中止のあとの `list-multipart-uploads` | 0 件 |

中止のあとに領域がいつ戻るかは、測っていません（理由: 技術的に難しい。[2026-12-06 の記録](2026-12-06-unmeasured-items-recheck.md#完了していないパートの領域が戻る時期)のとおり、共有のファイルシステムで使用量が他の書き込みで大きく動くため）。定期的に実行する仕組み（EventBridge のスケジュールなど）は作っていません（理由: 範囲外）。

## 後片付けの結果

EC2 は `terminated`、ボリュームは `VolumeNotFound`、アクセスポイントは見つからず、IAM ロールとインスタンスプロファイルは `NoSuchEntity`、比較用バケットは 404 でした。タグの検索に残ったのは、終了した EC2 の 1 件だけです。

## 参照

- [Migrate data from Google Drive to Amazon S3 using Rclone](https://aws.amazon.com/blogs/storage/migrate-data-from-google-drive-to-amazon-s3-using-rclone/)
- [rclone の Google Cloud Storage バックエンド](https://rclone.org/googlecloudstorage/)
- [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)
- [Configuring a bucket lifecycle configuration to delete incomplete multipart uploads](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html)
