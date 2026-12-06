# LucidLink Connect: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: 機能と料金の扱いは公式の文書で確認（`D`、2026-12-06）。FSx for ONTAP のアクセスポイントでの動作は試していません（`C`）。Enterprise プランの追加機能で、試すには LucidLink との契約が要ります。

## 概要と対象の利用場面

LucidLink は、デスクトップにドライブとしてマウントするファイルスペースで、離れた拠点の編集者が大きな素材をダウンロードせずに開けるようにする製品です。LucidLink Connect は、既存の S3 互換ストレージのオブジェクトを、コピーせずにファイルスペースへリンクする機能です（[LucidLink Connect Overview](https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview)、2026-12-06 に閲覧）。FSx for ONTAP では、NAS 側で作られたボリュームのデータを、アクセスポイント経由でリンクし、離れた拠点の編集者へ見せる形が考えられます。ほかのツールとの比較は[ユースケースの集約の表](../../../docs/use-cases.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。

## 前提

S3 Access Points の前提と上限は [Playbook の S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。このページには書き写しません。

LucidLink の契約については、料金ページ（[Plans and pricing](https://www.lucidlink.com/pricing)、2026-12-06 に閲覧）に次のように書かれています。

| プラン | 料金ページの表示 | LucidLink Connect |
|---|---|---|
| Starter | 1 メンバーあたり月 7 USD（1 メンバーあたり 100 GB を含む） | 含まれない |
| Business | 1 メンバーあたり月 27 USD（1 メンバーあたり 400 GB を含む）。30 日の無料試用あり | 含まれない |
| Enterprise | 個別の見積もり（問い合わせ） | 追加機能（Add-On） |

LucidLink Connect の FAQ は、Connect を Enterprise プランの追加機能として購入するもので、営業担当に問い合わせるよう書いています（[LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)、2026-12-06 に閲覧）。リンクしたファイルの料金は、個別に取り決めた Connect の単価によります。

## 構成と流れ

Connect の設定は LucidLink の API で行い、リンクしたあとは、版 3.6 以降の LucidLink のクライアントから開けます（FAQ）。リンクしたファイルは元のオブジェクトの形のまま外部のストレージに残り、ほかのアプリケーションもそのストレージから直接使えます（FAQ）。

## 設定手順

未記入。試していないため書きません。

## 確認手順

試す場合は、[手動チェックリスト](../../../checklists/vendor/lucidlink-connect/CHECKLIST.md)に、利用者が手元で記入します。確かめることは、アクセスポイントのエイリアスを外部のストレージとして登録できるか、リンクしたファイルを開けるか（範囲指定の読み取り）、NAS 側でファイルを更新したあとの見え方、の 3 つです。

## 既知の制約

LucidLink の文書に書かれている制約です。FSx for ONTAP で確かめたものではありません。

- リンクしたファイルは読み取り専用です。開いて上書きしたものは、LucidLink 独自の形式でファイルスペースに保存され、元のオブジェクトは変わりません（FAQ）。編集の結果はボリュームに戻りません。
- 元のオブジェクトが変わるか消えると、リンクは残りますが読めなくなり、リンクを作り直す必要があります（FAQ）。NAS 側で更新が続くファイルには向きません。
- リンクしたファイルは、LucidLink のゼロ知識の暗号化の対象外です。LucidLink のスナップショットにはリンクの情報だけが入り、データは入りません（FAQ）。データの保護は、ボリューム側（FSx for ONTAP のスナップショットなど）で行います。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 完成した素材やアーカイブのように更新が少ないボリュームのデータを、コピーせずに離れた拠点の編集者へ見せる |
| 制約 | 上の「既知の制約」。FSx for ONTAP のアクセスポイントで動くかは未確認 |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

未記入。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| 機能と制約 | `D` | [LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ)、2026-12-06 |
| 料金の扱い | `D` | [Plans and pricing](https://www.lucidlink.com/pricing)、2026-12-06 |
| 設定手順 | `C` | - |
| 確認手順 | `C` | - |
