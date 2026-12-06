# File Mover Express: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: 設定と CLI は公式文書で確認（`D`、2026-12-06）。FSx for ONTAP のアクセスポイントに対する動作は、2026-12-06 に 1.2.0 で実測（`M`）しました。 実測: ダウンロードは成功し、SHA-256 が一致した。アップロードと監視フォルダからの取り込みは、`InvalidStorageClass` ですべて失敗した。

## 概要と対象の利用場面

File Mover Express は、awslabs が Apache-2.0 で公開している転送ツールです。ローカルのファイルシステムと S3 の間で、撮影や制作の素材を整合性を確かめながら送ります。監視フォルダに置いたファイルを自動で送る機能もあります（[awslabs/filemoverexpress](https://github.com/awslabs/filemoverexpress)、2026-12-06 に閲覧）。FSx for ONTAP では、撮った素材を、編集者が SMB で使うボリュームへ直接入れる形が考えられます。ほかのツールとの比較は[ユースケースの集約の表](../../../docs/use-cases.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。

## 前提

S3 Access Points の前提と上限は [Playbook の S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。このページには書き写しません。

## 構成と流れ

デーモンが転送を実行し、GUI か CLI から操作します。認証は AWS CLI の名前付きプロファイルを使います。2026-12-06 の実測では、リージョンだけを書いた `default` プロファイルで、EC2 のインスタンスロールが使われました。

## 設定手順

`~/.filemoverexpress/configuration.yaml` の転送プロファイルの `bucket` に、アクセスポイントのエイリアスを書きます。

```yaml
protocols:
  s3:
    transferProfiles:
      ap:
        bucket: "<エイリアス>"
        region: "ap-northeast-1"
        profile: "default"
```

## 確認手順

成功するはずの対照として、AWS CLI で同じエイリアスへ `put-object`（`--storage-class` なし）を実行します。そのあと `filemoverexpress validate-credentials`、`upload`、`download` を実行し、NFS でマウントしたボリュームで結果を確かめます。手順と結果は [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md#file-mover-express-による素材の取り込み)にあります。

## 既知の制約

- 1.2.0 は、アップロードにストレージクラスを必ず付けます。設定で選べるのは AWS の 8 種類で、それ以外は `STANDARD` になります（ソースの `upload.go`、2026-12-06 に閲覧）。アクセスポイントは `STANDARD` を `InvalidStorageClass` で拒否し、`FSX_ONTAP` か指定なしだけを受け付けました。このため、アップロードと監視フォルダからの取り込みは使えません。
- ダウンロードは使えます。応答にチェックサムがないため、SDK は応答の検査を省きました。
- 2026-12-06 に、`FSX_ONTAP` を指定できる、またはストレージクラスを省ける変更を、上流に提案しました（[Issue #224](https://github.com/awslabs/filemoverexpress/issues/224)）。反映の時期は分かりません。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 1.2.0 では、ボリュームの素材をダウンロードする用途。取り込みは、ストレージクラスを付けないか `FSX_ONTAP` を付けられる版が出るまで使えない |
| 制約 | 上の「既知の制約」 |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

デーモンを止め、`~/.filemoverexpress/` の設定から転送プロファイルを消します。監視フォルダの再試行が残っていないことをログで確かめます。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| 設定と CLI | `D` | [Configuration](https://github.com/awslabs/filemoverexpress/blob/main/docs/Configuration.md)、[Using the CLI](https://github.com/awslabs/filemoverexpress/blob/main/docs/Using-the-CLI.md)、2026-12-06 |
| 設定手順 | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| 確認手順 | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
