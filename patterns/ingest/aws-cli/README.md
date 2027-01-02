# AWS CLI: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: `M` は、このリポジトリの実機で実行して結果を記録に残したもの（成功とは限りません）、`D` は公式文書に書かれているもの、`C` はどちらでもないものです（[凡例](../../../docs/compatibility-matrix.md)）。
>
> **結果**: Amazon FSx for NetApp ONTAP（以下、FSx for ONTAP）のアクセスポイントのエイリアスと ARN の両方で、`aws s3 ls`、`cp`（1 MiB と 64 MiB）、`sync`、`rm` が成功し、取得した 64 MiB のハッシュが元と一致しました（AWS CLI 2.38.0 と 2.43.2、各 1 回）。バケットからアクセスポイントへの `aws s3 cp` は、`UploadPartCopy` によるサーバー側コピーになりました（256 MiB）。失敗したのは、ローカルから上げる `aws s3 cp --no-overwrite`（`NotImplemented`）と、コピー元が 5 GiB を超える `aws s3api copy-object`（`InvalidRequest`）です。
>
> **最初の 1 回**: 下の「確認手順」の 6 行を、`<エイリアス>` と `<プレフィックス>` を置き換えて実行します。どちらの値も「置き換える値」の表にあります。エイリアスの取得コマンドは「置き換える値」の表にあります。コマンドは、ファイルシステムと同じ VPC の中のクライアントから、アクセスポイントと同じリージョンの設定で実行します（「前提」）。

## 概要と対象の利用場面

`aws s3`（高水準のコマンド）と `aws s3api`（API 単位のコマンド）で、アクセスポイントの読み書きとコピーを行います。スクリプトや定期ジョブでの一括転送と、バケットとアクセスポイントの間のサーバー側コピー（[サーバー側コピー](../../../docs/server-side-copy.md)）が対象です。

## 前提

- アクセスポイントの仕様と上限は、Adoption-Playbook（このリポジトリの上位の索引）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にあります。このページには書き写しません。ツールの版と出典は[ツールの事実確認](../../../docs/tool-facts.md)にあります。
- 実行場所とリージョン: 測定したクライアントは、ファイルシステムと同じサブネットの EC2 で、S3 へはゲートウェイ型の VPC エンドポイント経由で接続しました（2026-11-24）。AWS CLI のリージョンは、アクセスポイントのあるリージョン（測定は `ap-northeast-1`）にします。`--region` か環境変数 `AWS_DEFAULT_REGION` で指定します。「後片付けと戻し方」のスクリプトは `--region` を渡さないので、AWS CLI の既定のリージョンがアクセスポイントのリージョンと同じである必要があります。VPC 起点のアクセスポイントを VPC の外から一覧すると `AccessDenied` でした（2026-11-27、1 回）。
- IAM: クライアントのロールに、アクセスポイントの ARN を `Resource` にした権限が要ります。オブジェクトの操作（`s3:GetObject`、`s3:PutObject`、`s3:DeleteObject`）は `<アクセスポイントの ARN>/object/*`、一覧（`s3:ListBucket`）は ARN 自体が対象です。バケットからアクセスポイントへ `aws s3 cp` でコピーするときは、既定の `--copy-props default` が、マルチパートのコピーで `HeadObject`、`GetObjectTagging`、`PutObjectTagging` を追加で呼びうると AWS CLI の文書は書いています（[cp のリファレンス](https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html)、2026-12-24 に閲覧）。このため、`s3:GetObjectTagging` と `s3:PutObjectTagging` も、`<アクセスポイントの ARN>/object/*` に付けます。8 MiB を超えるアップロードはマルチパートになるので（「構成と流れ」）、マルチパートアップロードの中止に使う `s3:AbortMultipartUpload` も、`<アクセスポイントの ARN>/object/*` に付けます。AWS の文書は、中止にこの権限が要ると書きます（[Uploading and copying objects using multipart upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)の権限の表、2026-12-24 に閲覧）。測定に使ったロールは、タグの 2 権限と `s3:AbortMultipartUpload`、`s3:ListMultipartUploadParts` を許可していました。これらを外したときに失敗するかは、測っていません（理由: 範囲外）。「後片付けと戻し方」のスクリプトを使うロールには、さらに `s3:ListBucketMultipartUploads` が要ります。ロールのポリシーは [stage3-instance-policy.json](../../../benchmarks/stage3-instance-policy.json) にあります（名前とバケット名は検証用の値です）。サーバー側コピーのコピー元バケットには、`s3:GetObject` と `s3:ListBucket` が要ります。コピー元のタグを読む `s3:GetObjectTagging` も付けます（測定のロールは許可していました）。
- ファイルシステムユーザー: IAM に加えて、アクセスポイントに設定したファイルシステムユーザーの権限でも判定されます（[FSx for ONTAP ユーザーガイド](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html)）。

