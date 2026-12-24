# Security policy / セキュリティ方針

## 日本語

脆弱性や、リポジトリに混入した秘密情報（鍵、アカウント ID、実在のリソース ID など）を見つけたときは、公開の Issue に詳細を書かないでください。このリポジトリには、非公開で報告を受ける機能（Private vulnerability reporting）がありません。代わりに、「セキュリティの連絡希望」とだけ題した Issue を、詳細を書かずに開いてください。所有者が、非公開の連絡手段を Issue のコメントで返信します。個人の連絡先は、このリポジトリに載せていません。

秘密情報が公開済みの履歴に入ったとき、維持者は次の順に対応します。

1. 該当の鍵や認証情報を、先に無効化または削除する。
2. 履歴の書き換えが必要かを判断する。公開リポジトリの履歴は複製されうるため、無効化を優先する。
3. [Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook)（このリポジトリが参照する全体の入口のリポジトリ）の[公開安全の規約](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/AGENTS.md)に合わせて、再発防止のゲートを足す。

## English

If you find a vulnerability, or a secret that slipped into the repository (a key, an account ID, a real resource ID), do not post details in a public issue. This repository does not have private vulnerability reporting enabled. Instead, open an issue titled only "Security contact request", with no details. The owner replies in a comment with a private way to reach them. No personal contact details are published in this repository.

When a secret has entered published history, the maintainer responds in this order:

1. Revoke or delete the key or credential first.
2. Decide whether history must be rewritten. Published history can be copied, so revocation comes first.
3. Add a gate that prevents recurrence, consistent with the [public-output safety rules](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/AGENTS.md) of the [Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook) (the entry-point repository this one refers to).
