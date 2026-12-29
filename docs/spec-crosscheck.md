# 仕様と観測の突き合わせ

🌐 **言語**: **日本語** | [English](spec-crosscheck.en.md)

> **この文書の範囲**: このリポジトリの記録と手順書が前提にしている仕様を、AWS の一次情報（ユーザーガイド、API リファレンス）と照らし、実機の観測が文書と一致するかを 1 行ずつ書きます。数値は写さず、ページへのリンクにします。各ページは 2026-12-25 に全文を読みました。

読者が使うときは、自分の設計が前提にする行を探し、「一次情報」の列のページを読み直してから判断します。「一致」の列は、この構成（ap-northeast-1、第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、UNIX セキュリティスタイルのボリューム）で各操作を 1 回実行した結果との比較です。

## 照らした一次情報

| 略称 | ページ |
|---|---|
| 対応表 | [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html) |
| 制約 | [Access points restrictions and limitations](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-point-for-fsxn-restrictions-limitations-naming-rules.html) |
| 作成 | [Creating access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/create-access-points.html) |
| トラブルシューティング | [Troubleshooting S3 access point issues](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/troubleshooting-access-points-for-fsxn.html) |
| Quotas | [Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) |
| Performance | [Performance](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/performance.html) |
| CopyObject | [S3 API リファレンスの CopyObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html) |

## 突き合わせの表

| 文書の記述 | 一次情報 | この Spoke の観測 | 一致 |
|---|---|---|---|
| 条件付き書き込みは使えない | 対応表 | `aws s3 cp --no-overwrite` が `NotImplemented`。1 MiB は `PutObject` で、20 MiB は `CompleteMultipartUpload` で失敗（[2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)） | 一致 |
| ストレージクラスは `FSX_ONTAP` だけ | 対応表 | rclone のバケットからのサーバー側コピーが `STANDARD` を送って `InvalidStorageClass`。`FSX_ONTAP` の指定で成功（[サーバー側コピー](server-side-copy.md)） | 一致 |
| ETag は MD5 ではない | 対応表 | 既定の `rclone check` がハッシュを比べられなかった（[2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md)） | 一致 |
| チェックサムはボリュームに保存されず、応答にも返らない | 対応表 | 測っていない（理由: 範囲外）。内容の一致は NFS でハッシュを取って確かめている | 未測定 |
| 未完了のパートは、ボリュームの `StorageUsed` に含まれず、ファイルシステムの `StorageUsed` に含まれる | 対応表 | パートの送信の前後で、ボリュームの `df` は変わらなかった（[2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。ファイルシステムの使用量に現れた（[2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md)） | 一致 |
| 未完了のパートは、ボリュームのバックアップに含まれない | 対応表 | 測っていない（理由: 範囲外） | 未測定 |
| Lifecycle は使えない | 対応表 | 未完了のアップロードを一覧して中止するスクリプトで代えた（[2026-12-21](../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md)）。Lifecycle の設定の要求そのものは送っていない | 未測定 |
| `CopyObject` は、バケットとアクセスポイントの間、アクセスポイント同士で、同じリージョンの中だけ | 対応表 | バケットからアクセスポイントのコピーが成功。アクセスポイントからバケットのコピーは 2026-11-27 に成功したが、2027-01-01 の再実行で `AccessDenied`（[サーバー側コピー](server-side-copy.md)、[2027-01-01 の記録](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)） | アクセスポイントをコピー元にする向きは、日付で結果が変わった |
| 1 回の `CopyObject` でコピーできる大きさには上限があり、超えるものは `UploadPartCopy` を使う | CopyObject | s5cmd の上限を超えるコピーが `InvalidRequest`。`aws s3 cp` と rclone はマルチパートで成功（[2026-11-27](../benchmarks/records/2026-11-27-client-tools-additional.md)、[2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md)） | 一致 |
| ONTAP の版に下限がある | 制約 | このファイルシステムは `version` で下限より新しい版（[2026-12-25 の CLI の記録](../benchmarks/records/2026-12-25-ontap-cli-prerequisite-commands.md)） | 一致 |
| ボリュームにジャンクションパスが要る | 作成、トラブルシューティング | `volume show -fields junction-path` で確かめられる。ジャンクションパスのないボリュームは `-`（2026-12-25 の CLI の記録） | 確認方法を確認 |
| SVM で S3 プロトコルが許可されている必要がある | トラブルシューティング | `vserver show -fields allowed-protocols,disallowed-protocols` で確かめられる（2026-12-25 の CLI の記録） | 確認方法を確認 |
| ファイルシステムユーザーを解決できるかは `show-creds` で確かめる | トラブルシューティング | 文書の形のまま admin 権限で実行すると `"access-check" is not a recognized command`。advanced 権限で成功（2026-12-25 の CLI の記録） | 文書に権限の記載がない |
| 要求量がファイルシステムの処理能力を超えると、`503 Slow Down` や `Service Unavailable` になる | トラブルシューティング | ボリュームの空きが足りないときも、完了の段階で `ServiceUnavailable` になった。空きを作って同じアップロード ID で完了をやり直すと成功したので、要求量ではなく空きの不足が原因と判断した（[2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)） | 文書にない場面での観測 |
| アクセスポイントを使うと、ファイルシステムあたりのボリューム数の上限が下がる | [Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) | 測っていない（理由: 範囲外）。値と HA ペア数ごとの違いは Quotas の「Maximum number of volumes」の行にある | 未測定 |
| スループットキャパシティごとのネットワークとディスクの基準値とバースト | Performance | 性能は測っていない（理由: 範囲外。どの記録も成否の確認）。この構成の値は、Performance の「第 1 世代 Single-AZ、ほかのリージョン」の表の 128 MBps の行にある | 未測定 |
| object store server のある SVM には、アクセスポイントを付けられない | 上の 6 ページには書かれていない。Adoption-Playbook の制約ノートの記述 | 専用の SVM で、object store server があると `FAILED`（理由のメッセージが既存のサーバーの削除を求める）、消すと `AVAILABLE`。失敗は作成の応答ではなく、そのあとの状態に出た（[2026-12-25 の object store server の記録](../benchmarks/records/2026-12-25-object-store-server-svm-check.md)） | 一致（AWS の文書には記載がない） |

## 一致しなかった行の扱い

「文書に権限の記載がない」と「文書にない場面での観測」の 2 行は、AWS の文書の記述が誤っているという意味ではありません。文書が書いていない条件を、実機で見つけたという意味です。手順書とブログでは、`show-creds` の前に `set -privilege advanced` を書き、`ServiceUnavailable` を見たら、要求量と空きの両方を確かめるように書いています。

## 更新のしかた

新しい記録を足したら、その記録が前提にした仕様の行をこの表に足すか、既存の行の「この Spoke の観測」を更新します。一次情報のページを読み直した日が変わったら、冒頭の日付を直します。手順は [docs/agent/primary-sources.md](agent/primary-sources.md) にあります。
