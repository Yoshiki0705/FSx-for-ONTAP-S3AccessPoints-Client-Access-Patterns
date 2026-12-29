# 2026-11-24 クライアントツールの実機確認（段階 3）

🌐 **言語**: **日本語** | [English](2026-11-24-client-tools-stage3.en.md)

> **区分**: サンプル測定です。1 構成で各操作を 1 回ずつ実行し、成否と中身のハッシュの一致だけを記録しました。性能の数値は記録していません。ID、アカウント ID、アクセスポイントのエイリアスは伏せています。

## 環境欄

| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261124-1500 |
| 測定日 | 2026-11-24 15:03〜15:12（日本時間） |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 既存の検証用ファイルシステム（第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、SSD 1,024 GiB）。この検証のためだけに 20 GiB の UNIX セキュリティスタイルのボリュームを作り、撤去で削除 |
| ONTAP バージョン | 9.19.1P4（2026-11-27 に同じファイルシステムで取得。[追加確認の記録](2026-11-27-client-tools-additional.md)） |
| S3 Access Points の設定 | ネットワーク起点は VPC。ファイルシステムユーザーは UNIX の `root`。アクセスポイントのポリシーは付けない（同一アカウントの IAM ロールで許可） |
| クライアント | EC2 c6in.xlarge、Amazon Linux 2023（カーネル 6.18）。ファイルシステムと同じサブネット。S3 にはゲートウェイ型の VPC エンドポイント経由で接続 |
| ツールと版 | AWS CLI 2.38.0（AMI に同梱）、s5cmd 2.3.0、rclone 1.76.0、Mountpoint for Amazon S3 1.24.0（`dnf` で導入） |
| オブジェクトサイズ | 1 MiB、64 MiB、256 MiB（乱数） |
| 並列度 | 各ツールの既定 |
| 繰り返し回数と集計 | 各操作 1 回。集計なし |
| 測定区分 | サンプル測定 |
| 結果 | 下の各表。成否、エラー、ハッシュの一致。サーバー側コピーはクライアントの送受信バイト数も記録 |
| rclone の設定 | `[ap]`: `type = s3`、`provider = AWS`、`env_auth = true`、`region = ap-northeast-1`、`force_path_style = false`、`no_check_bucket = true`（`stage3-measure.sh` が書く内容） |
| 再現手順 | [段階 3 の手順書](../stage3-runbook.md)。`stage3-setup.sh`、`stage3-measure.sh --case <ケース>`、`stage3-export-evidence.sh`、`stage3-teardown.sh` |
| 後片付け | 作った 5 種類（バケット、ボリューム、アクセスポイント、IAM ロールとインスタンスプロファイル、EC2）をすべて削除し、describe で読み戻した。[後片付けの結果](#後片付けの結果)を参照 |

## 対照の結果

同じ回に、S3 汎用バケットでも同じ操作を行いました。汎用バケットの対照があるのはこの 2026-11-24 の確認だけで、[2026-11-27 の記録](2026-11-27-client-tools-additional.md)には対照の列がありません。

| 操作 | 汎用バケット | アクセスポイント（エイリアス） | アクセスポイント（ARN） |
|---|---|---|---|
| `aws s3api list-objects-v2` | 成功 | 成功 | 成功 |
| `put-object`（1 MiB）、`head-object`、`get-object` | - | 成功。ハッシュ一致。`StorageClass` は `FSX_ONTAP`、暗号化は `aws:fsx` | - |

## ツールごとの結果

| ツール | 操作 | 汎用バケット | アクセスポイント |
|---|---|---|---|
| AWS CLI | `aws s3 ls`、`cp`（1 MiB と 64 MiB）、`sync`、`rm`（エイリアスと ARN の両方） | 成功 | 成功。64 MiB はハッシュ一致。64 MiB はマルチパート（8 パート）で送られた |
| AWS CLI | `aws s3 cp --no-overwrite` | 成功 | 失敗。`NotImplemented`（A header you provided implies functionality that is not implemented）。`--debug` で `If-None-Match: *` を送っていた |
| s5cmd | `cp`（1 MiB と 64 MiB）、取得、`rm`（ワイルドカード） | 成功 | 成功。64 MiB はハッシュ一致。`--endpoint-url` なしでエイリアスを受け付けた |
| s5cmd | 空のプレフィックスの `ls` | 終了コード 1（no object found） | 終了コード 1（同じ） |
| rclone | `lsf`、`copyto`、取得、`delete`（`force_path_style = false`） | 成功 | 成功。64 MiB はハッシュ一致（単一の `PutObject`） |
| rclone | `check` | 1 matching files | 0 differences。ただし 1 hashes could not be checked（意味は [2026-11-30 の記録](2026-11-30-client-tools-followup.md#rclone-の-check-の結果)） |
| Mountpoint for Amazon S3 | エイリアスでのマウント、ARN でのマウント | 成功 | 成功 |
| Mountpoint for Amazon S3 | 既定のフラグ: 新規書き込み、読み出し | 成功 | 成功 |
| Mountpoint for Amazon S3 | 既定のフラグ: 上書き、追記、削除 | Operation not permitted | Operation not permitted（同じ） |
| Mountpoint for Amazon S3 | `--allow-overwrite --allow-delete`: 上書き、削除 | 成功 | 成功 |
| Mountpoint for Amazon S3 | リネーム | Function not implemented | Function not implemented（同じ） |
| Mountpoint for Amazon S3 | `mkdir` と、その下への書き込み | 成功 | 成功 |

Mountpoint のデバッグログには、アクセスポイントに対して `ListObjectsV2`、`HeadObject`、`GetObject`、`PutObject`、`CreateMultipartUpload`、`UploadPart`、`CompleteMultipartUpload`、`DeleteObject` が出ていました。汎用バケットのマウントでも、同じ種類の API が出ていました。

## サーバー側コピーの結果

256 MiB のオブジェクトを、汎用バケットからアクセスポイントのエイリアスへコピーしました。送受信バイト数は、コピーの前後のクライアントのネットワークインターフェイスの差です（256 MiB = 268,435,456 バイト）。

| コピーの方法 | 発行された API（ログから） | 送受信バイト数 | 中身のハッシュ |
|---|---|---|---|
| `aws s3api copy-object` | `CopyObject` | 26,740 | 一致 |
| `aws s3 cp`（既定） | `HeadObject`、`GetObjectTagging`、`CreateMultipartUpload`、`UploadPartCopy` 32 回、`CompleteMultipartUpload` | 236,963 | 一致 |
| `aws s3 cp --copy-props none` | `HeadObject`、`CreateMultipartUpload`、`UploadPartCopy` 32 回、`CompleteMultipartUpload` | 232,721 | 一致 |
| `s5cmd cp` | ログに API 名が出ない | 27,340 | 一致 |
| `rclone copyto`（既定） | `CopyObject`。`X-Amz-Storage-Class: STANDARD` を付けて送り、`InvalidStorageClass` で 3 回失敗 | 82,198 | コピー先なし |
| `rclone copyto --s3-storage-class FSX_ONTAP` | `CopyObject`（`X-Amz-Storage-Class: FSX_ONTAP`） | 66,991 | 一致 |
| 参照: `aws s3 cp` で取得して標準入力からアップロード | 取得とアップロード | 551,933,428 | 一致 |

送受信バイト数がオブジェクトの大きさの 0.1% 未満のものは、データがクライアントのネットワークを通っていないと判断しました（256 MiB は最大 236,963 バイト、6 GiB は最大 3,358,458 バイト。後者は[追加確認の記録](2026-11-27-client-tools-additional.md)）。0.1% は、この記録で置いた基準です。この判断の根拠は、クライアントのネットワークインターフェイスの差だけです。AWS のサービスの中でデータがどの経路を通るかは、クライアントからは見えないので、観測していません。取得とアップロードの参照は、256 MiB ではオブジェクトの大きさの約 2 倍でした。6 GiB の参照は [2026-11-30 の記録](2026-11-30-client-tools-followup.md#6-gib-の取得とアップロードを重ねる参照)にあります（約 2.06 倍）。s5cmd はログに API 名が出ないため、この記録ではバイト数とハッシュだけで判定しました。CloudTrail のデータイベントは使っていません。6 GiB の s5cmd が `CopyObject` を発行したことは、[2026-11-30 の記録](2026-11-30-client-tools-followup.md#s5cmd-のバケットからアクセスポイントへのコピー6-gib)で CloudTrail から確かめました。

## 後片付けの結果

撤去の前に、クライアントのログ、ハッシュ、送受信バイト数、各リソースの describe の出力を、非公開の退避先に移しました（108 ファイル）。実値を伏せた結果の表（ハッシュ、送受信バイト数、各操作の終了コード、ツールの版、撤去の読み戻し）は [20261124-1500/](20261124-1500/) にあります。撤去は 15:12〜15:15（日本時間）で、各リソースを describe で読み戻しました。

| リソース | 読み戻し |
|---|---|
| S3 Access Points | `NotFound` |
| 検証専用のボリューム | `VolumeNotFound` |
| EC2 | `terminated`。付いていた EBS は 0 件 |
| IAM ロール、インスタンスプロファイル | `NoSuchEntity` |
| S3 バケット | 404 |

タグ（`Project=client-access-patterns`）の検索では、終了済みの EC2 が 1 件だけ残って見えました。終了したインスタンスは、しばらくタグ検索に残ります。動作中または停止中のインスタンスは 0 件でした。

## 追記（2026-12-24）: 生ログからの追記

上の本文に載っていなかった行を、公開済みの終了コードの表（[20261124-1500/probes.tsv](20261124-1500/probes.tsv)）から足します。本文の測定結果は変えていません。

| 項目 | 条件 | 確かめた内容 |
|---|---|---|
| `--allow-overwrite --allow-delete` 付きのマウントの `mkdir` | Mountpoint 1.24.0。バケットのマウント（`mp-bucket-rw-mkdir`）とアクセスポイントのマウント（`mp-ap-rw-mkdir`）で各 1 回 | どちらも終了コード 1。「ツールごとの結果」の表の `mkdir` の行（既定のフラグ、成功）には載っていない。同じ回の同じフラグのマウントでは、上書きと削除が終了コード 0、名前の変更と追記が終了コード 1 |
| 失敗の原因 | 同上 | 1.24.0 のエラーメッセージを読めるログを 2026-12-24 時点で見つけられなかったため、この回の原因は確かめていない。同じ手順を 2026-12-06 に 1.25.0 で実行した記録（[追記](2026-12-06-unmeasured-items-recheck.md)）では、同名のプレフィックスが既にあるため `File exists` で失敗した |

- 本文の `mkdir` の成功は既定のフラグのマウントの結果で、上の失敗は `--allow-overwrite --allow-delete` 付きのマウントの結果です。「1.24.0 では成功し、1.25.0 で失敗した」とは読めません。2 つの版とも、既定のフラグで成功し、フラグ付きで失敗しました（終了コードの比較は、上の 2026-12-06 の記録の追記）。