## 構成と流れ

クライアントの IAM 認証情報で S3 が判定し、次に、アクセスポイントに設定したファイルシステムユーザーの権限で判定します。`aws s3 cp` は、オブジェクトの大きさで単一の `PutObject` とマルチパートを切り替えます。AWS CLI 2.38.3 は、8 MiB（8,388,608 バイト）ちょうどまでを単一の `PutObject`、それより大きいものをマルチパートで送りました（[2026-12-24 の要求の確認](../../../benchmarks/records/2026-12-24-client-request-check.md)）。この確認は、AWS に接続せず手元で立てた疑似の S3 エンドポイント（以下、模擬のエンドポイント）に対して、クライアントが送る要求（ヘッダー）だけを確かめたものです。FSx for ONTAP の応答を再現した結果ではありません。

## 設定手順

### 置き換える値

| 値 | 意味 | 取得方法 |
|---|---|---|
| `<エイリアス>` | アクセスポイントのエイリアス（`<名前>-<メタデータ>-ext-s3alias` の形） | `aws fsx describe-s3-access-point-attachments --region <リージョン> --names <アクセスポイント名> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text` |
| `<アクセスポイントの ARN>` | アクセスポイントの ARN | 上と同じコマンドで、`--query` を `S3AccessPointAttachments[0].S3AccessPoint.ResourceARN` にする |
| `<リージョン>` | アクセスポイントのあるリージョン。測定は `ap-northeast-1` | FSx for ONTAP のコンソールか、ファイルシステムを作ったときの指定 |
| `<プレフィックス>` | ボリューム内のディレクトリに対応するキーの前半（例: `data/`） | 自分で決める |
| `<比較用バケット>` | サーバー側コピーのコピー元にする汎用バケット。アクセスポイントと同じリージョンに置く | 自分で用意する |

### アクセスポイントの指定

アクセスポイントは、バケット名の位置にエイリアスか ARN を置いて指定します（[Referencing access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html)）。エイリアスは `aws s3` と `aws s3api` の両方で、ARN は `aws s3` と `aws s3api list-objects-v2` で動作を確かめました。

```bash
# エイリアスをバケット名の位置に置く
aws s3 ls s3://<エイリアス>/
aws s3 cp ./mydoc.txt s3://<エイリアス>/<プレフィックス>/mydoc.txt
aws s3 cp s3://<エイリアス>/<プレフィックス>/mydoc.txt ./mydoc.copy.txt
aws s3 sync ./local-dir s3://<エイリアス>/<プレフィックス>/
aws s3 rm s3://<エイリアス>/<プレフィックス>/mydoc.txt
aws s3api list-objects-v2 --bucket <エイリアス> --max-keys 1
aws s3api put-object --bucket <エイリアス> --key <プレフィックス>/mydoc.txt --body ./mydoc.txt

# ARN で指定する
aws s3 cp ./mydoc.txt s3://<アクセスポイントの ARN>/<プレフィックス>/mydoc.txt
aws s3api list-objects-v2 --bucket <アクセスポイントの ARN> --max-keys 1
```

### サーバー側コピーの指定

バケットからアクセスポイントへのコピーは、コピー先にエイリアスを指定します。

```bash
aws s3 cp s3://<比較用バケット>/<キー> s3://<エイリアス>/<プレフィックス>/<キー>
aws s3api copy-object --bucket <エイリアス> --key <プレフィックス>/<キー> --copy-source <比較用バケット>/<キー>
```

256 MiB のコピーで、`aws s3 cp` は `UploadPartCopy` を 32 回発行し、クライアントの送受信は 236,963 バイトでした（2.38.0）。`aws s3api copy-object` は `CopyObject` を 1 回発行し、26,740 バイトでした。コピー元が 5 GiB を超える場合の違いは、「既知の制約」にあります。

