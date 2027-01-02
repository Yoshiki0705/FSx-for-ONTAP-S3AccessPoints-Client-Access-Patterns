# s5cmd: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: `M` は、このリポジトリの実機で実行して結果を記録に残したもの（成功とは限りません）、`D` は公式文書に書かれているもの、`C` はどちらでもないものです（[凡例](../../../docs/compatibility-matrix.md)）。
>
> **結果**: s5cmd 2.3.0 は、`--endpoint-url` なしで、Amazon FSx for NetApp ONTAP（以下、FSx for ONTAP）のアクセスポイントのエイリアスをバケット名の位置に置くと受け付け、`cp`、取得、`rm` が成功し、64 MiB のハッシュが一致しました（2026-11-24、各 1 回）。4 KiB のファイル 5,000 個と 64 MiB のファイル 20 個の取り込みも成功し、NFS から見て数と SHA-256 が元と一致しました（2026-12-06）。失敗したのは、コピー元が 5 GiB を超える S3 から S3 へのコピーです（6 GiB、`InvalidRequest`）。
>
> **最初の 1 回**: 下の「確認手順」の 7 行を、`<エイリアス>` と `<プレフィックス>` を置き換え、環境変数 `AWS_REGION` にアクセスポイントのリージョンを設定して実行します。エイリアスの取得コマンドは「置き換える値」の表にあります。`--endpoint-url` と環境変数 `S3_ENDPOINT_URL` は指定しません。

## 概要と対象の利用場面

並列度の高い一括の取得、アップロード、S3 から S3 へのコピーを `s5cmd` で行います。多数のファイルをボリュームへ取り込む用途（5,000 個を確認）と、バケットとアクセスポイントの間のサーバー側コピー（[サーバー側コピー](../../../docs/server-side-copy.md)）が対象です。

## 前提

