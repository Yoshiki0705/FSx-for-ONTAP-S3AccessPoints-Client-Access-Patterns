# ベンチマーク

🌐 **言語**: **日本語** | [English](README.en.md)

> **実機の実行には承認が要ります**: 実機での測定は費用が発生します。実行する前に、手順書の費用の見積もりと後片付けの手順を確認し、費用の上限を決めてください。このリポジトリの測定では、上限を 20 USD にして、承認を得てから手動で実行しました。CI では実行しません。

## 方針

- 記録は [docs/templates/benchmark-record.md](../docs/templates/benchmark-record.md) の環境欄を埋めたものを `records/` に置きます。読んでいない項目は、空欄にせず「読んでいない」と書きます。
- 測定値は、サンプル測定か本番見積りかを明記します。既定はサンプル測定です。
- 撤去で消える証跡（バケットの中身、使い捨てボリューム上のファイル）は、撤去の前に `records/` へ退避します。

## 実機の測定と記録

実機の測定は、[実機確認の手順書（stage3-runbook.md）](stage3-runbook.md)に従います（`stage3` は、実際の FSx for ONTAP にアクセスポイントを作って測る段階の呼び名です）。手順書のスクリプト（`scripts/stage3-setup.sh`、`stage3-measure.sh`、`stage3-export-evidence.sh`、`stage3-teardown.sh`）は、既定では何も作らない dry run で、`--execute` を付けたときだけ検証用のリソースを作ります。手順書のスクリプトに含まれない確認（2026-11-27 以降の追加の確認と、Transfer Family、File Mover Express、rclone mount、s5cmd の多数のファイルの取り込み、ほかのクラウドからのコピー）は、記録の操作の表が手順です。

実施した測定は、[`records/`](records/) にあります。日付順に次のとおりです。

- 2026-11-24: [AWS CLI、s5cmd、rclone、Mountpoint の基本の操作とサーバー側コピー](records/2026-11-24-client-tools-stage3.md)
- 2026-11-27: [ボリュームからバケットへのコピー、6 GiB、NFS 4.1 との併用、アクセスポイントの作り分け](records/2026-11-27-client-tools-additional.md)
- 2026-11-30: [`force_path_style = true`、`rclone check`、6 GiB の取得とアップロード、完了していないマルチパートと使用量](records/2026-11-30-client-tools-followup.md)
- 2026-12-05: [Transfer Family の SFTP と AWS CLI 2.43.2](records/2026-12-05-transfer-family-and-awscli-2-43-2.md)
- 2026-12-06: [s5cmd、rclone、rclone mount、File Mover Express](records/2026-12-06-client-tools-aggregation.md)
- 2026-12-06: [権限の異なるファイルシステムユーザーでの上書き](records/2026-12-06-overwrite-permission-pcuser.md)
- 2026-12-06: [Mountpoint 1.25.0 ほか、測っていなかった項目の再確認](records/2026-12-06-unmeasured-items-recheck.md)
- 2026-12-21: [ほかのクラウドからのコピーと、完了していないアップロードの片付け](records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md)
- 2026-12-24: [クライアントが送る要求の確認（AWS に接続しない）](records/2026-12-24-client-request-check.md)
- 2026-12-25: [`rclone sync` の削除、容量不足の復旧、同時更新、リモートを分けたコピーの実機確認](records/2026-12-25-sync-capacity-concurrency-checks.md)
- 2026-12-25: [アクセスポイントの前提を確かめる ONTAP CLI コマンドの実機確認](records/2026-12-25-ontap-cli-prerequisite-commands.md)
- 2026-12-25: [ONTAP の object store server がある SVM へのアクセスポイントの取り付けの実機確認](records/2026-12-25-object-store-server-svm-check.md)

## スクリプト

`scripts/run_benchmark.py` は、既定で何も接続しない dry run です。`make bench-dry-run` で実行できます。実機に接続して測るのは、上の手順書のスクリプトです。
