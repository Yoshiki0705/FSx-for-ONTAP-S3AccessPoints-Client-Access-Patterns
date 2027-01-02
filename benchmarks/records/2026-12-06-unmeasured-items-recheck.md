# 2026-12-06 未実施だった 7 項目の実機確認
🌐 **言語**: **日本語** | [English](2026-12-06-unmeasured-items-recheck.en.md)
> **区分**: サンプル測定です。1 構成で各操作を 1 回ずつ実行し、成否、件数、中身のハッシュの一致だけを記録しました。性能の数値は記録していません。ID、アカウント ID、アクセスポイントのエイリアス、IP アドレスは伏せています。

これまでの記録で、実機で測れたのに測っていなかった 7 項目を、1 回ずつ実行しました。FSx for ONTAP のボリュームを NFS でマウントして、結果を確かめています。
## 環境欄
| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261206-v5 |
| 測定日 | 2026-12-06 19:35〜21:51（日本時間）。作成から撤去までの時間 |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 既存の検証用ファイルシステム（第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、SSD 1,024 GiB）。この検証のためだけに 40 GiB の UNIX セキュリティスタイルのボリュームを作り、撤去で削除 |
| ONTAP バージョン | 今回は読んでいない（ONTAP REST は呼んでいない） |
| S3 Access Points の設定 | 同じボリュームに 3 つ。ファイルシステムユーザーが UNIX の `root` でネットワーク起点が VPC のもの、`pcuser`（UID 65534）で VPC 起点のもの、`root` でインターネット起点のもの。アクセスポイントのポリシーは、「インターネット起点の `aws:SourceVpc` の拒否」の節の確認でだけ付けた |
| クライアント | EC2 t3.large、Amazon Linux 2023、ファイルシステムと同じサブネット。同じボリュームを NFS v4.1 でマウントして結果を確かめた |
| ツールと版 | AWS CLI 2.38.0（AMI に同梱）、s5cmd 2.3.0、rclone 1.76.0、Mountpoint for Amazon S3 1.25.0（AMI のリポジトリからの版 `1.25.0+1.amzn2023`）、OpenSSH の `sftp` |
| 繰り返し回数と集計 | 各操作 1 回。集計なし |
| 測定区分 | サンプル測定 |
| 後片付け | ボリューム、アクセスポイント 3 つ、EC2、IAM ロール 2 つとインスタンスプロファイル、Transfer Family のサーバーとユーザー、セキュリティグループ、比較用バケットをすべて削除し、describe で読み戻した。結果は「後片付けの結果」の節 |
## スティッキービットのあるディレクトリでの上書き
2026-12-06 の[上書きと権限の記録](2026-12-06-overwrite-permission-pcuser.md)と同じ構成です。ディレクトリを 3 つ作りました。`plain`（モード 777）に `root` 所有のファイル、`sticky`（モード 1777）に `root` 所有のファイル、`stickyown`（モード 1777）に UID 65534 所有のファイルです。ファイルのモードは、どれも 644 です。

| 操作（`pcuser` のアクセスポイントで `put-object`） | 結果 |
|---|---|
| `plain/f.txt`（`root` 所有）を上書き | 成功。inode が変わり、所有者が 65534:65534 になった |
| `sticky/f.txt`（`root` 所有）を上書き | `AccessDenied`。ファイルは元のまま |
| `stickyown/f.txt`（UID 65534 所有）を上書き | 成功 |
| `sticky/new.txt` を新規作成 | 成功 |
| 対照: `root` のアクセスポイントで `sticky/f.txt` を上書き | 成功 |

ディレクトリのモードが 777 でも、スティッキービットがあると、ファイルの所有者でない `pcuser` は上書きできませんでした。スティッキービットのあるディレクトリでは、他のユーザーのファイルの削除と名前の変更が制限されます。上書きがファイルの置き換えなら、この結果と合います。ONTAP の内部実装は読んでいません。
## インターネット起点の `aws:SourceVpc` の拒否
インターネット起点のアクセスポイントに、AWS のユーザーガイド（[Configuring network access for Amazon S3 access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/configuring-network-access-for-s3-access-points.html)）の例と同じ形のポリシーを付けました。VPC 内の `root` のロールだけに Allow（`StringEquals aws:SourceVpc`）を書き、全員への Deny（`StringNotEquals aws:SourceVpc`）を書いています。VPC には S3 のゲートウェイエンドポイントがあります。

