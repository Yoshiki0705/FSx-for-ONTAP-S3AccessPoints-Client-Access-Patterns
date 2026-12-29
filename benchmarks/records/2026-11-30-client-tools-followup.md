# 2026-11-30 クライアントツールの追跡確認
🌐 **言語**: **日本語** | [English](2026-11-30-client-tools-followup.en.md)
> **区分**: サンプル測定です。[2026-11-24 の記録](2026-11-24-client-tools-stage3.md)と [2026-11-27 の記録](2026-11-27-client-tools-additional.md)に残っていた確認事項を、各 1 回ずつ確かめました。環境は先の 2 つの記録と異なります（下の環境欄）。性能の数値は記録していません。ID、アカウント ID、アクセスポイントのエイリアスは伏せています。
## 環境欄
| 項目 | 記入 |
|---|---|
| 測定日 | 2026-11-30（UTC） |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps。20 GiB の UNIX セキュリティスタイルのボリュームと、UNIX の `root` で付けたアクセスポイント |
| ONTAP バージョン | 9.19.1P4D1 |
| クライアント | EC2 t3.large、Amazon Linux 2023（カーネル 6.18）。ファイルシステムと同じサブネット |
| ツールと版 | AWS CLI 2.38.0、s5cmd 2.3.0、rclone 1.76.0、Mountpoint for Amazon S3 1.24.0（先の記録と同じ） |
| 繰り返し回数と集計 | 各操作 1 回（注記のあるものを除く）。集計なし |
| 測定区分 | サンプル測定 |
| 先の記録との違い | 先の 2 つの記録で使った EC2（c6in.xlarge）とそのボリュームは削除済みです。このため、先の記録と同じ種類で別のファイルシステムになります。ツールの版は同じです |
## s5cmd のバケットからアクセスポイントへのコピー（6 GiB）
6 GiB のオブジェクトを `s5cmd cp` でバケットからアクセスポイントへコピーし、CloudTrail のデータイベントを読みました。
| 項目 | 結果 |
|---|---|
| 発行された API | `CopyObject` が 1 回（ユーザーエージェントは `aws-sdk-go`） |
| 結果 | `InvalidRequest`。メッセージは「copy source is larger than the maximum allowable size for a copy source: 5368709120」 |
`s5cmd` は、マルチパートのコピーではなく `CopyObject` を試したことになります。[2026-11-24 の記録](2026-11-24-client-tools-stage3.md#サーバー側コピーの結果)では、s5cmd のログに API 名が出ず、`CopyObject` を使ったかを判定できませんでした。CloudTrail を読んだ 6 GiB については、API 名が決まりました。256 MiB のコピーでは CloudTrail を読んでいません。
## rclone の check の結果
64 MiB のオブジェクトについて、`rclone check -vv` の出力と、アクセスポイントから返るオブジェクトの情報を読みました。
| 項目 | 結果 |
|---|---|
| デバッグ行 | `Dst hash empty - aborting Src hash check`、`OK - could not check hash` |
| 終了時の集計 | `0 differences found`、`1 hashes could not be checked`、`1 matching files` |
| アクセスポイント越しの ETag | `<16 進>-1`（32 桁の 16 進の MD5 ではない） |
| `md5chksum` メタデータ | なし（単一パートのアップロード） |
rclone v1.76.0 のソース（`fs/operations/check.go`、`fs/operations/operations.go`、S3 バックエンドの `setMD5FromEtag`）を読むと、大きさが一致し、コピー元またはコピー先のハッシュが空の組は「hashes could not be checked」に数えられ、一致として扱われます。`0 differences` は、中身が等しいことを示しません。内容の比較には、ハッシュを返せる別の手段が要ります。
## force_path_style = true での動作
`force_path_style = true` で `lsf` と `copyto` が成功しました。要求の Host ヘッダーは、仮想ホスト形式の名前（`<エイリアス>.s3.ap-northeast-1.amazonaws.com`）でした。2026-11-24 の記録は `false` だけを測っていました。この環境では、`true` でもエイリアスに届きました（各 1 回）。
## 6 GiB の取得とアップロードを重ねる参照
`aws s3 cp s3://<バケット>/big - | aws s3 cp - s3://<アクセスポイント>/ref --expected-size 6442450944` で、6 GiB（6,442,450,944 バイト）を取得しながらアップロードしました。
| 項目 | 結果 |
|---|---|
| クライアントの送受信の合計 | 13,244,529,918 バイト（オブジェクトの約 2.06 倍） |
| ハッシュ | SHA-256 が一致 |
| 1 回目 | `CompleteMultipartUpload` が `ServiceUnavailable` を 3 回返して失敗（`UploadPart` は 768 回成功していた） |
| 2 回目 | `CompleteMultipartUpload` が `InsufficientCapacity`（「Maximum storage capacity of file system has been reached」）で失敗 |
| 3 回目 | 成功（上の 2 行の結果） |
1 回目と 2 回目は、ボリュームに 6 GiB の元ファイルが残っていて、オブジェクトの分の空きがない状態でした。元ファイルをボリュームから消したあと、同じコマンドが成功しました。変えたのは元ファイルの有無だけで、2 回目のエラーメッセージ（「Maximum storage capacity of file system has been reached」）も容量不足を示しているので、原因は空き容量の不足と判断しました。他の条件を変えた比較はしていません。各 1 回の観測です。
## 完了していないマルチパートアップロードと使用量
重複排除の影響を避けるため、重ならない乱数の 100 MiB のパートを 20 個（計 2,000 MiB）送り、完了させずに残して、使用量を 3 か所で読みました。
| 読み取り元 | パート送信前後 | 中止後 |
|---|---|---|
| ボリュームの使用量（ONTAP REST の `space.used`） | 8,972.9 MiB のまま変化なし | 変化なし |
| CloudWatch のボリュームの `StorageUsed` | 変化なし | 変化なし |
| アグリゲートの使用量（ONTAP REST の `space.block_storage.used`） | 約 1,984 MiB 増加（最後のパートから 1 分以内） | 8.5 分では減らなかった |
| CloudWatch のファイルシステムの SSD の `StorageUsed` | 約 1,984 MiB 増加（最後のパートから 1 分以内） | 測っていない |
`AbortMultipartUpload` の後、アグリゲートの使用量は 8.5 分間では下がりませんでした。それ以降の読み取りには別の書き込みが混ざったため、領域がいつ戻るかは測っていません。この結果は、未完了のパートがファイルシステムの使用量には現れ、ボリュームの `StorageUsed` には現れないという [AWS の互換性ページ](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)の記述と合っています。
## 確認していないこと
- 2026-11-24 の 256 MiB の `s5cmd cp` で使われた API。CloudTrail を読んだのは 6 GiB だけです。
- `rclone check --checksum` が、ハッシュを返せる形（マルチパートでアップロードしたオブジェクトなど）で何を返すか。
- `force_path_style = true` で、`lsf` と `copyto` 以外の操作（大きなオブジェクト、サーバー側コピー）が通るか。
- 6 GiB のアップロードの失敗が、空き容量以外の条件でも起きるか。再現は確認していません。
- 未完了のパートが占める領域が、中止後にいつ戻るか。
- 別の構成（第 2 世代、別のスループットキャパシティ）での結果。
## 使ったコマンド
```sh
aws s3 cp s3://<バケット>/big - | aws s3 cp - s3://<アクセスポイントのエイリアス>/ref --expected-size 6442450944
rclone check <ローカルのディレクトリ> "ap:<エイリアス>/<接頭辞>" --include 64m.bin -vv
aws s3api create-multipart-upload --bucket <アクセスポイントのエイリアス> --key <キー>
aws s3api abort-multipart-upload --bucket <アクセスポイントのエイリアス> --key <キー> --upload-id <アップロード ID>
```
