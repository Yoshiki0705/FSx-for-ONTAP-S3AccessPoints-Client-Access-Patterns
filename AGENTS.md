# AGENTS.md

> このリポジトリで作業する AI コーディングエージェント向けの指示です。着手前に必要な最小限だけを書き、詳細は `docs/agent/` にあります。

## 概要

FSx for ONTAP の S3 Access Points をクライアントツールから使うときの手順、チェックリスト、測定記録、互換性マトリクスを持つリポジトリです。全体の入口は Adoption-Playbook（以下 Playbook）で、S3 Access Points の仕様と上限、他サービスとの選定に影響する FSx for ONTAP のコア仕様は Playbook が持ち、ここには複製しません。このリポジトリは、Playbook を入口とする Spoke（テーマごとに分けた別リポジトリ）の 1 つです。FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns（以下 Serverless-Patterns）は、後続のサーバーレス処理の実装を持つもう 1 つの Spoke です。参照の固定は [docs/reference-pins.md](docs/reference-pins.md) に書きます。文書全体から参照するのは 2 つです（Playbook はコミット SHA、Serverless-Patterns はリリースタグ）。そのほかの Spoke は、[設計・構築・運用の入口](docs/workload-entry.md)からだけ、コミット SHA で参照します。

## 詳細知識の所在

| 作業 | 参照先 |
|---|---|
| VDI、階層化した SMB や NFS、性能、コスト、データ保護、データ活用などの設計、構築、運用を調べる。Playbook と他の Spoke のどこを読むかを決める | [docs/workload-entry.md](docs/workload-entry.md)（手順は [docs/agent/cross-spoke-navigation.md](docs/agent/cross-spoke-navigation.md)）。ワークロードと段階（設計、構築、運用）の表と、問いから行を引く表がある。入口の変更は `make drift` の `check_workload_entry` が検査する |
| FSx for ONTAP の仕様、上限、性能を書く、条件を問われる | [docs/agent/primary-sources.md](docs/agent/primary-sources.md)。[Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) と [Performance](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/performance.html) を、書く前に全文で読む |
| 確認水準（`C` / `D` / `M`）の付け方、数値の扱い | [docs/agent/confirmation-levels.md](docs/agent/confirmation-levels.md) |
| パターン、チェックリスト、記録の雛形の使い方 | [docs/agent/templates-howto.md](docs/agent/templates-howto.md) |
| Playbook に見つけた不足を伝える | [docs/agent/playbook-feedback-flow.md](docs/agent/playbook-feedback-flow.md) |
| 参照の固定（Playbook のコミット、Serverless-Patterns のタグ）の更新 | [docs/reference-pins.md](docs/reference-pins.md) |
| 他のリポジトリで確認済みの結果、未確認と書く前の検索 | [docs/other-results.md](docs/other-results.md) |
| 言語の追加 | [docs/adding-a-language.md](docs/adding-a-language.md) |
| ツール別の手順（`patterns/`）、測定記録（`benchmarks/records/`）の場所 | [README.md](README.md) の「確認した範囲」と「対象ツール」、[patterns/README.md](patterns/README.md) の 12 ツールの表。記録を足したら、README の「確認した範囲」の日付ごとの一覧、CHANGELOG、[llms.txt](llms.txt) の記録の一覧に足す。結果が変わるときは、さらに [docs/tool-results.md](docs/tool-results.md) の表と「使った記録」の段落、[docs/how-to-choose.md](docs/how-to-choose.md) の失敗の場面の表を直す。[docs/use-cases.md](docs/use-cases.md) と [docs/integrations-map.md](docs/integrations-map.md) の冒頭の「区分」にある記録の範囲（日付）も直す |
| 実機ベンチマーク | [benchmarks/README.md](benchmarks/README.md) |
| ベンダーの「できない」を書く、仕様を引く | [Playbook の証拠の方針](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/evidence-policy.md)、[Playbook の技術主張の書き方](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/agent/domain-knowledge.md) |
| Playbook 全体の規約（命名、中立性、公開安全） | [Playbook の AGENTS.md](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/AGENTS.md) |

命名、ベンダー中立性、公開安全の規約の本体は Playbook 側にあり、ここには写しません。このリポジトリでの機械検査は `scripts/check_naming.py` と `scripts/check_public_safety.py` です。

## 選び方の文書の正本

「選び方」に当たる内容は 3 つの文書に分かれています。どの文書が何の正本かを下の表で決め、文書の本文は「正本」の語をこの表に合わせます。内容を足すときは、正本の側に書き、他の文書にはリンクだけを置きます。

| 内容 | 正本 |
|---|---|
| アクセスポイントへ通す 5 つの経路の向く場面と制約、ネットワーク起点（VPC かインターネット）の選び方 | [docs/use-cases.md](docs/use-cases.md) |
| ツールを選ぶ段階の確認項目（5 つの問い）と、失敗の場面の表 | [docs/how-to-choose.md](docs/how-to-choose.md) |
| 連携先（AWS サービスと製品）から見た入口の選び方 | [docs/integrations-map.md](docs/integrations-map.md) |