| 操作 | 結果 |
|---|---|
| ポリシーの前に、VPC の外の Mac から `put-object` | 成功 |
| ポリシーの後に、VPC の外の Mac から `put-object` と一覧 | どちらも `AccessDenied`（呼び出した IAM ロールが `s3:PutObject`、`s3:ListBucket` を許可されていないというメッセージ） |
| ポリシーの後に、VPC 内の EC2 から `put-object`、一覧、取得 | すべて成功 |
| ポリシーの後に、AWS Transfer Family の SFTP から 1 MiB と 5.5 GiB のアップロード | どちらも `Permission denied`。ポリシーを外すと成功した（次の節） |

Transfer Family からの要求は VPC の外から来るため、`aws:SourceVpc` の拒否に当たります。VPC の外のサービスを使うアクセスポイントには、この拒否を付けられません。
## AWS Transfer Family での 5 GiB を超えるアップロード
VPC に置いたエンドポイント（EC2 と同じ VPC から接続）で、サービスが管理するユーザーを作り、ホームディレクトリをインターネット起点のアクセスポイントの下のディレクトリに対応づけました。エンドポイントのサーバー名は VPC 内で名前解決できなかったので、エンドポイントの内部 IP で接続しました。

| 操作 | 結果 |
|---|---|
| `sftp` で 1 MiB を `put` | 成功 |
| `sftp` で 5,905,580,032 バイト（5.5 GiB）を `put` | 成功。所要 130 秒。NFS で同じ大きさのファイルが見え、SHA-256 が元と一致 |

アクセスポイントのアップロード上限は 1 つのオブジェクトにつき 50 GiB です。5 GiB を超えるアップロードを、5.5 GiB で 1 回確かめました。
## ボリュームとバケットの間の 6 GiB のサーバー側コピー
6,442,450,944 バイト（6 GiB）の乱数のファイルを、汎用バケットに作り、SHA-256 を記録しました。

| 方向とツール | 結果 |
|---|---|
| バケットからアクセスポイント、`rclone copyto`（`--s3-storage-class FSX_ONTAP`） | 成功。21 秒。ログに「2 つのパートでマルチパートコピー」とあり、`partNumber` と `uploadId` を持つ要求が 2 つ。NFS で SHA-256 が一致 |
| アクセスポイントからバケット、`aws s3 cp`（対照） | 成功。19 秒。SHA-256 が一致 |
| アクセスポイントからバケット、`aws s3api copy-object` | 失敗。`InvalidRequest`（コピー元が許される最大の大きさを超える） |
| アクセスポイントからバケット、`s5cmd cp` | 失敗。`InvalidRequest`（コピー元の上限 5,368,709,120 バイト） |
| アクセスポイントからバケット、`rclone copyto`（`--s3-storage-class STANDARD`） | 成功。SHA-256 が一致 |

`rclone` は、5 GiB を超えるコピー元を、マルチパートのコピーに切り替えます（コピー元の大きさが `--s3-copy-cutoff` を超えるため）。`aws s3 cp` も同様です。単一の `CopyObject` を使う `aws s3api copy-object` と `s5cmd` は、5 GiB を超えるコピー元で失敗します。
## rclone の `force_path_style = true` での他の操作
`force_path_style = false` と `true` で、同じ操作を 1 回ずつ実行しました（64 MiB を 1 つ、小さいファイルを 20 個）。

| 操作 | `false` | `true` |
|---|---|---|
| `lsf`、`copyto`（アップロードと取得）、`sync`（初回）、`sync`（変更なしの 2 回目）、`check --size-only`、`lsl`、`moveto`、`delete` | すべて成功 | すべて成功 |
| 取得したファイルの一致 | 一致 | 一致 |
| 2 回目の `sync` で転送したファイル数 | 0 | 0 |
| 要求の `Host` ヘッダー | `<エイリアス>.s3.ap-northeast-1.amazonaws.com` | 同じ（仮想ホスト形式） |

`true` のときも、要求は仮想ホスト形式で送られました。`moveto` は、同じアクセスポイントの中のサーバー側コピーと削除で動きます。
## Mountpoint 1.25.0
[2026-11-24 の記録](2026-11-24-client-tools-stage3.md)と同じケースを、1.25.0 で実行しました。バケットのマウント（対照）とアクセスポイントのマウントで、20 項目（既定のフラグで 10 項目、`--allow-overwrite --allow-delete` を付けて 10 項目）の成否が一致しました。

| 項目 | 結果（バケットとアクセスポイントで同じ） |
|---|---|
| マウント、一覧、新規書き込み、読み出し、ディレクトリ内への書き込み | 成功 |
| 既定のフラグでの上書き、名前の変更、追記、削除 | 失敗 |
| `--allow-overwrite --allow-delete` での上書きと削除 | 成功 |
| 同じフラグでの名前の変更と追記 | 失敗 |
| 同じフラグのマウントでの `mkdir` | 失敗（バケットも同じ。原因は確かめていない。追記で確かめた） |
| アクセスポイントの ARN でのマウントと一覧 | 成功 |

