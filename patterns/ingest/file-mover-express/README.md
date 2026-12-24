# File Mover Express: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: `M` は、このリポジトリの実機で実行して結果を記録に残したもの（成功とは限りません）、`D` は公式文書に書かれているもの、`C` はどちらでもないものです（[凡例](../../../docs/compatibility-matrix.md)）。
>
> **結果**: File Mover Express 1.2.0（Linux 版の CLI）で、Amazon FSx for NetApp ONTAP（以下、FSx for ONTAP）のアクセスポイントから、ダウンロードは成功し、取得した 3 ファイルの SHA-256 が元と一致しました。アップロード（1 MiB、100 MiB、テキスト）と、監視フォルダからの取り込みは、設定の `storageClass` を `FSX_ONTAP`、`fsx_ontap`、空にした 3 通りのすべてで、`InvalidStorageClass` で失敗しました（2026-12-06、各 1 回）。
>
> **最初の 1 回**: 設定ファイルに転送プロファイルを書き（「設定ファイル」）、「確認手順」の 3 行を、`<エイリアス>` を置き換えて実行します。エイリアスの取得コマンドは「置き換える値」の表にあります。アップロードは 1.2.0 では失敗するので、最初の確認はダウンロードで行います。

## 概要と対象の利用場面

File Mover Express は、awslabs が Apache-2.0 で公開している転送ツールです。ローカルのファイルシステムと S3 の間で、撮影や制作の素材を整合性を確かめながら送ります。監視フォルダに置いたファイルを自動で送る機能もあります（[awslabs/filemoverexpress](https://github.com/awslabs/filemoverexpress)、2026-12-06 に閲覧）。FSx for ONTAP では、撮った素材を、編集者が SMB で使うボリュームへ直接入れる用途が考えられますが、1.2.0 ではアップロードが失敗します（「既知の制約」）。ほかのツールとの比較は[ツールごとの確認結果の表](../../../docs/tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。

## 前提

- アクセスポイントの仕様と上限は、Adoption-Playbook（このリポジトリの上位の索引）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にあります。このページには書き写しません。
- ネットワーク起点、IAM、ファイルシステムユーザーの前提は、[AWS CLI のパターン](../aws-cli/README.md)の「前提」と同じです。
- 認証は、AWS CLI の名前付きプロファイルを使います。測定では、リージョンだけを書いた `default` プロファイルで、EC2 のインスタンスロールが使われました。

## 構成と流れ

デーモンが転送を実行し、GUI か CLI から操作します。設定ファイルの転送プロファイル（`transferProfiles`）の `bucket` に、バケット名の代わりにアクセスポイントのエイリアスを書きます。

## 設定手順

### 置き換える値

| 値 | 意味 | 取得方法 |
|---|---|---|
| `<エイリアス>` | アクセスポイントのエイリアス（`<名前>-<メタデータ>-ext-s3alias` の形） | `aws fsx describe-s3-access-point-attachments --region <リージョン> --names <アクセスポイント名> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text`（`<アクセスポイント名>` は作ったときの名前。[AWS CLI のパターン](../aws-cli/README.md)の「置き換える値」の表と同じコマンド） |
| `<リージョン>` | アクセスポイントのあるリージョン。測定は `ap-northeast-1` | FSx for ONTAP のコンソールか、ファイルシステムを作ったときの指定 |
| `ap` | 転送プロファイルの名前。コマンドの `[remote-configuration]` に渡す | 自分で決める |

### 設定ファイル

macOS と Linux では `~/.filemoverexpress/configuration.yaml` を編集します（[Configuration](https://github.com/awslabs/filemoverexpress/blob/main/docs/Configuration.md)、2026-12-24 に閲覧）。

```yaml
protocols:
  s3:
    transferProfiles:
      ap:
        bucket: "<エイリアス>"
        region: "<リージョン>"
        profile: "default"
```

文書は、`storageClass` の指定できる値を、`reduced_redundancy`、`standard_ia`、`onezone_ia`、`intelligent_tiering`、`glacier`、`deep_archive`、`glacier_ir` と書き、既定を `standard` としています。`FSX_ONTAP` は、この一覧にありません。上の設定のように `storageClass` を書かないと、既定の `standard` が付くため、アップロードは失敗します。

### コマンド

コマンドの形は、上流の文書（[Using the CLI](https://github.com/awslabs/filemoverexpress/blob/main/docs/Using-the-CLI.md)、2026-12-24 に閲覧）のものです。測定で実行したコマンドの引数は、記録に残していません。

```bash
filemoverexpress validate-credentials ap
filemoverexpress download ap ./downloads/ <プレフィックス>/<ファイル名>
# 1.2.0 では InvalidStorageClass で失敗する
filemoverexpress upload ap ./upload-test.txt
```

## 確認手順

アクセスポイントがあり、クライアントから接続できる状態で、数分で終わる確認です。

```bash
aws s3api put-object --bucket <エイリアス> --key <プレフィックス>/control.txt --body ./control.txt
filemoverexpress validate-credentials ap
filemoverexpress download ap ./downloads/ <プレフィックス>/control.txt
```

- 1 行目（対照）: AWS CLI の `put-object`（`--storage-class` なし）が成功することを確かめます。ここで失敗するなら、File Mover Express ではなく IAM、ネットワーク起点、エイリアスの綴りを調べます。
- 2 行目: 認証と接続が成功します。
- 3 行目: ダウンロードしたファイルの SHA-256 を、元の `control.txt` と比べます。一致すれば成功です。
- アップロードの確認: `filemoverexpress upload ap ./upload-test.txt` は、1.2.0 では `InvalidStorageClass: The storage class you specified is not valid` で失敗します。対照として、AWS CLI の `put-object` は、`--storage-class` なしと `FSX_ONTAP` で成功し、`STANDARD` は `InvalidStorageClass` で失敗しました（2026-12-06、各 1 回）。
- 結果は、同じボリュームを NFS でマウントして確かめます。手順と結果は [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md#file-mover-express-による素材の取り込み)にあります。

## 既知の制約

- 1.2.0 のアップロードと監視フォルダからの取り込みは、アクセスポイントへ使いません。1.2.0 は、アップロードにストレージクラスを必ず付けます。設定で選べる値を AWS の 8 種類のどれかに変換し、それ以外は `STANDARD` にします（ソースの `upload.go`、2026-12-06 に閲覧）。アクセスポイントは、`aws s3api put-object` で `STANDARD` を `InvalidStorageClass` で拒否し、ストレージクラスの指定なしと `FSX_ONTAP` を受け付けました（各 1 回）。ほかのストレージクラスは、測っていません（理由: 範囲外）。監視フォルダに置いたファイルは、同じ失敗になり、デーモンが再試行を予約しました。
- ダウンロードは使えます。応答にチェックサムがないため、SDK は応答の検査を省きました。
- 2026-12-06 に、`FSX_ONTAP` を指定できる、またはストレージクラスを省ける変更を、上流に提案しました（[Issue #224](https://github.com/awslabs/filemoverexpress/issues/224)）。反映の時期は分かりません。
- 測っていないこと: 一覧と削除、1.2.0 以外の版、デーモンを止める手順と再試行の確認方法（いずれも理由: 範囲外。記録の目的は取り込みの成否の確認）。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 1.2.0 では、ボリュームの素材をダウンロードする用途。取り込みは、ストレージクラスを付けないか `FSX_ONTAP` を付けられる版が出るまで使えない |
| 制約 | 上の「既知の制約」 |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

- 設定ファイルから、転送プロファイル（`transferProfiles` の `ap`）を消します。
- 監視フォルダを使っている場合は、`hotFolders` の項目を消すか、`enabled: false` にします（文書の設定例にある項目です）。デーモンを止める手順と、再試行が残っていないことの確認方法は、測っていません（理由: 範囲外）。
- 検証用に作ったボリュームとアクセスポイントの撤去は、[実機確認の手順書](../../../benchmarks/stage3-runbook.md)の後片付けに従います。

## 確認水準と出典

測った環境は、ap-northeast-1 の FSx for ONTAP（第 1 世代の単一 AZ）の UNIX セキュリティスタイルのボリューム、VPC 起点でファイルシステムユーザーが `root` のアクセスポイント、同じサブネットの EC2（Amazon Linux 2023）です。各操作は 1 回です。

| 項目 | 水準 | 出典 |
|---|---|---|
| 設定と CLI | `D` | [Configuration](https://github.com/awslabs/filemoverexpress/blob/main/docs/Configuration.md)、[Using the CLI](https://github.com/awslabs/filemoverexpress/blob/main/docs/Using-the-CLI.md)、2026-12-06 と 2026-12-24 |
| 測った版 | `M` | 1.2.0（Linux 版の CLI、2026-12-06）。オブジェクトは 1 MiB、100 MiB、テキスト |
| 設定手順 | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| 確認手順 | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
