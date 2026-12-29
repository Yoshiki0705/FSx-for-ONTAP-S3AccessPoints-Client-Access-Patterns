# 2026-12-06 クライアントツールから FSx for ONTAP へデータを集める操作の実機確認
🌐 **言語**: **日本語** | [English](2026-12-06-client-tools-aggregation.en.md)
> **区分**: サンプル測定です。1 構成で各操作を 1 回ずつ実行し、成否、件数、中身のハッシュの一致だけを記録しました。性能の数値は記録していません。ID、アカウント ID、アクセスポイントのエイリアスは伏せています。

s5cmd、rclone、rclone mount、File Mover Express を、FSx for ONTAP のボリュームに付けたアクセスポイントへ向けました。各ツールでデータをボリュームへ入れ、その結果を、同じボリュームを NFS でマウントして確かめています。NFS や SMB の利用者が、ツールで入れたデータをそのまま使えるかを見るためです。
## 環境欄
| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261206-tools |
| 測定日 | 2026-12-06 11:25〜11:41（日本時間）。作成から撤去までの時間 |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 既存の検証用ファイルシステム（第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、SSD 1,024 GiB）。この検証のためだけに 20 GiB の UNIX セキュリティスタイルのボリュームを作り、撤去で削除 |
| ONTAP バージョン | 今回は読んでいない（ONTAP REST は呼んでいない） |
| S3 Access Points の設定 | 1 つ。ネットワーク起点は VPC、ファイルシステムユーザーは UNIX の `root`。アクセスポイントのポリシーは付けない |
| クライアント | EC2 t3.large、Amazon Linux 2023（カーネル 6.18）、ファイルシステムと同じサブネット。同じボリュームを NFS v4.1 でマウントして結果を確かめた |
| ツールと版 | s5cmd 2.3.0、rclone 1.76.0（`rclone mount` は fuse3 で実行）、File Mover Express 1.2.0（Linux 版の CLI。認証は名前付きプロファイル `default` 経由のインスタンスロール）、AWS CLI 2.38.0（対照と確認） |
| オブジェクトサイズ | s5cmd: 4 KiB を 5,000 個、64 MiB を 20 個。rclone: 1 B〜約 128 KiB を 200 個、1 MiB を 50 個、テキスト 1 個。rclone mount: 数バイトから 3 MB。File Mover Express: 1 MiB、100 MiB、テキスト |
| 並列度 | 各ツールの既定 |
| 繰り返し回数と集計 | 各操作 1 回。集計なし |
| 測定区分 | サンプル測定 |
| 再現手順 | [段階 3 の手順書](../stage3-runbook.md)の `stage3-setup.sh` で資源を作り、下の各節のコマンドを SSM Run Command で実行した。`stage3-export-evidence.sh` で証跡を退避し、`stage3-teardown.sh` で撤去 |
| 後片付け | ボリューム、アクセスポイント、EC2、IAM ロールとインスタンスプロファイル、比較用バケットを削除し、describe で読み戻した。タグ検索には終了済みの EC2 が残って表示されたが、`describe-instances` で `terminated` を確認した |
## s5cmd による多数のファイルの投入
| 操作 | 結果 |
|---|---|
| `s5cmd cp 'small/*' s3://<エイリアス>/v1/small/`（4 KiB を 5,000 個） | 終了コード 0、エラー出力 0 行。`s5cmd ls` で 5,000 個、NFS で 5,000 個。5,000 個すべての SHA-256 が元と一致 |
| 64 MiB を 20 個 | 終了コード 0。NFS で 20 個、SHA-256 がすべて一致 |
| NFS から見た所有者とモード | `root:daemon`、644 |
| 同じ 5,000 個をもう一度 `cp`（上書き） | 終了コード 0、エラーなし |
| `cp -n`（既存のキーを上書きしない） | 終了コード 0。転送 0 件、エラー 0 件（すべて既存として飛ばした） |

`aws s3 cp --no-overwrite` は、条件付き書き込みのヘッダーを送るため失敗します（[2026-11-24 の記録](2026-11-24-client-tools-stage3.md)）。今回の s5cmd の `-n` は失敗せず、既存のキーを飛ばしました。s5cmd が存在の確認をどの API で行ったかは、ログから確認していません。
## rclone によるローカルのディレクトリの同期
Dropbox などの移行元の代わりに、EC2 上のディレクトリ（251 ファイル）を `rclone sync` でアクセスポイントへ同期しました。

| 回 | 条件 | 転送 | 削除 | エラー |
|---|---|---|---|---|
| 1 | 初回 | 251 | 0 | 0 |
| 2 | 変更なし | 0 | 0 | 0 |
| 3 | 1 ファイルを変更、1 ファイルを追加、1 ファイルを削除 | 2 | 1 | 0 |
| 4 | 変更なし | 0 | 0 | 0 |