## 完了していないパートの領域が戻る時期
2026-11-30 の記録では、完了していないマルチパートのパートが使う領域が、ボリュームの使用量には現れず、アグリゲートに現れました。中止後に領域が戻る時期は、別の書き込みが混ざって、測れていませんでした。今回は、ONTAP REST のアグリゲートの使用量（`space.block_storage.used`）を 20〜30 秒ごとに読みながら、測り直しました。パスワードは、EC2 のロールに一時的に付けた読み取り権限で、Secrets Manager から取得しました（認証の確認は 1 回だけ。HTTP 200）。

手順は次のとおりです。基線として 4 分間、使用量を読みます。次に、マルチパートアップロードを始め、100 MiB のパートを 20 個（2,000 MiB）上げます。3 分待ってから中止し、23 分間読みます。

| 時点 | 基準からの使用量の差 |
|---|---|
| パートの送信前（基準） | 0 |
| 20 パートの送信が終わった直後 | 約 +770 MiB |
| 中止の直前（3 分後） | +758 MiB |
| 中止の 23 分後（UTC 12:42 の直前） | +1,048 MiB |

- 基線の最初の 1 分は、送信直前の値より 88 GiB 高く、その後 3 分で差が 100 MiB 台まで縮みました。他の書き込みか削除が、同じファイルシステムで続いていました。
- パートが使う領域は、送信中に増えました。ただし 2026-11-30 の記録の約 1,984 MiB より小さい約 770 MiB でした。今回は、同じ 100 MiB のパートを 20 回送っています。この差の原因は確かめていません。
- 中止のあと、使用量は 23 分間、減りませんでした。毎分 +10 MiB ほどの同じ傾きの増加が続きました。
- 中止の 23 分後（UTC 12:42）に、使用量が 64 GiB 減り、続けて 40 GiB 減る動きがあります。別の削除と区別できないので、パートの領域が戻った時期とは判断できません。

領域が戻る時期は、この測定でも分かりませんでした。23 分より先は測っていません（理由: 技術的に難しい。共有のファイルシステムで、他の書き込みと削除により、アグリゲートの使用量が 1 分で 60 GiB 以上動くため）。ボリュームの `space.used` は、今回は読んでいません。
## 後片付けの結果
ボリューム、アクセスポイント 3 つ、IAM ロール 2 つ（EC2 用と Transfer Family 用）とインスタンスプロファイル、Transfer Family のサーバーとユーザー、セキュリティグループ、比較用バケットは、describe とヘッド取得で消えたことを読み戻しました。EC2 は `terminated` を確認しました。タグ検索には、終了済みの EC2 が残って表示されました。Transfer Family のサーバーは、確認が終わってすぐに削除しました（作成から 20 分以内）。EC2 のロールに一時的に付けたシークレットの読み取り権限は、測定の直後に外しました。
## 参照
- [2026-11-24 の記録](2026-11-24-client-tools-stage3.md)
- [2026-11-30 の追加確認の記録](2026-11-30-client-tools-followup.md)
- [2026-12-06 の上書きと権限の記録](2026-12-06-overwrite-permission-pcuser.md)
- [段階 3 の手順書](../stage3-runbook.md)

## 追記（2026-12-24）: 生ログからの追記

上の本文が書いていない内容を、非公開の退避先にあるクライアントのログ（公開していません）から足します。本文の測定結果は変えていません。変えたのは、`mkdir` の行の「原因は確かめていない」の後ろに「追記で確かめた」と足した 1 か所だけです。回数は、Mountpoint が各マウント 1 回、rclone が各方向 1 回です。