## 確認手順

アクセスポイントがあり、クライアントから接続できる状態で、数分で終わる確認です。

```bash
aws s3api list-objects-v2 --bucket <エイリアス> --max-keys 1
echo hello > ./check.txt
aws s3 cp ./check.txt s3://<エイリアス>/<プレフィックス>/check.txt
aws s3 cp s3://<エイリアス>/<プレフィックス>/check.txt ./check.copy.txt
sha256sum ./check.txt ./check.copy.txt
aws s3 rm s3://<エイリアス>/<プレフィックス>/check.txt
```

- 1 行目: 成功し、オブジェクトの一覧か空の応答が返ります。ここで失敗するなら、以降の操作より先に原因を調べます。
- 5 行目: 2 つのハッシュが一致すれば、取得したファイルは元と同じです（macOS では `shasum -a 256`）。
- 失敗したとき、記録で観測した `AccessDenied` の原因は 2 つです。VPC 起点のアクセスポイントを VPC の外から呼んだとき（2026-11-27）と、ファイルシステムユーザーに書き込み先ディレクトリの権限がないとき（[2026-12-06 の記録](../../../benchmarks/records/2026-12-06-overwrite-permission-pcuser.md)）です。
- 対照として、同じ操作を汎用の S3 バケットでも行い、成功することを確かめると、アクセスポイントに固有の失敗かどうかを切り分けられます。

実機確認の手順書（[stage3-runbook.md](../../../benchmarks/stage3-runbook.md)）は、検証用のボリュームとアクセスポイントを作る手順です。上の確認には要りません。

## 既知の制約

- アクセスポイント側の制約（条件付き書き込み、バージョニング、アップロードのサイズ上限など）は、Adoption-Playbook の制約ノートにあります。
- ローカルのファイルをアクセスポイントへ上げるときは、`aws s3 cp --no-overwrite` を使いません。`NotImplemented` で失敗しました（1 MiB の単一の `PutObject`。2.38.0 は 2026-11-24、2.43.2 は 2026-12-05、各 1 回）。
  - 根拠: AWS CLI は `If-None-Match: *` を送り（`--debug` で確認）、アクセスポイントは条件付き書き込みに対応しません。AWS CLI の文書は、このオプションの方式を書いていません。
  - 汎用バケットでの結果: HTTP 412 を返し、AWS CLI は既存のキーを飛ばして終了コード 0 で終わりました（2.43.2、1 回）。
  - 代替: 上書きを避けたいときは、s5cmd の `cp -n` が、アクセスポイントに対して失敗せず、既存のキーを飛ばしました（[s5cmd](../s5cmd/README.md)、1 回）。
