# ツールの事実確認

🌐 **言語**: **日本語** | [English](tool-facts.en.md)

> **確認日と確認水準**: 公式の文書を読んだ確認日は 2026-11-24（日本時間）です。最新版の再確認は 2026-12-04 と 2026-12-24 です。表の `D` は公式ドキュメントまたは公式リポジトリの文書を開いて読んだ範囲、`C` は未確認、つまり文書に記載がなく、実機でも確かめていない項目です。実機で確かめた項目は、記録（[2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-11-27](../benchmarks/records/2026-11-27-client-tools-additional.md)）と、各行にリンクした記録にあります。

AWS CLI、s5cmd、rclone、Mountpoint for Amazon S3 の 4 つについて、最新の版、使う S3 API、S3 Access Points の指定方法を、公式の文書から確認し、実機で確かめた結果と並べた表です。S3 Access Points 側の対応 API と上限は、[互換性マトリクスの照合](compatibility-matrix.md#ツールが使う-s3-操作と対応表の照合)と Playbook の制約ノートにあります。ここには複製しません。

実機で確かめた結果は、ap-northeast-1 の 1 つの構成（第 1 世代の `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、UNIX セキュリティスタイルのボリューム、クライアントは Amazon Linux 2023 の EC2）で、各操作を 1 回ずつ実行したものです。NTFS のボリューム、第 2 世代のファイルシステム、他のリージョンでは測っていません（理由: 範囲外）。2026-12-24 の確認だけは、AWS に接続せず、手元の Mac で行いました。

## 確認した範囲

- 対象は、実機で確かめた 4 つ（AWS CLI、s5cmd、rclone、Mountpoint for Amazon S3）です。AWS Transfer Family は、文書で事実を確認したあと、2026-12-05 に SFTP の操作を実機で確かめました（[記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）。File Mover Express は、2026-12-06 に 1.2.0 を実機で測りました（[記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)）。LucidLink の 2 製品は、実機で測らず、手動チェックリストに載せる事実だけを確認しました（理由: 予算。試すには LucidLink との契約が要ります）。
- 検索結果の抜粋は出典にしていません。表に載せた URL は、本文を開いて読んだものです。
- 版は、確認日時点で公式リポジトリが最新として示すものです。実機の確認で使った版は、実行時に `--version` で記録しています。

## 最新の版と指定方法

2026-12-24 時点の最新の版は、AWS CLI が 2.44.8、rclone が v1.76.1、Mountpoint が v1.26.0 で、s5cmd は v2.3.0 のままです。次の表の「版」の列は、2026-12-04 時点の最新の版で、2026-12-24 時点の版ではありません。実機で測った版は、表の下にあります。

| ツール | 2026-12-04 時点の最新の版 | 通常の S3 操作での入口 | S3 Access Points の指定方法 | 出典 |
|---|---|---|---|---|
| AWS CLI v2 | 2.43.2（GitHub のタグ。コミット日 2026-12-02 UTC。2026-11-24 の確認時は 2.42.2）。 | `aws s3`（`cp`、`sync`、`ls`、`rm`）と `aws s3api` | ARN とエイリアスの形式は AWS の文書にある（`D`、S2）。FSx for ONTAP のエイリアスの形は `<名前>-<メタデータ>-ext-s3alias`。`aws s3` では、`s3://arn:aws:s3:<リージョン>:<アカウント>:accesspoint/<名前>/<キー>` の形の ARN でも、バケット名の位置に書いたエイリアスでも動いた（2026-11-24、各 1 回。[記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)） | S2、S6、S8 |
| s5cmd | v2.3.0（2024-12-16 のリリース。GitHub が示す最新） | `s5cmd cp`、`ls`、`sync`、`rm` | README にアクセスポイントの記載なし（`C`）。`--endpoint-url` を付けず、エイリアスをバケット名の位置に書くと受け付けた（2026-11-24、1 回。[記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)）。`--endpoint-url` は付けない（下の注 1） | S2、S9、S10 |
| rclone | v1.76.0（2026-11-06） | `rclone copy`、`ls`、`sync`、`mount` | 文書に記載なし（`C`）。`provider = AWS` なら、`force_path_style` の値にかかわらず仮想ホスト形式（`D`、S11。実機でも同じ。下の注 2） | S2、S11、S12 |
| Mountpoint for Amazon S3 | 1.25.0（2026-11-12） | `mount-s3 <バケット名またはアクセスポイント> <マウント先>` | S3 汎用バケットのアクセスポイントは ARN またはエイリアスで、ディレクトリバケットのアクセスポイントはアクセスポイントの名前で指定できると記載（`D`）。FSx for ONTAP のアクセスポイントは、エイリアスと ARN でマウントできた（2026-11-24、各 1 回） | S13、S15、S16 |

表のセルから移した詳細です。

1. s5cmd: README は、`--endpoint-url` を指定するとパススタイルに戻ると書き（`D`）、S3 Access Points は仮想ホスト形式だけを受け付ける（`D`、S2）ので、`--endpoint-url` は付けません。2026-12-24 に、AWS に接続せず手元で立てた S3 エンドポイントへ送る要求のヘッダーで、`--endpoint-url` を付けると s5cmd がパススタイルの要求を送ることを確かめました（その応答は、アクセスポイントの応答ではありません。[記録](../benchmarks/records/2026-12-24-client-request-check.md)）。測ったのは、ゲートウェイエンドポイント経由の S3 で `--endpoint-url` を付けない指定だけです。プライベート DNS を有効にしないインターフェイスエンドポイントで s5cmd を使えるかは、測っていません（理由: 範囲外）。
2. rclone: `force_path_style` の既定は `true` ですが、`provider = AWS` のときは rclone が仮想ホスト形式にします（rclone 1.76.0 のソースも同じ）。`true` を明示しても、`lsf`、`copyto`、`sync`、`check --size-only`、`lsl`、`moveto`、`delete` が成功しました（[2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md#force_path_style--true-での動作)、[2026-12-06](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md#rclone-の-force_path_style--true-での他の操作)、各 1 回）。実機のアクセスポイントでも、`true` と `false` のどちらでも Host ヘッダーは仮想ホスト形式でした。2026-12-24 には、手元の S3 エンドポイントへ送る要求のヘッダーで、`provider = AWS` なら値を変えても形式が変わらないことも確かめました（その応答は、アクセスポイントの応答ではありません。[記録](../benchmarks/records/2026-12-24-client-request-check.md)）。

実機のアクセスポイントで測った版は、ツールごとに次のとおりです。

- AWS CLI: 2.38.0（AMI に同梱。2026-11-24）と 2.43.2（2026-12-05。一部の操作だけ。[記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）。
- s5cmd: 2.3.0。
- rclone: 1.76.0。
- Mountpoint: 1.24.0（2026-11-24）と 1.25.0（2026-12-06）。1.25.0 では 20 項目（既定のフラグで 10 項目、`--allow-overwrite --allow-delete` を付けて 10 項目）を、バケットのマウントとアクセスポイントのマウントの両方で実行し、成否が 20 項目とも一致しました（[記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md#mountpoint-1250)）。`mp-` で始まる名前の 42 件の測定コマンド（1.24.0 側は[終了コードの表](../benchmarks/records/20261124-1500/probes.tsv)）で 1.25.0 と 1.24.0 を比べると、終了コードは 42 件とも同じでした（同じ記録の追記）。

2026-12-24 の要求の確認は、AWS に接続せず、rclone 1.76.1、AWS CLI 2.38.3（2.38.0 より新しく 2.43.2 より古い版）、s5cmd v2.3.0 で行いました（[記録](../benchmarks/records/2026-12-24-client-request-check.md)）。

2026-12-04 に最新版を再確認しました。AWS CLI は 2.42.2 から 2.43.2 に進みました。この間の変更履歴（[CHANGELOG](https://github.com/aws/aws-cli/blob/v2/CHANGELOG.rst)）には、`aws s3` コマンドと s3transfer に関する項目はなく、S3 の API の追加（`GetPart`、2.42.6）だけがあります。このリポジトリで測った操作には含まれません。2026-12-04 時点では、s5cmd、rclone、Mountpoint の最新版は、2026-11-24 から変わっていませんでした。

2026-12-24 に、公式のリリースページ（S8、S10、S15、S21）を開いて、より新しい版を確かめました。AWS CLI は 2.44.8（GitHub のタグの日付が 2026-12-23）、rclone は v1.76.1（2026-12-09）、Mountpoint は v1.26.0（2026-12-10）が出ています。s5cmd は、v2.3.0（2024-12-16）が最新のままです。AWS CLI 2.44.8、rclone 1.76.1、Mountpoint 1.26.0 は、実機のアクセスポイントでは測っていません（理由: 範囲外。この文書の実機の測定は、2026-12-06 までの版で行いました）。この文書の表は、測った版の結果で、これらの版の挙動を示しません。

## 使う S3 API の確認状況

ツールごとに、文書から確認できたことと、実機で確かめたことを分けて書きます。`D` は文書で確認した項目、`C` は未確認の項目です。実機で確かめたことは、記録に書いた版と条件での、各 1 回の結果です。AWS に接続しない 2026-12-24 の確認は、クライアントが送る要求だけを示し、アクセスポイントの応答は示しません。

### AWS CLI

文書から確認できたこと:

- S3 から S3 へのコピーは `--copy-props` が効き、マルチパートのコピーでは既定で `HeadObject`、`GetObjectTagging`、`PutObjectTagging` を追加で呼びうる（`D`、S6）。
- `--copy-props none` で追加の呼び出しを避けられる（`D`、S6）。
- `preferred_transfer_client` が `auto` のとき、S3 から S3 へのコピーは CRT 転送クライアントを使わない（`D`、S7）。S3 から S3 以外の転送が `crt` に決まる条件は、AWS CLI の版の間で変わりうる（`D`、S7）。
- `multipart_threshold` の既定は 8MB で、ファイルがしきい値に達するとマルチパートに切り替わる（`D`、S7）。

実機のアクセスポイントで確かめたこと:

- 256 MiB のコピーでは、`aws s3 cp` が `CopyObject` ではなく `UploadPartCopy` を 32 回発行し、`aws s3api copy-object` は `CopyObject` を発行した（[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md#サーバー側コピーの結果)、各 1 回）。
- `--copy-props none` を付けると `GetObjectTagging` の呼び出しがなくなり、`HeadObject` は残った（同じ記録）。
- ローカルからアクセスポイントへの `aws s3 cp --no-overwrite` は、2.38.0 と 2.43.2 のどちらも（各 1 回）、`If-None-Match: *` を送り、`NotImplemented` で失敗した。2.43.2 のファイルは 1 MiB で、PutObject の要求だった。2.38.0 のファイルの大きさは記録していない。
- 64 MiB のアップロードは、2.38.0 では 8 パートで送ったと記録した（転送クライアントは記録していない）。2.43.2 では転送クライアントが `crt` に決まり、パート数が読めない。この違いが版によるのかは、記録では決まらない（[2026-12-05 の記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)の追記）。

AWS に接続しない確認（この Mac の AWS CLI 2.38.3、各 1 回。[記録](../benchmarks/records/2026-12-24-client-request-check.md)）:

- 20 MiB のアップロードでは、`--no-overwrite` の `If-None-Match: *` が CompleteMultipartUpload にだけ付き、パートは先にすべて送られた。転送クライアントは記録していない。実機のアクセスポイントがこの Complete を拒否するか、拒否したときに未完了のアップロードが残るかは測っていません（理由: 範囲外）。
- 転送クライアントを指定せずに測ると、8 MiB（8,388,608 バイト）ちょうどまでが単一の PutObject、9 MiB（9,437,184 バイト）がマルチパートだった。文書の「しきい値に達するとマルチパート」とは、境界の読み方が同じ向きではない。版や転送クライアントによる違いは測っていません（理由: 範囲外）。<!-- spoke-checked: size-boundary -->
- `aws s3 cp` は `--storage-class FSX_ONTAP` を受け付けず、要求を送る前に CLI の検証で失敗する。`aws s3api` は受け付ける。

### s5cmd

文書から確認できたこと:

- S3 から S3 へのコピーはサーバー側で行う（`D`、S9）。
- README は、「5GB」を超えるオブジェクトのコピーを未対応と書く（`D`、S9。実測の上限は 5 GiB = 5,368,709,120 バイト）。
- ワイルドカードを含む指定では、最初のワイルドカードまでの接頭辞で、一覧の要求を送る（`D`、S9）。
- `--use-list-objects-v1` で V1 の一覧 API に切り替わる（`D`、S9）。既定の版は README に明記がない。

実機のアクセスポイントで確かめたこと:

- 256 MiB のコピーは、ログに API 名が出ない。
- 6 GiB のコピーは、CloudTrail で `CopyObject` が 1 回出て、`InvalidRequest` で失敗した。5 GiB の境界は、Playbook（FSx-for-ONTAP-Adoption-Playbook）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にもある（[2026-11-30 の記録](../benchmarks/records/2026-11-30-client-tools-followup.md#s5cmd-のバケットからアクセスポイントへのコピー6-gib)）。
- `cp -n`（README では `--no-clobber`）は、ローカルからアクセスポイントへの再実行で、既存のキーを飛ばし、終了コード 0、転送 0 件、エラー 0 件だった（[2026-12-06 の記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)、1 回）。README の例は、S3 からローカルへの取得で、既存のファイルがあるとエラーになる出力で、向きが違う。存在の確認に使った API は、アクセスポイントでは読んでいない。

AWS に接続しない確認:

- 模擬エンドポイントへ送った確認では、`cp -n` が PutObject の前に `HeadObject` を発行し、存在すれば PUT を送らなかった（[2026-12-24 の記録](../benchmarks/records/2026-12-24-client-request-check.md)。アクセスポイントでの結果ではない）。

### rclone

文書から確認できたこと:

- 同じリモートの中のコピーはサーバー側コピー（`D`、S11）。
- `--s3-copy-cutoff`（既定 4.656 GiB、最大 5 GiB）を超えるものは、この大きさのチャンクでコピーする（`D`、S11）。
- 更新日時は `X-Amz-Meta-Mtime` に持ち、読むのに追加の `HEAD` が要る（`D`、S11）。
- マルチパートや暗号化したオブジェクトでは `X-Amz-Meta-Md5chksum` を使う（`D`、S11）。
- AWS の文書は、ETag が MD5 ではなく、チェックサムはボリュームに保存されず応答にも返らないと書く（`D`、S1）。
- rclone の文書は、`check` が MD5 か SHA1 のハッシュで比べると書く（`D`、S20）。サイズだけを比べるなら `--size-only`、データを両方から取得して比べるなら `--download` を使う（`D`、S20。`--download` は、ハッシュを持たないリモートに使えると書かれている）。

実機のアクセスポイントで確かめたこと:

- 測った rclone の設定は、`provider = AWS`、`env_auth = true`、`force_path_style = false`、`no_check_bucket = true` です（[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)の環境欄）。`no_check_bucket` を付けない設定は、アクセスポイントでは測っていません（理由: 範囲外）。
- 一覧に使う API の版は、確認していない（`C`）。
- サーバー側コピーは、256 MiB で `CopyObject`、6 GiB で 2 パートのマルチパートコピー（`UploadPartCopy`）になった。5 GiB の境界は、Playbook（FSx-for-ONTAP-Adoption-Playbook）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にもある（[2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.md#サーバー側コピーの結果)、[2026-12-06](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md#ボリュームとバケットの間の-6-gib-のサーバー側コピー)）。
- サーバー側コピーでは、コピー元のストレージクラスを、コピー先への要求に付けて送る。2026-11-24 の既定のコマンドで失敗した `CopyObject` に、`X-Amz-Storage-Class: STANDARD` が付いていた（[サーバー側コピー](server-side-copy.md)）。
- `rclone check` は、アクセスポイントでは既定でハッシュを比べられず、`0 differences` でも中身の一致を示さない（[記録](../benchmarks/records/2026-11-30-client-tools-followup.md#rclone-の-check-の結果)）。`--download` のアクセスポイントでの結果は測っていません（理由: 範囲外）。
- `rclone sync` で入れたファイルの元の更新時刻は S3 側のメタデータ `mtime` に残り、NFS から見た更新時刻はアップロード時刻になる（[2026-12-06 の記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)）。

AWS に接続しない確認:

- 模擬エンドポイントへ送った確認では、`--download` が `GET` を発行して本体を比べることを見た。サーバー側コピーでは、コピー元の `HEAD` が返したストレージクラスを、そのままコピー先への要求に付けた（[記録](../benchmarks/records/2026-12-24-client-request-check.md)）。
- `--s3-no-check-bucket` を付けないと、アップロードの前にバケット作成の `PUT /bkt` が送られた（同じ記録）。

### Mountpoint for Amazon S3

文書から確認できたこと:

- 書き込みは新規ファイルの作成が既定。上書きは `--allow-overwrite` を付け、かつ、既存のファイルを切り詰めて開くときだけ。削除は `--allow-delete` が要る（`D`、S14）。
- リネームとファイル末尾への追記は、S3 Express One Zone（Availability Zone 内のディレクトリバケット）だけが対象で、追記には `--incremental-upload` も要る（`D`、S14）。
- ディレクトリの作成はローカルだけの操作（`D`、S14）。

実機のアクセスポイントで確かめたこと:

- 1.24.0 のデバッグログに `ListObjectsV2`、`HeadObject`、`GetObject`、`PutObject`、`CreateMultipartUpload`、`UploadPart`、`CompleteMultipartUpload`、`DeleteObject` が出た（[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md#ツールごとの結果)）。1.24.0 の `PutObject` の用途は、記録から読めない。
- 1.25.0 では、`PutObject` の 1 回は名前の変更の要求（HTTP 501）で、1 MiB の新規ファイルの書き込みはマルチパートの 3 つの API で送られた（[記録の追記](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。
- `mkdir` は、同名のキーのプレフィックスが既にあると `File exists` で失敗した（`--allow-overwrite --allow-delete` を付けた 1.25.0 のマウントで、バケットも同じ。[記録の追記](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。直前に、既定のフラグのマウントが同名のプレフィックスの下へ書いていたためで、版の差ではない。1.24.0 の同じ手順も終了コードは 1 だったが、そのメッセージを読めるログはない。
- Playbook（FSx-for-ONTAP-Adoption-Playbook）の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)は 5 GiB と 50 GiB の境界を扱い、Mountpoint が発行する API の記録は扱わない。<!-- spoke-checked: size-boundary -->

## 取り込み・転送以外のツールで確認した事実

| ツール | 確認した事実 | 出典 |
|---|---|---|
| AWS Transfer Family | FSx for ONTAP は S3 Access Points 経由で使う。前提は、ONTAP 9.17.1 以降、ファイルシステムとアクセスポイントが同一リージョンかつ同一アカウント。エイリアスだけが使え、ARN と仮想ホスト形式の URI は使えない。リネームと追記は未対応。アクセスポイントのネットワーク起点が VPC の場合、Transfer Family からの要求は拒否される。IAM ポリシーのリソースにはエイリアスではなく ARN を書く。SFTP の操作は 2026-12-05 に実機で確かめた（[記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)） | S17 |
| File Mover Express | AWS が公開しているオープンソースのツール（awslabs）。1.2.0 を 2026-12-06 に測った。ダウンロードは成功し、アップロードは設定のストレージクラスにかかわらず `InvalidStorageClass` で失敗した（[記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)）。設定にバケット名とリージョンとプロファイルを書き、ネットワーク欄に「S3 Access Point/VPC Endpoint」のアドレスを書く欄がある | S18 |
| LucidLink Connect | データストアの設定に、バケット名、アクセスキー、シークレットキー、リージョン、エンドポイント、仮想ホスト形式の使用の有無を書く。必要な権限は `GetObject` だけと記載。FSx for ONTAP のアクセスポイントのエイリアスを指定できるかは、文書に記載なし | S19 |

## 文書から読み取れないこと

次の 2 点は、文書だけでは決まりません。s5cmd と rclone はエイリアスを受け付け、Mountpoint はエイリアスと ARN でマウントできたことは、2026-11-24 に実機で確かめました（[記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)）。サーバー側コピーで各ツールが発行する API は、[サーバー側コピー](server-side-copy.md)にあります。

1. Mountpoint の README が、FSx for ONTAP のアクセスポイントを対象にするか。README は、Amazon S3 以外の S3 互換ストレージをサポートしないと書く（S16）。FSx for ONTAP のアクセスポイントは AWS の S3 エンドポイントだが、この README が対象にするかは読み取れない。
2. LucidLink の 2 製品（Connect とファイルスペース）が、FSx for ONTAP のアクセスポイントのエイリアスを受け付けるか。公式文書に記載がなく、実機でも測っていません（理由: 予算。試すには LucidLink との契約が要ります）。利用者の手元で埋めるチェックリストに残す。

## 出典一覧

確認日は、2026-11-24（日本時間）を基準にします。最新版の再確認は 2026-12-04 と 2026-12-24 です。2026-12-24 には、S1、S8、S10、S15、S20、S21 を開いて読みました。2026-11-24 より後に足した S17 から S19 を読んだ日は、この文書に記録していません。S5 は、[サーバー側コピー](server-side-copy.md)が引きます。

| ID | 出典 | URL |
|---|---|---|
| S1 | FSx for ONTAP ユーザーガイド: Access point compatibility | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html |
| S2 | FSx for ONTAP ユーザーガイド: Referencing access points | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html |
| S3 | FSx for ONTAP ユーザーガイド: Configuring network access | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/configuring-network-access-for-s3-access-points.html |
| S4 | FSx for ONTAP ユーザーガイド: Managing access point access | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html |
| S5 | What's New（2026-11、S3 Access Points のサーバー側コピー） | https://aws.amazon.com/about-aws/whats-new/2026/11/s3-access-points-server-side-copy-fsx/ |
| S6 | AWS CLI リファレンス: `aws s3 cp` | https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html |
| S7 | AWS CLI の S3 設定 | https://docs.aws.amazon.com/cli/latest/topic/s3-config.html |
| S8 | AWS CLI のタグ（GitHub） | https://github.com/aws/aws-cli/tags |
| S9 | s5cmd README | https://github.com/peak/s5cmd/blob/master/README.md |
| S10 | s5cmd リリース | https://github.com/peak/s5cmd/releases |
| S11 | rclone の S3 ドキュメント | https://rclone.org/s3/ |
| S12 | rclone リリース | https://github.com/rclone/rclone/releases |
| S13 | Mountpoint の設定（CONFIGURATION.md） | https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md |
| S14 | Mountpoint のファイル操作の挙動（SEMANTICS.md） | https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md |
| S15 | Mountpoint の変更履歴 | https://github.com/awslabs/mountpoint-s3/blob/main/mountpoint-s3/CHANGELOG.md |
| S16 | Mountpoint README | https://github.com/awslabs/mountpoint-s3/blob/main/README.md |
| S17 | Transfer Family ユーザーガイド: FSx for NetApp ONTAP | https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html |
| S18 | File Mover Express: Configuration | https://awslabs.github.io/filemoverexpress/docs/Configuration |
| S19 | LucidLink Connect Overview | https://developer.lucidlink.com/docs/connect/overview |
| S20 | rclone のコマンド: `rclone check` | https://rclone.org/commands/rclone_check/ |
| S21 | rclone の変更履歴 | https://rclone.org/changelog/ |