| 項目 | 条件 | 確かめた内容 |
|---|---|---|
| 1.24.0 との終了コードの比較 | Mountpoint 1.25.0（2026-12-06）と 1.24.0（2026-11-24。[公開済みの表](20261124-1500/probes.tsv)）の、`mp-` で始まる 42 件のプローブを項目名で突き合わせた | 42 件すべてで終了コードが同じ。成否が変わった項目はない |
| `mkdir` の失敗の原因 | 1.25.0。バケットのマウントとアクセスポイントのマウントで各 1 回 | どちらも `mkdir: cannot create directory '<マウント先>/mp-dir': File exists`（終了コード 1）。直前の既定のフラグのマウントの `mkdir mp-dir` は成功し、続く `mp-dir/x.bin` の書き込みで、キー `mp-dir/x.bin` ができた。既定のフラグのマウントのログは、`LOOKUP mp-dir` が、`HeadObject` の 404 と `ListObjectsV2`（prefix `mp-dir/`、HTTP 200）の後に「存在しない」（errno 2）となり、`MKDIR mp-dir`（モード 0o755）が来ている。フラグ付きのマウントのログには `MKDIR` がなく、`LOOKUP mp-dir` が存在するディレクトリとして解決され、続いて `mp-dir/x.bin` の検索が出ている。成功したのは既定のフラグのマウント、失敗したのは同名のプレフィックスが既にあるフラグ付きのマウントで、Mountpoint の版の差ではない |
| 名前の変更の失敗 | 1.25.0。4 つのマウント（バケットとアクセスポイント、既定のフラグとフラグ付き）で各 1 回 | `mv: cannot move '<マウント先>/mp-new.bin' to '<マウント先>/mp-renamed.bin': Function not implemented`（4 つとも）。ログには、Mountpoint が名前の変更の要求を送り、サービスが HTTP 501 `NotImplemented` を返した記録が 1 件ずつある（バケットも同じ） |
| 追記の失敗 | 1.25.0。4 つのマウントで各 1 回。`--incremental-upload` は付けていない | `_: line 1: <マウント先>/mp-new.bin: Operation not permitted`（4 つとも） |
| デバッグログに出た API | 1.25.0。アクセスポイントのマウント。既定のフラグ（A）と `--allow-overwrite --allow-delete`（B） | A: `CreateMultipartUpload` 2 回、`UploadPart` 2 回、`CompleteMultipartUpload` 2 回、`GetObject`、`HeadObject`、`ListObjectsV2`、`PutObject` 1 回。B: `CreateMultipartUpload` 3 回、`UploadPart` 11 回、`CompleteMultipartUpload` 3 回、`DeleteObject`、`GetObject`、`HeadObject`、`ListObjectsV2`、`PutObject` 1 回。`PutObject` の 1 回は、名前の変更の要求（上の行の HTTP 501）。1 MiB の新規ファイルの書き込みは、`PutObject` ではなくマルチパートの 3 つの API で送られた |
| rclone のサーバー側コピーの要求（アクセスポイントからバケット） | rclone 1.76.0、`--s3-storage-class STANDARD -vv --dump headers`、6 GiB、1 回 | コピー元の `HEAD` の応答に `X-Amz-Storage-Class: FSX_ONTAP`。コピー先の `POST /<キー>?uploads=` の要求に `X-Amz-Storage-Class: STANDARD`。続く 2 つの `PUT /<キー>?partNumber=N&uploadId=<ID>` は `X-Amz-Copy-Source: <コピー元のバケット>/<キー>` と `X-Amz-Copy-Source-Range: bytes=0-4999341931`、`bytes=4999341932-6442450943`（ストレージクラスのヘッダーなし）。ログは `Starting  multipart copy with 2 parts` と `Copied (server-side copy)` |
| rclone のサーバー側コピーの要求（バケットからアクセスポイント） | rclone 1.76.0、`--s3-storage-class FSX_ONTAP -vv --dump headers`、6 GiB、1 回 | コピー元（バケット）の `HEAD` の応答に `X-Amz-Storage-Class` はない。`POST /<キー>?uploads=` の要求に `X-Amz-Storage-Class: FSX_ONTAP`。2 つの `PUT ...?partNumber=N` は上と同じ範囲（`bytes=0-4999341931`、`bytes=4999341932-6442450943`）で、ストレージクラスのヘッダーなし。完了後のコピー先の `HEAD` の応答は `X-Amz-Storage-Class: FSX_ONTAP` |

- 本文の `mkdir` の行の「原因は確かめていない」は、上の「`mkdir` の失敗の原因」の行で確かめました。Mountpoint の文書は `mkdir` を、S3 に変更を加えないローカルの操作と書きます。今回の失敗は、同名のキーのプレフィックスが既にあるためです。
- 2026-11-24 の 1.24.0 の `--allow-overwrite --allow-delete` 付きの `mkdir` が失敗した（終了コード 1）理由は、1.24.0 のメッセージを読めるログを見つけられなかったため、確かめていません。[2026-11-24 の記録](2026-11-24-client-tools-stage3.md)の追記を参照してください。
- 2 つの rclone の要求ログは、コピー元のストレージクラスの有無だけを変えた対照を含みません。コピー元のクラスを引き継ぐ動作は、[2026-12-24 のクライアントの要求の確認](2026-12-24-client-request-check.md)（AWS に接続しない）で観測しました。