- アクセスポイントの仕様と上限は、Adoption-Playbook（このリポジトリの上位の索引）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にあります。このページには書き写しません。ツールの版と出典は[ツールの事実確認](../../../docs/tool-facts.md)にあります。
- ネットワーク起点、IAM、ファイルシステムユーザーの前提は、[AWS CLI のパターン](../aws-cli/README.md)の「前提」と同じです。測定は EC2 のインスタンスロールで行いました。
- リージョンの指定は、AWS CLI と違います。s5cmd は、`cp` の `--source-region` と `--destination-region`、環境変数 `AWS_REGION`、AWS プロファイルのリージョン、バケットのリージョンの自動検出（`HeadBucket`）、`us-east-1` の順で決めます（s5cmd の [README](https://github.com/peak/s5cmd/blob/master/README.md)の「Region detection」、2026-12-24 に閲覧）。AWS CLI の「前提」が挙げる `AWS_DEFAULT_REGION` は、この順に挙がっていません。アクセスポイントのリージョンで使うときは、`AWS_REGION=<リージョン>` を設定するか、プロファイルにリージョンを設定します。測定のとき、どの経路でリージョンが決まったかは、記録に残していません。

## 構成と流れ

`s5cmd` は AWS SDK を通して、S3 のエンドポイントへ HTTPS で接続します。README は、アップロードの完全性を `Content-MD5` と `X-Amz-Content-Sha256` で検証すると書いています（[README](https://github.com/peak/s5cmd/blob/master/README.md)、2026-11-24 に閲覧）。FSx for ONTAP のアクセスポイントは、チェックサムを保存しません（[Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)）。アップロードは、ヘッダーを付けたまま受け付けられ、取得した 64 MiB のハッシュは元と一致しました（2026-11-24）。アクセスポイントがサーバー側でどう検証したかは、確認していません。

## 設定手順

### 置き換える値

| 値 | 意味 | 取得方法 |
|---|---|---|
| `<エイリアス>` | アクセスポイントのエイリアス（`<名前>-<メタデータ>-ext-s3alias` の形） | `aws fsx describe-s3-access-point-attachments --region <リージョン> --names <アクセスポイント名> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text`（`<リージョン>` と `<アクセスポイント名>` は作ったときの値。[AWS CLI のパターン](../aws-cli/README.md)の「置き換える値」の表と同じコマンド） |
| `<リージョン>` | アクセスポイントのあるリージョン。測定は `ap-northeast-1` | FSx for ONTAP のコンソールか、ファイルシステムを作ったときの指定 |
| `<プレフィックス>` | ボリューム内のディレクトリに対応するキーの前半 | 自分で決める |

### エイリアスの渡し方

s5cmd は、エイリアスをバケット名の位置に置いて受け付けます。S3 Access Points は仮想ホスト形式だけを受け付けます（[Referencing access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html)）。README は、`--endpoint-url` を指定するとパススタイルになると書いており、2026-12-24 の模擬のエンドポイント（AWS に接続せず手元で立てた疑似の S3 エンドポイント。クライアントが送る要求だけを確かめた結果で、FSx for ONTAP の応答は再現していません）でも、ホスト名のエンドポイントを指定したときの要求はパススタイルでした。仮想ホスト形式へ切り替えるオプションは、v2.3.0 にありません（`--use-path-style` は未定義のフラグでした）。このため、`--endpoint-url` は付けません。README は、環境変数 `S3_ENDPOINT_URL` でもエンドポイントを指定できると書いているので、この環境変数も設定しません。他社の S3 互換ストレージ向けに `S3_ENDPOINT_URL` を設定しているシェルでは、外してから実行します。付けた場合の実機の結果は、測っていません（理由: 範囲外）。

```bash
s5cmd ls s3://<エイリアス>/<プレフィックス>/
# ワイルドカードは、zsh などで展開されないように引用符で囲む
s5cmd cp './local-dir/*' s3://<エイリアス>/<プレフィックス>/
# 既存のキーを上書きしない
s5cmd cp -n './local-dir/*' s3://<エイリアス>/<プレフィックス>/
s5cmd cp s3://<エイリアス>/<プレフィックス>/mydoc.txt ./mydoc.copy.txt
s5cmd rm 's3://<エイリアス>/<プレフィックス>/mydoc-*'
```

`-n` を付けない `cp` は、既存のキーを確認なしで上書きします。

### 既存のキーを上書きしない指定

既存のキーを上書きしたくないアップロードには、`cp -n`（`--no-clobber`）を付けます。`cp -n` は、ローカルからアクセスポイントへのアップロードで、既存のキーを飛ばしました。4 KiB のファイル 5,000 個を送ったあとで、同じ `cp` を `-n` 付きでもう一度実行すると、転送は 0 件、エラーも 0 件、終了コードは 0 でした（2026-12-06、1 回）。飛ばしたことを知らせる行は出ません。s5cmd 2.3.0 は、模擬のエンドポイントで、`PutObject` の前に `HeadObject` を発行し、存在すれば `PUT` を送りませんでした（2026-12-24）。`If-None-Match` は付けません。確認と書き込みが別々の要求なので、確認のあとに別のクライアントが同じキーを作ると、上書きしうると考えられます。競合させた試験はしていません（理由: 範囲外）。アクセスポイントからローカルへの取得での `-n` は、測っていません（理由: 範囲外）。README の例は、S3 からローカルへの取得で、既存のファイルがあるとエラーになる出力を示しています。

## 確認手順

アクセスポイントがあり、クライアントから接続できる状態で、数分で終わる確認です。

```bash
aws s3api list-objects-v2 --bucket <エイリアス> --max-keys 1
s5cmd ls s3://<エイリアス>/
echo hello > ./check.txt
s5cmd cp ./check.txt s3://<エイリアス>/<プレフィックス>/check.txt
s5cmd cp s3://<エイリアス>/<プレフィックス>/check.txt ./check.copy.txt
sha256sum ./check.txt ./check.copy.txt
s5cmd rm s3://<エイリアス>/<プレフィックス>/check.txt
```

- 1 行目（対照）: AWS CLI で同じエイリアスを一覧し、成功することを確かめます。ここで失敗するなら、s5cmd ではなく IAM、ネットワーク起点、エイリアスの綴りを調べます。
- 2 行目: 空のプレフィックスの `ls` は、`no object found` で終了コード 1 になります（汎用バケットも同じ）。アクセスの失敗とは限りません。
- 6 行目: 2 つのハッシュが一致すれば、取得したファイルは元と同じです（macOS では `shasum -a 256`）。

## 既知の制約

- アクセスポイント側の制約は、Adoption-Playbook の制約ノートにあります。
- コピー元が 5 GiB を超える S3 から S3 のコピーには、`aws s3 cp` か `rclone copyto` を使います。s5cmd は `InvalidRequest` で失敗しました。
  - 観測: s5cmd の S3 から S3 へのコピーは `CopyObject` を 1 回発行し、コピー元が 5 GiB（5,368,709,120 バイト）を超えると失敗しました（6 GiB、両方向、各 1 回。バケットからアクセスポイントは 2026-11-30、アクセスポイントからバケットは 2026-12-06。アクセスポイントをコピー元にする向きは、2027-01-01 に AWS CLI で再実行すると `AccessDenied` だった（s5cmd では再実行していない。[記録](../../../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)）。CloudTrail のデータイベントに `CopyObject` が 1 回出ました）。6 GiB のコピーは、`aws s3 cp` か `rclone copyto` では成功しました（[サーバー側コピー](../../../docs/server-side-copy.md)）。
  - 根拠: s5cmd の README は「5GB を超えるコピーは未対応」と書きます。
  - 測っていないこと: 5 GiB ちょうど付近のコピー（理由: 範囲外）。Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)に、5 GiB の境界の記録の所在があります。
- 256 MiB のバケットからアクセスポイントへの `cp` は、クライアントの送受信が 27,340 バイトで完了しました（データがクライアントを通っていない形）。ログに API 名が出ないため、発行した API は、バイト数とハッシュだけで判定しました。
- 大量に取り込む前に、ファイルシステムの処理能力に合う並列度を、自分の環境で確かめます。
  - 観測（[2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md)）: 4 KiB を 5,000 個と 64 MiB を 20 個を `cp` で取り込み、終了コード 0、エラー出力 0 行でした。NFS から見た所有者は `root:daemon`、モードは 644 でした。同じ 5,000 個をもう一度 `cp` すると、エラーなしで上書きされました。並列度は既定（全体のワーカー数 `--numworkers` が 256、1 ファイル内のパート数 `cp --concurrency` が 5。README の記載）です。
  - 測っていないこと: 並列度を変えた場合と、処理能力がもっと小さいファイルシステム（理由: 範囲外。性能は記録の対象外）。
- 転送元で内容が変わったファイルは、`-n` では更新されません。
- 測っていないこと: `--endpoint-url` を付けたときの実機の結果、`s5cmd sync`、5 GiB ちょうど付近のコピー（いずれも理由: 範囲外。5 GiB の境界の記録の所在は、Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)にあります）。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 並列度の高い一括転送。多数のファイルの取り込み。S3 から S3 のコピーの確認 |
| 制約 | コピー元が 5 GiB を超える S3 から S3 のコピーは `InvalidRequest` で失敗する。`--endpoint-url` を付けると要求がパス形式になるので付けない（付けた実機の結果は測っていない）。`-n` の存在の確認は、書き込みとは別の要求で行われる |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

