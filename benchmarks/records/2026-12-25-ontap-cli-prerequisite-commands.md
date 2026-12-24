# 2026-12-25 アクセスポイントの前提を確かめる ONTAP CLI コマンドの実機確認

🌐 **言語**: **日本語** | [English](2026-12-25-ontap-cli-prerequisite-commands.en.md)

> **区分**: サンプル測定です。1 つのファイルシステムで、読み取りだけのコマンドを実行し、コマンドが受け付けられるか、出力の形、必要な権限を記録しました。リソースは作っていません。ファイルシステム、SVM、ノード、ボリュームの名前と IP アドレスは伏せています。

アクセスポイントを作る前の確認として、ブログと手順書が挙げる ONTAP CLI のコマンドを、書いた形のまま実行しました。照らした一次情報は、AWS の [Troubleshooting S3 access point issues](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/troubleshooting-access-points-for-fsxn.html)、[Creating access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/create-access-points.html)、[Access points restrictions and limitations](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-point-for-fsxn-restrictions-limitations-naming-rules.html) です（3 ページとも 2026-12-25 に全文を読みました）。

## 環境欄

| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261225-cli |
| 測定日 | 2026-12-25（日本時間） |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 既存の検証用ファイルシステム（第 1 世代 `SINGLE_AZ_1`、スループット容量 128 MBps、SSD 1,024 GiB）。SVM は 5 つ |
| ONTAP バージョン | `version` の出力で 9.19.1P4D3 |
| S3 Access Points の設定 | このファイルシステムに、アクセスポイントが 9 つ付いている（`aws fsx describe-s3-access-point-attachments`）。今回は作成も変更もしていない |
| クライアント | 手元の端末から、同じ VPC で既に動いていた EC2 を経由して、Session Manager のポート転送で管理エンドポイントの SSH に接続した。ユーザーは `fsxadmin`。パスワードは、ファイルシステムの ID のタグが付いた Secrets Manager のシークレットから読み、端末の外に出していない |
| ツールと版 | OpenSSH クライアント（macOS）、ONTAP CLI |
| オブジェクトサイズ | 該当なし |
| 並列度 | 1 セッション |
| 繰り返し回数と集計 | 各コマンド 1 回。集計なし |
| 測定区分 | サンプル測定 |
| 結果 | 下の表 |
| 再現手順 | 下の表のコマンドを、`fsxadmin` で順に実行する |
| 後片付け | ポート転送のセッションを終了し、Session Manager の自分のセッションが残っていないことを確かめた。作成したリソースはない |

## 結果

| コマンド（書いた形） | 権限 | 結果 |
|---|---|---|
| `version` | admin | 受け付けた。ONTAP の版が 1 行で出た |
| `vserver object-store-server show` | admin | 受け付けた。object store server を持つ SVM が 1 つ表示された |
| `vserver show -fields allowed-protocols` | admin | 受け付けた。5 つの SVM すべてに `s3` が含まれていた |
| `vserver show -vserver <SVM> -fields allowed-protocols,disallowed-protocols` | admin | 受け付けた（トラブルシューティングのページの形） |
| `volume show -fields junction-path` | admin | 受け付けた。ジャンクションパスのないボリュームは `-` と表示された |
| `vserver services name-service ns-switch show -vserver <SVM>` | admin | 受け付けた。`passwd` と `group` の参照先が表示された |
| `vserver services access-check authentication show-creds -node <ノード> -vserver <SVM> -unix-user-name root -show-partial-unix-creds true` | admin | `Error: "access-check" is not a recognized command` |
| 同上 | advanced（`set -privilege advanced`） | 受け付けた。`UNIX UID: root`、`GID: daemon` が出た。トラブルシューティングのページが示す成功例と同じ形 |

- `show-creds` は、advanced 権限でしか受け付けられませんでした。トラブルシューティングのページは、このコマンドを `fsxadmin` で実行すると書いていますが、権限のレベルは書いていません（2026-12-25 に読んだ版）。実行する前に `set -privilege advanced` を入れ、終わったら `set -privilege admin` に戻します。
- object store server を持つ SVM には、アクセスポイントが 1 つも付いていませんでした。アクセスポイントが付いているのは、ほかの 3 つの SVM のボリュームです。Adoption-Playbook の制約ノートは、object store server のある SVM にはアクセスポイントを付けられないと書いています。今回の構成はこの記述と食い違いませんが、付けられないことを確かめたわけではありません。この制約は、照らした 3 ページには書かれていませんでした。

## 測っていないこと

- object store server を持つ SVM のボリュームに、アクセスポイントを付ける操作（理由: 範囲外。その SVM は共有の検証環境で使われていて、アクセスポイントの作成がその SVM の ONTAP の S3 の設定に影響するかを、事前に確かめられていない）。
- SMB の利用者（`-win-name`）での `show-creds`（理由: 範囲外。この確認のアクセスポイントは、UNIX のユーザーで作っている）。

## 参照

- [2026-12-25 の `rclone sync` の削除、容量不足の復旧、同時更新、リモートを分けたコピーの記録](2026-12-25-sync-capacity-concurrency-checks.md)
- [仕様と観測の突き合わせ](../../docs/spec-crosscheck.md)
