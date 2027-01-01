# 選び方: 用途と要件から選ぶ

🌐 **言語**: **日本語** | [English](how-to-choose.en.md)

このページは、クライアントツールを使うと決めたあとに、ツールを用途と要件から選ぶためのページです。S3 API の直接利用、NFS や SMB のマウント、バケットへのコピーなど、アクセスポイントへ通す 5 つの経路のどれを使うかは、先に[ユースケースの経路の選び方](use-cases.md#アクセスポイントへ通す経路の選び方)で決めてください。このページには、選ぶときの軸、用途ごとの検討対象、実機で確かめた失敗の場面を、この順に置きます。どのツールにも制約があり、各選択肢について同じ項目を確認するよう並べます。確認の状況は [互換性マトリクス](compatibility-matrix.md) にあります。実機で確かめたセルは `M`（失敗の確認を含む）、公式ドキュメントにだけ書かれているセルは `D`、確かめていないセルは `C`（未確認）です。3 つの水準の定義は [README の確認水準](../README.md#確認水準)にあります。このページは、ツールの優劣と性能の数値を書きません。

## 選ぶときの軸

次の 5 つの問いに順に答えると、検討するツールが絞れます。各問いの根拠は、下の「実機で確かめた失敗の場面」の表の行です。

1. 書き込みが要るか。要るなら、条件付き書き込み（`If-None-Match`）に頼るコマンドは使えません。`aws s3 cp --no-overwrite` は、ローカルのファイルをアクセスポイントへ上げるときに `NotImplemented` で失敗しました（AWS CLI 2.38.0 と 2.43.2）。
2. ファイルのパスで見せるか、S3 API のままでよいか。パスで見せるアプリには、ボリュームの NFS か SMB のマウントを先に検討します。NFS や SMB で接続できない端末には rclone mount、S3 向けに組んだ Linux の計算環境には Mountpoint for Amazon S3 を検討します。どちらにも実機で失敗した操作があります。rclone mount は、VPC の外の端末からは測っていません。
3. 5 GiB を超えるコピー元のサーバー側コピーが要るか。要るなら、`aws s3 cp` と rclone は成功し、`aws s3api copy-object` と s5cmd は失敗しました（6 GiB、各 1 回）。ただし、コピー元がアクセスポイントの向きは、2027-01-01 に `AccessDenied` になりました（[記録](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)、各 1 回）。使う前に 1 回試してください。
4. 長く運用するか。アクセスポイントは S3 Lifecycle に対応しないので、完了していないマルチパートアップロードは自分で中止します。手順は [AWS CLI の手順書](../patterns/ingest/aws-cli/README.md)にあります。アクセスポイントに設定したファイルシステムユーザー（ONTAP がファイルの権限を評価するときのユーザー）が `pcuser` の場合は、書き込み先のディレクトリのモードで上書きの成否が変わりました（[記録](../benchmarks/records/2026-12-06-overwrite-permission-pcuser.md)）。
5. 商用ツールか。File Mover Express 1.2.0 のアップロードは失敗しました。LucidLink は、Enterprise プランの契約が要るため測っていません（理由: 予算）。


## 用途ごとの検討対象

| 用途 | 検討する群 | 各選択肢で確認する制約 |
|---|---|---|
| コマンドや定期ジョブで大量のデータを移す | 取り込み・転送（AWS CLI、rclone、s5cmd、AWS Transfer Family、File Mover Express） | 認証方式、マルチパートの扱い、再試行の動作、実行場所の要件。ツールごとの利用者の課題と確かめた範囲は[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約) |
| アプリケーションやユーザーにファイルシステムのように見せる | ストリーミング・マウント（Mountpoint for Amazon S3、rclone mount、LucidLink Connect） | 書き込みと削除の可否、整合性の見え方、キャッシュの位置と容量。ファイルのパスを使うアプリには、ボリュームの NFS か SMB のマウントを先に検討する。NFS や SMB で接続できない端末（rclone mount）、S3 向けに組んだ計算環境（Mountpoint）、離れた拠点の編集者（LucidLink Connect）の場合の制約は[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約) |
| AI クライアントからツールとして呼び出す | MCP クライアント（Kiro、Claude Desktop、Microsoft Copilot Studio） | 設定ファイルの置き場所、サーバの起動方式、認証情報の渡し方。AWS のブログが示すのは、Amazon Bedrock AgentCore の MCP ゲートウェイの先で AWS Lambda が読む構成（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） |

バケットとボリュームの間でデータを移すときの選択肢は、サーバー側コピー（AWS CLI で測定。S3 Batch Operations は未実行）と AWS DataSync（AWS DataSync ユーザーガイドの記述、[U18](use-cases.md#出典一覧)）です。読み手がアクセスポイントを直接読めるなら、コピーしません。サーバー側コピーは [docs/server-side-copy.md](server-side-copy.md) にあります。

各群の中でどのツールを使うかは、上の 5 つの問いの答えと、下の失敗の場面の表で、使いたい操作が失敗の行にないかを見て決めます。

## 実機で確かめた失敗の場面

上の軸を決める材料として、選ぶ前に知っておきたい失敗を、ツールごとに同じ形で並べます。各行は 1 構成で 1 回ずつ実行した結果で、記録のない組み合わせは測っていません。コピー元が 5 GiB を超える単一の `CopyObject` が `InvalidRequest` で失敗する結果は、Playbook の[サーバー側コピーのユースケース](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md)にも別の環境の実測があります。表の行は、このリポジトリで測った記録です。「うまくいった形、または測っていないこと」の列は、「成功:」と「未測定:」で始めて書き分けます。ツールの優劣を示す表ではありません。<!-- spoke-checked: invalidrequest, size-boundary, aws-service -->

| ツール | 場面 | 結果 | うまくいった形、または測っていないこと | 記録 |
|---|---|---|---|---|
| AWS CLI | `aws s3 cp --no-overwrite`（ローカルのファイルをアクセスポイントへ。2.38.0 と 2.43.2） | `NotImplemented`。`If-None-Match: *` を付けて送る | 成功: 同じ操作が汎用バケットでは成功。未測定: アクセスポイントでの回避 | [2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-05](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)、[2026-12-24](../benchmarks/records/2026-12-24-client-request-check.md) |
| AWS CLI | `aws s3api copy-object` で、コピー元が 5 GiB を超える場合（6 GiB。バケットからアクセスポイントも、逆向きも） | `InvalidRequest` | 成功: `aws s3 cp`（マルチパートのコピー） | [2026-11-27](../benchmarks/records/2026-11-27-client-tools-additional.md)、[2026-12-06 再確認](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
| AWS CLI | 20 GiB のボリュームに 6 GiB のファイルを残したまま、別の 6 GiB のオブジェクトをマルチパートでアップロード | 完了の段階で失敗（2 回。`ServiceUnavailable`、`InsufficientCapacity`）。後者のメッセージは、ファイルシステムの最大容量に達したと言う | 成功: 残した 6 GiB のファイルを消したあと。2 GiB のボリュームで測り直すと、ボリューム不足で `ServiceUnavailable` になり、ファイルを消してから同じアップロード ID で完了を再実行すると成功した（各 1 回）。未測定: 2026-11-30 の `InsufficientCapacity` の原因 | [2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md)、[2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md) |
| AWS CLI | 完了していないマルチパートアップロード（アクセスポイントは S3 Lifecycle に対応しない） | アクセスポイントに残り、パートはファイルシステムの使用量に数えられた（ボリュームの使用量には出ない） | 成功: [スクリプト](../patterns/ingest/aws-cli/abort-incomplete-uploads.sh)で一覧し、`--apply` で中止すると、一覧から消えた（2 件）。未測定: 領域が戻る時期（中止の 23 分後まで読んで分からなかった） | [2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md)、[2026-12-06 再確認](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)、[2026-12-21](../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md) |
| AWS CLI（`s3api put-object`） | ファイルシステムユーザーが `pcuser` のアクセスポイントで、`root` 所有のファイルを上書き、または新規作成 | 書き込み先のディレクトリのモードが 755 のときは `AccessDenied` | 成功: モード 777 のディレクトリ。1777 のディレクトリでは、所有者が UID 65534 のファイルだけ上書きできた | [2026-12-06 `pcuser`](../benchmarks/records/2026-12-06-overwrite-permission-pcuser.md)、[2026-12-06 再確認](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
| s5cmd | 6 GiB のサーバー側コピー（バケットからアクセスポイントも、逆向きも） | `InvalidRequest`（コピー元が 5 GiB を超える）。バケットからアクセスポイントでは、CloudTrail に `CopyObject` が 1 回 | 成功: 256 MiB のコピー。5 GiB を超えるコピーは、`aws s3 cp` か rclone なら成功した（6 GiB、各 1 回）。未測定: s5cmd 自体での回避 | [2026-11-27](../benchmarks/records/2026-11-27-client-tools-additional.md)、[2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md)、[2026-12-06 再確認](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
| rclone | サーバー側コピー（バケットからアクセスポイント、256 MiB）。ストレージクラスの指定なし | `InvalidStorageClass`。コピー元のクラス `STANDARD` を付けて送る | 成功: `--s3-storage-class FSX_ONTAP` を付けたとき | [2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-24](../benchmarks/records/2026-12-24-client-request-check.md) |
| rclone | サーバー側コピー（アクセスポイントからバケット、256 MiB）。ストレージクラスの指定なし | `InvalidArgument: FSX_ONTAP is not allowed` | 成功: `--s3-storage-class STANDARD` を付けたとき（2026-11-27）。2027-01-01 に AWS CLI で同じ向きのコピーを再実行したところ `AccessDenied`（rclone では再実行していない） | [2026-11-27](../benchmarks/records/2026-11-27-client-tools-additional.md)、[2027-01-01](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md) |
| rclone | `rclone check`（既定。ローカルの 251 ファイルとアクセスポイントの比較） | ハッシュを比べられず、251 件が `hashes could not be checked`。`0 differences` は中身の一致を示さない | 成功: `--size-only` で 251 件のサイズの一致を確かめた。中身は NFS で SHA-256 を求めて確かめた | [2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.md)、[2026-12-06 集約](../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| rclone | `rclone sync`（ローカルのディレクトリからアクセスポイントへ） | 転送元にないファイルを転送先から削除する。ローカルで消した 1 ファイルが、転送先でも消えた | 成功: `copy` は転送先を削除しない。`sync` は NFS で書かれたファイルも消し、`--dry-run` はそれを削除対象に出した | [2026-12-06 集約](../benchmarks/records/2026-12-06-client-tools-aggregation.md)、[2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md) |
| Mountpoint for Amazon S3（1.24.0、1.25.0） | 既定のフラグでの、上書き、追記、削除 | `Operation not permitted` | 成功: `--allow-overwrite --allow-delete` を付けたときの上書きと削除 | [2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-06 再確認](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
| Mountpoint for Amazon S3（1.24.0、1.25.0） | 名前の変更と追記（`--allow-overwrite --allow-delete` を付けても） | 名前の変更は `Function not implemented`、追記は `Operation not permitted` | 未測定: 回避。Mountpoint の文書は、どちらも S3 Express One Zone のディレクトリバケットだけが対象と書く | [2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-12-06 再確認](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
| rclone mount | シンボリックリンクの作成（`--vfs-cache-mode writes`） | `Input/output error`（`--links` なし） | 未測定: `--links` を付けた場合 | [2026-12-06 集約](../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| rclone mount | `chmod 600` | コマンドは成功するが、NFS から見たモードは 644 のまま | 未測定: NFS 側でモードを設定する案 | [2026-12-06 集約](../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| AWS Transfer Family（SFTP） | `rename`、既存ファイルへの追記 | `Operation unsupported`。一時名でアップロードしてからの `rename` も失敗し、一時名のファイルが残った | 成功: アップロード、取得、削除、ディレクトリの作成、既存のキーへの上書き | [2026-12-05](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) |
| AWS Transfer Family（SFTP） | VPC 起点のアクセスポイントへの一覧とアップロード。インターネット起点に `aws:SourceVpc` の拒否を付けた場合 | どちらも `Permission denied` | 成功: ポリシーなしのインターネット起点（5.5 GiB のアップロードを含む） | [2026-12-05](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)、[2026-12-06 再確認](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md) |
| File Mover Express 1.2.0 | アップロード（1 MiB、100 MiB） | `InvalidStorageClass`。設定の `storageClass` を 3 通りに変えても同じ | 成功: ダウンロード。未測定: アップロードの回避 | [2026-12-06 集約](../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| LucidLink Connect、LucidLink のファイルスペース | 手元の端末からの利用 | 測っていません（理由: 予算。Enterprise プランの契約が要るため） | 未測定: 利用者が手元で記入するチェックリストが [checklists/vendor](../checklists/vendor) にあります。 | — |

## 次に読む文書

状況ごとに、次に開く文書は次のとおりです。

- ツールを決めた: 設定手順は[ツール別の手順書の一覧](../patterns/README.md)にあります。
- 使うツールで何を確かめ、何が制約かを知りたい: [ツールごとの確認結果](tool-results.md)にあります。
- 操作ごとの確認水準を引きたい: [互換性マトリクス](compatibility-matrix.md)にあります。
- バケットとボリュームの間でデータを移したい: [サーバー側コピー](server-side-copy.md)にあります。
- 使いたい AWS サービスにツールが関わるかを知りたい: [連携先の一覧](integrations-map.md)にあります。