- クライアント側に残るものはありません。
- `cp` と `rm` は、実行前に `s5cmd --dry-run <コマンド>` で、実行される操作の一覧を確かめます。s5cmd の README は、`--dry-run` を、操作を実行せずに表示するフラグで、副作用のある操作（`cp`、`mv`、`rm`、`mb` など）に使えると書いています（[README](https://github.com/peak/s5cmd/blob/master/README.md)、2026-12-24 に閲覧）。アクセスポイントでの出力は、測っていません（理由: 範囲外）。
- 転送が途中で失敗したときに、完了していないマルチパートアップロードが残るかは、測っていません（理由: 範囲外。マルチパートの記録の所在は、Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)にあります）。残る場合の一覧と中止は、[AWS CLI のパターン](../aws-cli/README.md)のスクリプトで行います。
- `cp` で上書きしたファイルと、`rm` で消したファイルは、S3 側では戻せません。アクセスポイントは S3 のバージョニングに対応しないためです。ボリュームの Snapshot で戻せるかは、このリポジトリでは測っていません（理由: 範囲外）。
- 検証用に作ったボリュームとアクセスポイントの撤去は、[実機確認の手順書](../../../benchmarks/stage3-runbook.md)の後片付けに従います。

## 確認水準と出典

測った環境は、ap-northeast-1 の FSx for ONTAP（第 1 世代の単一 AZ）の UNIX セキュリティスタイルのボリューム、VPC 起点でファイルシステムユーザーが `root` のアクセスポイント、同じサブネットの EC2（Amazon Linux 2023）です。各操作は 1 回です。

| 項目 | 水準 | 出典 |
|---|---|---|
| 公開されている版 | `D` | [s5cmd リリース](https://github.com/peak/s5cmd/releases)。2026-12-24 に v2.3.0（2024-12-16 公開）が最新でした。測った版と同じです |
| S3 から S3 のコピー、`--endpoint-url`、`--no-clobber` の記載 | `D` | [README](https://github.com/peak/s5cmd/blob/master/README.md)、2026-11-24 と 2026-12-24 |
| 測った版 | `M` | 2.3.0（実機。2026-12-24 は同じリリースのバイナリでの模擬のエンドポイント） |
| 設定手順と確認手順 | `M` | [2026-11-24 の記録](../../../benchmarks/records/2026-11-24-client-tools-stage3.md)（1 MiB、64 MiB、256 MiB）、[2026-11-30 の記録](../../../benchmarks/records/2026-11-30-client-tools-followup.md)（6 GiB） |
| 多数のファイルの取り込み、`cp -n` | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md)、[2026-12-24 の要求の確認](../../../benchmarks/records/2026-12-24-client-request-check.md) |