- 同期のあと、NFS で 251 ファイルが見え、SHA-256 がすべて一致しました。
- rclone は、元のファイルの更新時刻をオブジェクトのユーザーメタデータ（`mtime`）に保存し、`rclone lsl` は元の時刻（2026-01-02 03:04:05）を返しました。NFS から見たファイルの更新時刻は、アップロードした時刻でした。NFS や SMB の利用者には、元の更新時刻は見えません。
- `rclone check` は、既定ではハッシュを比べられず（`251 hashes could not be checked`）、`--size-only` では 251 ファイルが一致しました。2 回目以降の同期で差分が正しく判定されたのは、サイズと、メタデータに保存した更新時刻で比べたためと考えています（rclone の判定の内部は読んでいません）。
- NFS で書いたファイルは、`rclone copy` でアクセスポイントから取り出せました。
## rclone mount による端末からのドライブとしての利用
`rclone mount ap:<エイリアス>/v3 /mnt/rc --vfs-cache-mode writes` でマウントし、次の操作を実行しました。

| 操作 | 結果 |
|---|---|
| 作成、追記、ファイルの途中の書き換え | 成功。NFS でも、書き換えた内容（`LINE1`、`line2`）が見えた |
| ディレクトリの作成と、その中への書き込み | 成功 |
| アップロード済みのファイルの名前の変更 | 成功。rclone のログでは、同じアクセスポイントの中のサーバー側コピーと削除で実行された（`Copied (server-side copy)`、`Deleted`） |
| アップロード済みのディレクトリの名前の変更 | 成功。中のファイルごとに、サーバー側コピーと削除が実行された。NFS で新しいパスに見え、SHA-256 も一致 |
| 既存ファイルの上書き | 成功 |
| 削除 | 成功 |
| `chmod 600` | コマンドは成功したが、NFS から見たモードは 644 のまま |
| シンボリックリンク | 失敗（`Input/output error`。ログは「`--links` なしではシンボリックリンクに対応しない」） |
| 空のディレクトリ | アップロード前に名前を変えて中身を消したディレクトリは、NFS では見えなかった |
| NFS で書いたファイルを、マウントから読む | 成功（`--dir-cache-time 5s`） |

名前の変更は、コピーと削除の 2 段で行われます。途中で失敗すると、両方の名前が残るか、片方が消えうる形です。NFS から見ると、別のファイルとして作り直されます。
## File Mover Express による素材の取り込み
| 操作 | 結果 |
|---|---|
| `filemoverexpress validate-credentials` | 成功 |
| アップロード（1 MiB、100 MiB、テキスト。チェックサムは `md5-hex` と `xxhash64`） | すべて失敗。`InvalidStorageClass: The storage class you specified is not valid`（`PutObject` と `CreateMultipartUpload`） |
| 設定の `storageClass` を `FSX_ONTAP`、`fsx_ontap`、空にして再実行 | すべて同じ失敗。ログは「不正か未指定のストレージクラスなので standard を使う」 |
| 監視フォルダへファイルを置く | 同じ失敗。デーモンは再試行を予約した |
| ダウンロード（AWS CLI で入れた 3 ファイル） | 成功。SHA-256 がすべて一致。SDK は「応答に対応するチェックサムがない」として、応答の検査を省いた |

対照として、AWS CLI の `put-object` を同じアクセスポイントへ実行しました。

| `--storage-class` | 結果 |
|---|---|
| 指定なし | 成功 |
| `STANDARD` | 失敗（`InvalidStorageClass`） |
| `FSX_ONTAP` | 成功 |

File Mover Express のソース（GitHub の main ブランチ、`src/cli/core/transfer-api/upload.go`、2026-12-06 に閲覧）では、設定のストレージクラスを AWS の 8 種類のどれかに変換し、それ以外は `STANDARD` にして、アップロードに必ず付けます。このため、1.2.0 の設定だけでは、FSx for ONTAP のアクセスポイントへアップロードできません。ダウンロードはできます。
## 後片付けの結果
ボリューム、アクセスポイント、IAM ロール、比較用バケットは、describe とヘッド取得で消えたことを読み戻しました。EC2 は `terminated` を確認しました。
## 参照
- [2026-11-24 の記録](2026-11-24-client-tools-stage3.md)
- [段階 3 の手順書](../stage3-runbook.md)
- [File Mover Express（awslabs/filemoverexpress）](https://github.com/awslabs/filemoverexpress)

## 追記（2026-12-24）: 生ログからの追記

上の本文の件数の根拠になった、`rclone sync` と `s5cmd cp -n` の出力を、非公開の退避先にあるクライアントのログ（公開していません）から足します。本文の測定結果は変えていません。各項目は 1 回の実行です。

| 項目 | 条件 | 確かめた内容 |
|---|---|---|
| `rclone sync` の 4 回のログ | rclone 1.76.0。251 ファイルのローカルのディレクトリからアクセスポイントへ。回 1〜4（本文の表と同じ順） | 回 1: `Copied (new)` が 251 行。回 2 と回 4: `There was nothing to transfer`。回 3: `c/new.txt: Copied (new)`、`a/f1.dat: Copied (replaced existing)`、`a/f2.dat: Deleted` の 3 行。ローカルで消したファイル（`a/f2.dat`）が、転送先でも `Deleted` になった |
| `s5cmd cp -n` の出力 | s5cmd 2.3.0。同じ 5,000 個（4 KiB）をローカルからもう一度。回 1 | 標準出力 0 行、標準エラー 0 行、終了コード 0。飛ばしたことを知らせる行は出ない。存在の確認に使った API は、このログには出ない |

- `rclone sync` は、転送元にないファイルを転送先から消します。回 3 の削除 1 件は、この結果です。消したくない場合は `rclone copy` を使います（rclone のドキュメントの記述。この記録では `rclone copy` との比較はしていません）。
