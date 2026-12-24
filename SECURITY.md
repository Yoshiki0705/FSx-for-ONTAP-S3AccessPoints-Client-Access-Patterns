# Security policy / セキュリティ方針

## 日本語

脆弱性や、リポジトリに混入した秘密情報（鍵、アカウント ID、実在のリソース ID など）を見つけたときは、公開の Issue に詳細を書かないでください。リポジトリの Security タブの「Report a vulnerability」から、非公開で報告してください（GitHub の Private vulnerability reporting。2026-12-25 に有効にしました）。報告は、リポジトリの保守者だけに届きます。

秘密情報が公開済みの履歴に入ったとき、維持者は次の順に対応します。

1. 該当の鍵や認証情報を、先に無効化または削除する。
2. 履歴の書き換えが必要かを判断する。公開リポジトリの履歴は複製されうるため、無効化を優先する。
3. [Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook)（このリポジトリが参照する全体の入口のリポジトリ）の[公開安全の規約](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/AGENTS.md)に合わせて、再発防止のゲートを足す。

## English

If you find a vulnerability, or a secret that slipped into the repository (a key, an account ID, a real resource ID), do not post details in a public issue. Report it privately with "Report a vulnerability" on the repository's Security tab (GitHub private vulnerability reporting, enabled on 2026-12-25). Only the repository maintainers receive the report.

When a secret has entered published history, the maintainer responds in this order:

1. Revoke or delete the key or credential first.
2. Decide whether history must be rewritten. Published history can be copied, so revocation comes first.
3. Add a gate that prevents recurrence, consistent with the [public-output safety rules](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/AGENTS.md) of the [Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook) (the entry-point repository this one refers to).
