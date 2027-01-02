# 2026-12-25 ONTAP の object store server がある SVM へのアクセスポイントの取り付けの実機確認

🌐 **言語**: **日本語** | [English](2026-12-25-object-store-server-svm-check.en.md)

> **区分**: サンプル測定です。この確認のためだけに SVM とボリュームを作り、同じボリュームにアクセスポイントを 3 回付けて、状態とメッセージを記録しました。各操作は 1 回です。性能は測っていません。ID、アカウント ID、エイリアス、IP アドレスは伏せています。

Adoption-Playbook の制約ノートは、同じ SVM に ONTAP の object store server があるとアクセスポイントの取り付けが失敗すると書いています。この制約は、AWS の FSx for ONTAP ユーザーガイドのアクセスポイントの節（対応表、制約、作成、トラブルシューティング）には見つかりませんでした（2026-12-25 に全文を読んだ版）。共有の SVM を変えずに確かめるため、専用の SVM で、object store server がない状態（対照）とある状態を比べました。

## 環境欄

| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261225-objstore |
| 測定日 | 2026-12-25（日本時間） |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 既存の検証用ファイルシステム（第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、IPv4）。この確認のためだけに、SVM を 1 つ（ルートボリュームは UNIX セキュリティスタイル、AD に参加しない）と、その SVM に 1 GiB の UNIX セキュリティスタイルのボリューム（ジャンクションパスあり、ストレージ効率化なし）を作り、撤去で削除した。作成前の SVM は 5 つで、[Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) が示すこの構成の SVM の上限に、確認の間だけ達した |
| ONTAP バージョン | 9.19.1P4D3（`version`） |
| S3 Access Points の設定 | インターネット起点、ファイルシステムユーザーは UNIX の `root`、アクセスポイントのポリシーなし。同じボリュームに 1 つずつ、3 回付けた |
| クライアント | 手元の端末（AWS CLI）。ONTAP CLI は、同じ VPC で既に動いていた EC2 を経由した Session Manager のポート転送で、`fsxadmin` で実行した |
| ツールと版 | AWS CLI v2、ONTAP CLI |
| オブジェクトサイズ | 6 バイト（対照の `PutObject`） |
| 並列度 | 1 |
| 繰り返し回数と集計 | 各操作 1 回。集計なし |
| 測定区分 | サンプル測定 |
| 結果 | 下の表 |
| 再現手順 | 下の表の順に実行する |
| 後片付け | アクセスポイント 3 つ、ボリューム、SVM を削除し、describe で読み戻した。ファイルシステムの SVM は 5 つに戻り、この確認のタグを付けたリソースは 0 件 |

## 結果

| 順 | 操作 | 結果 |
|---|---|---|
| 1 | 新しい SVM で `vserver show -fields allowed-protocols,disallowed-protocols` と `vserver object-store-server show -vserver <SVM>` | `s3` は許可済み。object store server は `There are no entries matching your query.` |
| 2 | 対照: アクセスポイントを付ける | 21 秒で `AVAILABLE`。`PutObject` と `ListObjectsV2` が成功 |
| 3 | 2 のあとに `vserver object-store-server show -vserver <SVM>` | admin 権限でも advanced 権限でも `Error: show failed: not authorized for that command` |
| 4 | アクセスポイントを外したあとに、同じ `show` | `There are no entries matching your query.` |
| 5 | `vserver object-store-server create -vserver <SVM> -object-store-server <FQDN> -is-http-enabled true -is-https-enabled false` | 作成できた（`status-admin` は `up`）。名前を FQDN にしないと `A valid object server name must be a fully qualified domain name.` で拒否された |
| 6 | 5 の状態でアクセスポイントを付ける | API の呼び出しは成功し、42 秒後に `FAILED`。理由は `Amazon FSx is unable to create an S3 access point because of an existing ONTAP object storage server on SVM <SVM ID>. Please delete the existing s3 server and retry.` | <!-- allow:naming: verbatim error message -->
| 7 | 失敗したアクセスポイントを外し、`vserver object-store-server modify -status-admin down` のあと `vserver object-store-server delete` | 削除できた。`show` は `no entries` |
| 8 | もう一度アクセスポイントを付ける | 21 秒で `AVAILABLE`。直後の `ListObjectsV2` は `ServiceUnavailable`（reached max retries: 2）で、約 1 分後の再実行で成功した |

- object store server がある SVM では、アクセスポイントの取り付けが `FAILED` になりました。理由のメッセージは、既存の object store server を消して再試行するよう求めます。消すと、同じボリュームに付けられました。Adoption-Playbook の制約ノートの記述と一致します。
- 失敗は、`create-and-attach-s3-access-point` の応答ではなく、そのあとの状態（`Lifecycle` と `LifecycleTransitionReason`）に出ました。作成の応答だけで成功と判断しないでください。
- アクセスポイントを付けると、その SVM の `vserver object-store-server show` は `not authorized for that command` になり、外すと `no entries` に戻りました。FSx for ONTAP が、`fsxadmin` からは見えない object store server をその SVM に作っていると考えています（ONTAP の内部は確かめていない）。この結果から、SVM を指定しない `vserver object-store-server show` に出る SVM は、利用者が作った object store server を持つ SVM で、アクセスポイントを付けられない SVM と読めます。
- 8 の直後の `ServiceUnavailable` は 1 回だけの観測です。2 の対照では、`AVAILABLE` の直後の要求が成功しました。`AVAILABLE` の直後に失敗したら、時間を置いて再試行します。

## 測っていないこと

- HTTPS を有効にした object store server、AD に参加した SVM、第 2・第 3 世代のファイルシステム（理由: 範囲外）。
- アクセスポイントが付いている SVM に、あとから object store server を作る操作（理由: 範囲外。管理用の object store server と同じ種類の資源を作ることになり、既存のアクセスポイントへの影響を事前に確かめられない）。

## 参照

- [2026-12-25 の ONTAP CLI の前提コマンドの記録](2026-12-25-ontap-cli-prerequisite-commands.md)
- [仕様と観測の突き合わせ](../../docs/spec-crosscheck.md)