- 8 MiB を超えるファイルで `--no-overwrite` を試す前に、完了していないアップロードを片付ける手順（「後片付けと戻し方」）を用意します。
  - 根拠: 8 MiB を超えると、AWS CLI はマルチパートで送ります。AWS に接続せず手元で立てた疑似の S3 エンドポイント（以下、模擬のエンドポイント）に対する確認では、`If-None-Match: *` は最後の `CompleteMultipartUpload` にだけ付き、`CreateMultipartUpload` と各パートの要求には付きませんでした（20 MiB、AWS CLI 2.38.3、2026-12-24）。AWS の文書は、条件付き書き込みを `PutObject` と `CompleteMultipartUpload` に使えると書きます。このため、パートを送り終えたあとに失敗して、完了していないアップロードが残りうると考えています。
  - 測ったこと: 20 MiB の `--no-overwrite`（AWS CLI 2.38.0。転送クライアントは自動で `crt` になりました）は、既存のキーでも新しいキーでも、3 つの `UploadPart` が成功したあとの `CompleteMultipartUpload` が `NotImplemented` で失敗しました。失敗後の未完了アップロードは 0 件で、既存のファイルは変わりませんでした（2026-12-25、各 1 回、[記録](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。マルチパートの記録の所在は[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)にあります。アクセスポイントからバケットへのコピー、ダウンロード、`mv`、`sync` でも測っていません（理由: 範囲外。記録の目的は成否の確認）。
- コピー元が 5 GiB を超えるときは、`aws s3api copy-object` ではなく `aws s3 cp` を使います。コピー元が 5 GiB を超えると、`aws s3api copy-object` は `InvalidRequest` で失敗し、`aws s3 cp` はマルチパートのコピーに切り替わって成功しました（6 GiB、両方向、各 1 回。[2026-12-06 の記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。ただし、アクセスポイントをコピー元にする向きは、2027-01-01 の再実行で `aws s3api copy-object` も `aws s3 cp` も `AccessDenied` でした（各 1 回。[記録](../../../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)）。使う前に 1 回試してください。Adoption-Playbook も、同じ 5 GiB の境界を 2026-11-24 に 1 回ずつ実測しています（[サーバー側コピーのノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md)。境界の記録の所在は[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)）。
- サーバー側コピーで追加の API 呼び出しを減らしたいときは、`--copy-props none` を付けます。ただし、`HeadObject` は残ります。`GetObjectTagging` の呼び出しは、付けるとなくなりました（256 MiB のコピー、2026-11-24、1 回）。AWS CLI の文書は、`none` を、コピーに必要な呼び出し以外を追加しない指定と書いています。残った `HeadObject` がコピーに必要な呼び出しなのかは、確かめていません。
- アクセスポイントへ `aws s3 cp` でアップロードするときは、`--storage-class` を付けません。AWS CLI 2.38.3 の `aws s3 cp` は `--storage-class FSX_ONTAP` を受け付けず、`aws s3api put-object` は受け付けて送りました（2026-12-24、模擬のエンドポイント）。アクセスポイントは、ストレージクラスの指定なしと `FSX_ONTAP` を受け付け、`STANDARD` は `InvalidStorageClass` で拒否しました（`aws s3api put-object`、2026-12-06）。指定なしの `aws s3 cp` のアップロードは成功しました。
- 64 MiB のアップロードのパートの数を確かめたいときは、2.38.0 を使います。2.38.0 はマルチパート（8 パート）でした。2.43.2 は転送クライアントが `crt` に自動で決まり、パートの数をログから確認できていません（測っていません。理由: 範囲外。マルチパートの境界の記録の所在は[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)）。
- 完了していないマルチパートアップロードは、定期的に一覧して中止します（「後片付けと戻し方」）。アクセスポイントは S3 Lifecycle に対応しないので、自動では中止されません。
- 測っていないこと: AWS CLI 2.39.0 から 2.42.x と 2.44.x（理由: 範囲外。成否の確認が目的）、送信中のアップロードを中止したときのクライアント側の挙動（理由: 範囲外）、中止のあとに領域が戻る時期（理由: 技術的に難しい。共有のファイルシステムで、他の書き込みにより使用量が大きく動くため）。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | スクリプトとバッチ。`--debug` で発行する API を確認できるため、サーバー側コピーの確認にも使える |
| 制約 | `--no-overwrite` は `NotImplemented` で失敗する。コピー元が 5 GiB を超える `aws s3api copy-object` は失敗する。完了していないアップロードの片付けは自分で行う |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

クライアント側に残るものはありません。転送が途中で失敗すると、完了していないマルチパートアップロードがアクセスポイントに残り、そのパートはファイルシステムの使用量に数えられます（ボリュームの使用量には現れません。[Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)）。

### 完了していないアップロードの一覧と中止

[abort-incomplete-uploads.sh](abort-incomplete-uploads.sh) が、指定した時間より前に始まったアップロードを一覧し、`--apply` を付けたときだけ中止します。スクリプトは bash で動き、`aws`（AWS CLI）と `date` を使います。このリポジトリを `git clone` した作業ディレクトリのルートで実行します。スクリプトのファイルだけを取り出して使う場合は、パスを `./abort-incomplete-uploads.sh` に読み替えます。

```bash
# 一覧だけ（中止しない）
patterns/ingest/aws-cli/abort-incomplete-uploads.sh --alias <エイリアス> --older-than-hours 24
# 一覧を確かめてから、同じ条件で中止する
patterns/ingest/aws-cli/abort-incomplete-uploads.sh --alias <エイリアス> --older-than-hours 24 --apply
```

| 引数 | 意味 | 既定 |
|---|---|---|
| `--alias` | アクセスポイントのエイリアス（必須） | なし |
| `--older-than-hours` | 開始から何時間より前のアップロードを対象にするか（整数） | 24 |
| `--prefix` | 対象にするキーの前半 | 指定なし（全体） |
| `--apply` | 付けたときだけ中止する。付けないと一覧だけ | 付けない |

- 出力: 一覧は `would-abort`、中止は `aborted` か `failed` を、キー、アップロード ID、開始時刻とともに表示します。件数の集計は標準エラーに出ます。終了コードは、0 が完了、1 が AWS の呼び出しの失敗か中止に失敗したものがある場合、2 が引数の誤りです。
- IAM 権限: 実行するロールに、`s3:ListBucketMultipartUploads`（アクセスポイントの ARN）と `s3:AbortMultipartUpload`（`<アクセスポイントの ARN>/object/*`）が要ります（[Uploading and copying objects using multipart upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)の権限の表）。
- 中止は戻せません。中止したアップロード ID には、パートを上げられなくなります。送信中のパートが中止のあとに成功することもあり、領域を空けるために複数回の中止が要る場合があります（[AbortMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_AbortMultipartUpload.html)）。
- `--older-than-hours` は、自分の転送で最も長くかかるアップロードより長い時間にします。スクリプトは開始時刻だけで選び、送信中か放置されたかを区別しないため、送信中のアップロードも対象になりえます。24 は既定値で、根拠のある値ではありません。
- 確認した範囲: 5 MiB のパートを 1 つ送って放置したアップロード 2 件で、`--older-than-hours 24` は 0 件、`0` は 2 件を一覧し、`--apply` で 2 件を中止して、中止のあとの一覧は 0 件でした（2026-12-21、各 1 回）。
- 中止のあとに領域が戻る時期は、測っていません（理由: 技術的に難しい）。

### 上書きや削除の戻し方

`aws s3 cp`、`sync`、`rm` は、既存のキーを確認なしで上書きするか、削除します。初めて実行するときは `--dryrun` を付け、実行される操作の一覧を確かめます。AWS CLI の文書は、`--dryrun` を、指定したコマンドが行う操作を、実行せずに表示するオプションと書いています（[cp のリファレンス](https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html)、2026-12-24 に閲覧）。アクセスポイントでの出力は、測っていません（理由: 範囲外）。

アクセスポイントは S3 のバージョニングに対応しないので、S3 側では戻せません。ボリュームの Snapshot で戻せるかは、このリポジトリでは測っていません（理由: 範囲外）。

検証用に作ったボリュームとアクセスポイントの撤去は、[実機確認の手順書](../../../benchmarks/stage3-runbook.md)の後片付けに従います。

## 確認水準と出典

測った環境は、ap-northeast-1 の FSx for ONTAP（第 1 世代の単一 AZ）の UNIX セキュリティスタイルのボリューム、VPC 起点でファイルシステムユーザーが `root` のアクセスポイント、同じサブネットの EC2（Amazon Linux 2023）です。各操作は 1 回です。

| 項目 | 水準 | 出典 |
|---|---|---|
| 公開されている版 | `D` | [AWS CLI のタグ](https://github.com/aws/aws-cli/tags)。2026-12-24 に 2.44.8 が最新の安定版のタグでした（2026-12-04 は 2.43.2、2026-11-24 は 2.42.2） |
| 測った版 | `M` | 2.38.0（[2026-11-24 の記録](../../../benchmarks/records/2026-11-24-client-tools-stage3.md)）、2.43.2（[2026-12-05 の記録](../../../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）、2.38.3（模擬のエンドポイントだけ）。2.39.0 から 2.42.x と 2.44.x は測っていません |
| エイリアスと ARN の指定、設定手順、確認手順 | `D` と `M` | 「設定手順」で挙げた AWS ドキュメントと、上の 2 つの記録。オブジェクトは 1 MiB、64 MiB、256 MiB |
| `--no-overwrite`（失敗） | `M` | 上の 2 つの記録、[2026-12-24 の要求の確認](../../../benchmarks/records/2026-12-24-client-request-check.md) |
| 5 GiB を超えるコピー元 | `M` | [2026-11-27 の記録](../../../benchmarks/records/2026-11-27-client-tools-additional.md)、[2026-12-06 の記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)（6 GiB）。Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)にも所在がある |
| 完了していないアップロードの片付け | `M` | [2026-12-21 の記録](../../../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md) |