## このリポジトリ固有の規則

1. Playbook の数値（上限、サイズ、価格）をこのリポジトリの文書に書き写さない。Playbook の該当節へのリンクにする。Serverless-Patterns の実装に関する記述も同様に、リンクにする。
2. `candidate` のセルと記述に数値を書かない。ツールの版、上限、対応状況は、公式ドキュメントで確認できるまで記憶から書かない。
3. 商用ツールの操作は、利用者の承認なしに実行しない。手動チェックリストは利用者が手元で記入する。
4. 実機ベンチマークは、費用の見込みと後片付けの手順を示して承認を得てから実行する。CI では実行しない。計画に入れる前に、Playbook と AWS の文書が「選ばない」「上級者向け」と書いている構成でないかを、該当ノートを開いて確かめる。該当する構成は測らず、[docs/other-results.md](docs/other-results.md) の「測らない項目と理由」に載せる。
5. 「実施していない」「測っていない」「確認していない」と書く前に、`make spoke-search Q='"語" "語"'` で Playbook と他の Spoke の記録を探す（`origin/main` の内容を読む。作業コピーは読まない）。記録があれば [docs/other-results.md](docs/other-results.md) に載せ、本文はそこへリンクする。見つからなかった項目も、同じページの表に検索日つきで載せる。検索は Playbook の `tools/spoke_search.py` が行う。[docs/other-results.md](docs/other-results.md) の確認日は、一覧を検索し直した日に更新し、一部の行だけを別の日に検索し直したときは、その行の本文に日付を書く。読者向けの本文には、検索コマンドを書かない。
6. 選択肢を比べる文書（[docs/how-to-choose.md](docs/how-to-choose.md) など）は、各選択肢に同じ項目の制約を同じ形式で書き、推す選択肢にも制約を書く。制約は、公式ドキュメントの出典か自分の測定の記録があるものだけを書き、確認できなければ `candidate` と書く。「優れている」「劣る」「競合」のように優劣を示す語は使わない。

7. FSx for ONTAP の仕様、上限、性能を書く前、または「未確認」「記載がない」と報告する前に、Quotas と Performance の 2 ページを全文で読む。Playbook や過去の記録だけを根拠にして、一次情報を開かないまま未確認と書かない。ほかの仕様も、AWS のユーザーガイド、API リファレンス、AWS のブログで確かめ、観測との突き合わせを [docs/spec-crosscheck.md](docs/spec-crosscheck.md) に書く。手順は [docs/agent/primary-sources.md](docs/agent/primary-sources.md)。

不可逆または公開に関わる操作（リポジトリの作成、リモートの追加、push、Playbook や Serverless-Patterns への Issue や PR の提出）は、利用者の承認を得てから行います。

## 主要なコマンド

`make help` が現役のターゲットを出します。毎回使うものは次のとおりです。

```bash
make all        # lint、drift、test、secrets を通す
make lint       # Markdown 構造、ruff、shellcheck
make drift      # 参照の固定、命名、公開安全、ja/en パリティ、マトリクス、make ターゲット
make test       # ゲートのテスト（失敗する入力と網羅性）
make secrets    # gitleaks
make drift-pins  # 手動、ネットワーク使用: 固定した参照の実在確認
```

## 変更を出す前の確認

1. `make all` が通ること。
2. ゲートを触ったときは、通してはいけない入力で落ちることを `make test` のテストで確かめる。
3. 文書を触ったときは、日本語版と英語版の見出し、表の列数、注記の数を揃える。日本語の節見出しは名詞句にする。
4. コミットは Conventional Commits、件名 72 文字以内。個人名、ペルソナ名、サポートケース番号を含めない。

## Immutability (WORM) features: never enable one on your own judgement

On 2026-08-06 a verification of a documented claim created an FSx for ONTAP SnapLock audit log volume of 128 MiB. The volume, its SVM and the whole file system could not be deleted for a minimum of six months. Privileged delete had already been set to `PERMANENTLY_DISABLED`, and the run produced no usable finding. The rule and the full gate are in the Hub: [Immutability (WORM) features](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/AGENTS.md#immutability-worm-features-never-enable-one-on-your-own-judgement).

- **Do not enable** SnapLock (`SnaplockConfiguration`, `AuditLogVolume`, `PrivilegedDelete`, ONTAP `snaplock` commands), snapshot locking, S3 Object Lock, Glacier Vault Lock, AWS Backup Vault Lock or EBS snapshot lock without an instruction that names the retention value and the widest scope (volume, SVM, file system, account). Verification is not an exemption: the incident was verification work.
- **A missing verification record for these features is a decision, not a gap.** They are kept at the documented tier and are not verified on live resources. Do not list them as a backlog item, and do not propose running them when a request says not to.
- **Through an FSx for ONTAP S3 access point**, `PutObjectRetention`, `PutObjectLegalHold`, Object Lock and Object Versioning are listed as not supported ([AWS, read 2027-01-01](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)). Immutability is set on the ONTAP side.
- **Before writing "no record" about any of them**, search beyond this repository: the Hub section above, the sibling repositories and the private notes.
