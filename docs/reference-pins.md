# 参照の固定（Reference pins）

このリポジトリは、Playbook 配下の Spoke の 1 つです。Playbook と Serverless-Patterns は、文書全体から参照するので、固定の方式がそれぞれ違います。そのほかの Spoke は、[設計・構築・運用の入口](workload-entry.md)からだけ参照し、コミット SHA で固定します（下の「入口から参照する Spoke」）。固定した値は、このファイルの 1 か所だけに書きます。他の文書やワークフローに値を書くときは、`make drift` の `check_pins` がこのファイルの値と照合します。

| 参照先 | 役割 | 固定の方式 |
|---|---|---|
| [FSx-for-ONTAP-Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook)（以下 Playbook） | 全体の入口。FSx for ONTAP のコア仕様のうち、他サービスとの選定に影響するもの、S3 Access Points の仕様と上限、横断の規約を持つ | コミット SHA（Playbook にはリリースタグがない） |
| [FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns)（以下 Serverless-Patterns） | このリポジトリの兄弟の Spoke。後続のサーバーレス処理の実装を持つ | リリースタグ |

## 固定している値

Playbook pinned commit: `4ab21687cc628d6d17ffc04811b84e813f1bdddb`
Serverless-Patterns pinned tag: `v10.0.0-portal-line-icons-and-deps`
Serverless-Patterns pinned commit: `7fe6ee62366aff0e7b944bc8eb719f872c95b477`

| 項目 | 値 |
|---|---|
| Playbook の固定コミットの確認日 | 2027-01-01（日本時間）。`origin/main` の先頭と一致することを確認 |
| Serverless-Patterns のタグの作成日 | 2026-11-11（`git tag --sort=-creatordate` で確認） |
| Serverless-Patterns の固定を確認した日 | 2026-11-21（日本時間） |
| 比較方法 | 文字列の一致のみ。版の大小では比較しない |
| 互換性マトリクスの「固定した Playbook コミット」列 | 上の Playbook のコミット SHA の先頭 12 桁 |

リンクは次の形で書きます。`blob/main/` は使いません。

- Playbook: `https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/<固定コミットの 40 桁>/<パス>`
- Serverless-Patterns: `https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns/blob/<固定タグ>/<パス>`

Issue の起票用リンク（`issues/new?template=...`）は文書ではないので固定の対象外です。

## 入口から参照する Spoke
[設計・構築・運用の入口](workload-entry.md)が参照する Spoke です。リンクは `blob/<下のコミットの 40 桁>/<パス>` の形で書きます。値はこの節の行だけに書き、`check_pins` が入口とそのほかの文書のリンクを照合します。`make drift-pins` は、固定したコミットの実在と、入口が挙げるパスの実在を確かめます。
Spoke pinned commit: FSx-for-ONTAP-Cyber-Resilience-Patterns `ef088998509f5da335cfaffd11377519d7e71bc1`
Spoke pinned commit: FSx-for-ONTAP-Lakehouse-Integrations `f40466007701876965e6a7b9edc1387f6f5bf675`
Spoke pinned commit: FSx-for-ONTAP-Observability-integrations `0c4397160d208e753c909a0ae4b5fc819d855e2a`
Spoke pinned commit: S3-Burst-on-ONTAP-Files `31b4e267c28860341787b5695592b6beaf6f52b6`
Spoke pinned commit: FSx-for-ONTAP-App-Modernization-Patterns `6eaf78ce74d3340478e0578a45a2e5023c659e04`
Spoke pinned commit: FSx-for-ONTAP-Container-Datastore-Patterns `1cf5128b0df16bd6673e51b8aadeb5ca4e445f3d`
Spoke pinned commit: ONTAP-Edge-to-Cloud-AI `46dd85970b85273bb9d958d7adb2a5f38c2e2f42`
Spoke pinned commit: VMware-Migration-EC2-ONTAP `3a7bf1becb3b110543ef1b7e845c2fe2effad7f0`
| 項目 | 値 |
|---|---|
| 固定を確認した日 | 2027-01-01（日本時間）。各リポジトリの `origin/main` の先頭 |
| 追従の手順 | 入口が挙げるパスの文書だけについて差分を読み、移動と削除を直し、値を 1 つのコミットで更新する。リンク先の主張を、このリポジトリの文書へ写さない |
## 固定の追従手順

新しい固定先ができたときだけ行います。Playbook は `main` が進み続けるため、追従の時期は利用者が決めます。

1. 旧固定と新固定の差分を、このリポジトリが参照している文書だけについて読む（`git diff <旧> <新> -- <参照している文書>`）。
2. 参照先が移動または削除されていれば、リンクを直す。
3. S3 Access Points の仕様や上限が変わっていれば、影響を受ける互換性マトリクスの行を特定し、再確認が済むまで `stale` として扱う。
4. このファイルの値を更新し、全リンクを一括で置換する。この変更は 1 つのコミットにまとめる（戻すときは `git revert`）。
5. `make drift` を通す。ネットワークを使う `make drift-pins` で、固定先の実在と記録の一致を確認する。
6. 下の更新履歴に 1 行足す。参照先の文書に変更がなかった場合も、差分を読んだ記録を残す。

