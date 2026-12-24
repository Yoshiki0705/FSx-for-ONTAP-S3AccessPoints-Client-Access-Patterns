# Contributing / コントリビュート

## 日本語

1. 着手前に [AGENTS.md](AGENTS.md) を読みます。
2. ブランチは `feat/<短い説明>` または `docs/<短い説明>`、PR タイトルは `feat:`、`fix:`、`docs:`、`bench:`、`chore:`、`refactor:`、`test:`、`ci:`、`perf:`、`style:` のいずれかで始めます。
3. 開発環境を [README の開発環境の準備と検査](README.md#開発環境の準備と検査)に従って整え（`make install`）、`make all` を通してから PR を出します。`make drift` などの検査（ゲート）のコードを変えたときは、その検査が拒否する入力のテストを足します。
4. 日本語版と英語版（`X.md` と `X.en.md`）を一緒に更新します。言語を足すときの手順は [docs/adding-a-language.md](docs/adding-a-language.md) にあります。
5. 組織名、個人名、アカウント ID、リソース ID、実際のアクセスポイント別名、サポートケース番号を書きません。
6. 数値は、環境と測定記録がそろっているものだけを書きます。未確認の項目は `candidate`（未確認を示す確認水準。[README の確認水準](README.md#確認水準)）のままにします。
7. 脆弱性や秘密情報の混入を見つけたときは、Issue に書かず [SECURITY.md](SECURITY.md) の手順で連絡します。

## English

1. Read [AGENTS.md](AGENTS.md) (Japanese) before you start.
2. Name branches `feat/<short-description>` or `docs/<short-description>`, and start PR titles with `feat:`, `fix:`, `docs:`, `bench:`, `chore:`, `refactor:`, `test:`, `ci:`, `perf:`, or `style:`.
3. Set up the development environment as in the [README section on setting up and running checks](README.en.md#setting-up-the-development-environment-and-running-checks) (`make install`), then run `make all` before opening a PR. When you change the code of a check such as `make drift` (a gate), add a test with an input that check must reject.
4. Update the Japanese and English versions (`X.md` and `X.en.md`) together. The steps for adding a language are in [docs/adding-a-language.en.md](docs/adding-a-language.en.md).
5. Do not write organization names, personal names, account IDs, resource IDs, real access point aliases, or support case numbers.
6. Write a number only when its environment and measurement record exist. Leave unconfirmed items as `candidate` (the confirmation level for unconfirmed; see [Confirmation levels in the README](README.en.md#confirmation-levels)).
7. If you find a vulnerability or a leaked secret, do not post it in an issue; follow [SECURITY.md](SECURITY.md).