## 更新履歴

| 日付（日本時間） | 参照先 | 固定 | 差分の確認 |
|---|---|---|---|
| 2026-11-21 | Serverless-Patterns | `v10.0.0-portal-line-icons-and-deps` | 初回の固定。比較対象の旧タグなし |
| 2026-11-22 | Playbook | `038fef7fb6ad` | 初回の固定。比較対象の旧コミットなし。参照元の定義を Playbook 起点の 3 層へ変更した |
| 2026-11-25 | Playbook | `a4c8367f9172` | `038fef7fb6ad` から更新。参照している 4 文書（`AGENTS.md`、`docs/agent/domain-knowledge.md`、制約ノート、`docs/ja/evidence-policy.md`）の差分を読んだ。移動・削除なし。リンクしている制約ノートの見出しは 1 つ変わり（対応表の節）、同一 Access Point 内に限ったコピーの節がバケットとの間のサーバー側コピーの節に置き換わった。リンク先のアンカー（`パターンごと成立しない-4-つの不在`）は存続。サイズ上限・ボリューム数上限の値に変更なし。互換性マトリクスの行を `stale` にする変更なし |

| 2026-12-04 | Playbook | `37146bade70b` | `a4c8367f9172` から更新。参照している文書の差分を読んだ。移動・削除なし。リンクしている制約ノートは、文言の整理とコピーの節の補足だけで、サイズ上限・ボリューム数上限の値に変更なし。互換性マトリクスの行を `stale` にする変更なし。新たに参照する Playbook のノートは、SMB の測定（`s3-access-points-write-read-over-nfs-versions.md`）と、アップロードのサイズ境界を含む制約ノートの節 |
| 2026-12-04 | Playbook | `a65f59f91ec2` | `37146bade70b` から更新。参照している 6 文書（`AGENTS.md`、`docs/agent/domain-knowledge.md`、制約ノート、サーバー側コピーの利用場面のノート、SMB の測定ノート、`docs/ja/evidence-policy.md`）は、2 つの固定の間で差分なし。移動・削除なし。互換性マトリクスの行を `stale` にする変更なし。新たに参照するのは、検証結果の所在を案内する索引ページ（`docs/ja/reference/verification-evidence-locator.md`） |
| 2026-12-05 | Playbook | `8bb4ddc8fff0` | `a65f59f91ec2` から更新。参照している 8 文書のうち、索引ページ（`docs/ja/reference/verification-evidence-locator.md`）だけが変わった（Transfer Family の行が、見つからなかった項目から、このリポジトリの実測の記録への案内に変わった）。ほかの 7 文書は差分なし。移動・削除なし。互換性マトリクスの行を `stale` にする変更なし |
| 2026-12-06 | Playbook | `dde6b44aa97b` | `8bb4ddc8fff0` から更新。参照している 8 文書のうち、制約ノートに 32 行の追加（Transfer Family 経由の制約と 1 回の実測の節。削除なし）。ほかの 7 文書は差分なし。移動・削除なし。互換性マトリクスの行を `stale` にする変更なし。新たに参照するのは、その節（このリポジトリの 2026-12-05 の記録を転記している） |
| 2027-01-01 | Playbook | `4ab21687cc62` | `dde6b44aa97b` から更新。参照している 8 文書の差分を読んだ。移動・削除なし。変わった 7 文書は、追加と文言の整理で、サイズ上限・ボリューム数上限の値に変更なし（Quotas の値は AWS のページを読むよう指示する節が `domain-knowledge.md` に増えた）。制約ノートの追加は、Access Point をコピー元、バケットをコピー先とする `CopyObject` と `UploadPartCopy` が、2026-12-21 に 9 条件すべてで `403 AccessDenied` になった観測（[server-side-copy](server-side-copy.md) に注記を足した）、AD に参加した SVM でドメインコントローラーに届かないときの `InvalidBucketState`、Transfer Family での 5.5 GiB のアップロード。互換性マトリクスの行を `stale` にする変更なし。新たに参照するのは、VDI、階層化、性能、コスト、データ保護の各ノートと地図（[入口](workload-entry.md)） |
## English summary

This file is the only place that records the pins. The repository is one Spoke under the Playbook. Playbook links must use `blob/<pinned commit SHA>/` because the Playbook publishes no release tags. Serverless-Patterns links, a sibling Spoke, must use `blob/<pinned release tag>/`. `blob/main/` is never allowed. The matrix column "Pinned Playbook commit" holds the first 12 hex digits of the Playbook SHA. When a pin moves, follow the steps above: read the diff of the referenced documents, fix moved links, mark affected matrix rows `stale`, update the values in one commit, run `make drift` and `make drift-pins`, and add a history row. The other Spokes are linked only from the workload entry page and are pinned by commit SHA in the section "入口から参照する Spoke" (one `Spoke pinned commit: <repository> <40 hex>` line each); `check_pins` rejects a link to any of them that uses another ref.
