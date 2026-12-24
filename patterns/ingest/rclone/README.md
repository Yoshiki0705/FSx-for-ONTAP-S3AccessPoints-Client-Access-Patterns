# rclone: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: `M` は、このリポジトリの実機で実行して結果を記録に残したもの（成功とは限りません）、`D` は公式文書に書かれているもの、`C` はどちらでもないものです（[凡例](../../../docs/compatibility-matrix.md)）。
>
> **結果**: rclone 1.76.0 は、`provider = AWS` の設定で、Amazon FSx for NetApp ONTAP（以下、FSx for ONTAP）のアクセスポイントのエイリアスに対し、`lsf`、`copyto`（アップロードと取得）、`sync`、`check --size-only`、`lsl`、`moveto`、`delete` が成功しました（64 MiB まで、各 1 回）。`force_path_style` は `true` と `false` のどちらでも同じ結果でした。注意が要る点は 3 つです。サーバー側コピーは、コピーの向きに合わせて `--s3-storage-class` を指定しないと失敗します。`check` は、ETag が MD5 でないためハッシュを比べられず、`0 differences` は中身の一致を示しません。`sync` は、転送元にないファイルを転送先から削除します。NFS や SMB で書かれたファイルを消すかは測っていない（記録の所在は[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)）ので、`sync` は先に `--dry-run` を付けて実行します。
>
> **最初の 1 回**: 「設定ファイル」の `[ap]` の節を作り、「確認手順」の 7 行を、`<エイリアス>` と `<プレフィックス>` を置き換えて実行します。どちらの値も「置き換える値」の表にあります。

## 概要と対象の利用場面

`rclone copy`、`copyto`、`sync`、`lsf` で、アクセスポイントへ転送します。差分同期と、リモートの種類をまたぐ転送（Google Cloud Storage の公開バケットからのコピーを確認）が対象です。同じリモートの中でのサーバー側コピー（[サーバー側コピー](../../../docs/server-side-copy.md)）と、ファイルシステムとしてマウントする [rclone mount](../../streaming/rclone-mount/README.md) は、別のパターンです。

## 前提

- アクセスポイントの仕様と上限は、Adoption-Playbook（このリポジトリの上位の索引）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にあります。このページには書き写しません。ツールの版と出典は[ツールの事実確認](../../../docs/tool-facts.md)にあります。
- ネットワーク起点、IAM、ファイルシステムユーザーの前提は、[AWS CLI のパターン](../aws-cli/README.md)の「前提」と同じです。`sync` は転送先にだけあるファイルを削除し、`moveto` は転送が成功したあとに転送元を削除します（rclone の文書）。どちらも、削除する側のロールに `s3:DeleteObject` が要ります。
- 資格情報: `env_auth = true` にすると、`access_key_id` と `secret_access_key` を空にしたとき、環境変数か EC2 のインスタンスロールから取得します（[rclone の S3 ドキュメント](https://rclone.org/s3/)）。測定は EC2 のインスタンスロールで行いました。

## 構成と流れ

rclone は更新日時を `X-Amz-Meta-Mtime` に保存し、読むのに追加の `HEAD` が要ります。NFS から見たファイルの更新時刻は、元の時刻ではなくアップロードした時刻でした（2026-12-06、1 回）。マルチパートや暗号化したオブジェクトでは、`X-Amz-Meta-Md5chksum` に MD5 を保存します（rclone の S3 ドキュメント）。FSx for ONTAP のアクセスポイントの ETag は MD5 ではありません（[Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)）。

## 設定手順

### 置き換える値

| 値 | 意味 | 取得方法 |
|---|---|---|
| `<エイリアス>` | アクセスポイントのエイリアス（`<名前>-<メタデータ>-ext-s3alias` の形） | `aws fsx describe-s3-access-point-attachments --region <リージョン> --names <アクセスポイント名> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text`（`<アクセスポイント名>` は作ったときの名前。[AWS CLI のパターン](../aws-cli/README.md)の「置き換える値」の表と同じコマンド） |
| `<リージョン>` | アクセスポイントのあるリージョン。測定は `ap-northeast-1` | FSx for ONTAP のコンソールか、ファイルシステムを作ったときの指定 |
| `<プレフィックス>` | ボリューム内のディレクトリに対応するキーの前半 | 自分で決める |
| `<比較用バケット>` | サーバー側コピーのコピー元にする汎用バケット | 自分で用意する |

### 設定ファイル

設定ファイルの場所は `rclone config file` で確かめます。そこに次の節を足します。

```ini
[ap]
type = s3
provider = AWS
env_auth = true
region = <リージョン>
force_path_style = false
no_check_bucket = true

[gcs]
type = google cloud storage
anonymous = true
```

- `provider = AWS` が要ります。rclone の文書は、`force_path_style` の既定を `true` と書き、AWS では rclone が provider の設定から自動で `false` にすると書きます。測定では、`true` を明示しても、要求の `Host` ヘッダーは仮想ホスト形式で、同じ操作がすべて成功しました（2026-11-30 と 2026-12-06、各 1 回。[記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md#rclone-の-force_path_style--true-での他の操作)）。S3 Access Points は仮想ホスト形式だけを受け付けます（[Referencing access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html)）。`provider` を `AWS` 以外にした設定は、測っていません（理由: 範囲外）。
- `no_check_bucket = true` は、バケットの存在確認と作成を省きます（rclone の文書）。付けない場合、rclone 1.76.1 は、アップロードの前にバケット作成の `PUT` を発行しました（2026-12-24。AWS に接続せず手元で立てた疑似の S3 エンドポイント（以下、模擬のエンドポイント）に対して、クライアントが送る要求だけを確かめた結果で、FSx for ONTAP の応答を再現したものではありません）。アクセスポイントでの結果は測っていません（理由: 範囲外）。
- `[gcs]` は、Google Cloud Storage の公開バケットから読むときだけ要ります。

### 転送のコマンド

```bash
rclone lsf ap:<エイリアス>/<プレフィックス>/
rclone copyto ./mydoc.txt ap:<エイリアス>/<プレフィックス>/mydoc.txt
rclone copyto ap:<エイリアス>/<プレフィックス>/mydoc.txt ./mydoc.copy.txt
rclone copy ./local-dir ap:<エイリアス>/<プレフィックス>/
# sync は転送先を転送元と同じにするので、先に --dry-run で消えるファイルを確かめる
rclone sync --dry-run ./local-dir ap:<エイリアス>/<プレフィックス>/
rclone sync ./local-dir ap:<エイリアス>/<プレフィックス>/
rclone check --size-only ./local-dir ap:<エイリアス>/<プレフィックス>/
# 公開の Google Cloud Storage のバケットから直接コピーする
rclone copy gcs:cloud-samples-data/storage ap:<エイリアス>/<プレフィックス>/gcs-import/storage
```

`copy` は転送元にないファイルを消しません。`sync` は消します（「既知の制約」）。

### サーバー側コピーのストレージクラスの指定

同じリモートの中で、バケットとアクセスポイントの間をコピーするときは、コピーの向きに合わせて指定します。rclone の S3 の文書は、サーバー側コピーを使うには、コピー元とコピー先に同じリモートを使うと書いています。別のリモートにすると、サーバー側コピーにならず、データがクライアントを通る可能性があります。設定の異なるリモートの間でサーバー側の操作を許す `--server-side-across-configs` も、rclone の文書にあります。256 MiB のコピーで測ると、リモートを 1 つにしたときはクライアントを通ったデータが 0 MiB、リモートを 2 つにしたときは 531 MiB、2 つにして `--server-side-across-configs` を付けたときは 0 MiB でした。3 通りとも SHA-256 は一致しました（2026-12-25、各 1 回、[記録](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。別のリモートにするなら、コピーの前後にクライアントの送受信のバイト数（`/proc/net/dev` など）を比べて確かめます。

| コピーの向き | 付けるオプション | 指定しないときの結果 |
|---|---|---|
| バケットからアクセスポイント | `--s3-storage-class FSX_ONTAP` | `InvalidStorageClass` |
| アクセスポイントからバケット | `--s3-storage-class STANDARD` | `InvalidArgument: FSX_ONTAP is not allowed` |

```bash
rclone copyto ap:<比較用バケット>/<キー> ap:<エイリアス>/<プレフィックス>/<キー> --s3-storage-class FSX_ONTAP
rclone copyto ap:<エイリアス>/<プレフィックス>/<キー> ap:<比較用バケット>/<キー> --s3-storage-class STANDARD
```

## 確認手順

アクセスポイントがあり、クライアントから接続できる状態で、数分で終わる確認です。

```bash
aws s3api list-objects-v2 --bucket <エイリアス> --max-keys 1
rclone lsf ap:<エイリアス>/
echo hello > ./check.txt
rclone copyto ./check.txt ap:<エイリアス>/<プレフィックス>/check.txt
rclone copyto ap:<エイリアス>/<プレフィックス>/check.txt ./check.copy.txt
sha256sum ./check.txt ./check.copy.txt
rclone delete ap:<エイリアス>/<プレフィックス>/check.txt
```

- 1 行目（対照）: AWS CLI で同じエイリアスを一覧し、成功することを確かめます。ここで失敗するなら、rclone ではなく IAM、ネットワーク起点、エイリアスの綴りを調べます。
- 2 行目: 一覧が返ります。1 行目が成功して 2 行目が失敗するときは、`rclone config file` の設定ファイルに `[ap]` の節があること、`provider = AWS`、`region` を確かめます（設定ファイルが作られていないと `didn't find section in config file` で失敗しました。2026-12-05）。
- 6 行目: 2 つのハッシュが一致すれば、取得したファイルは元と同じです（macOS では `shasum -a 256`）。

## 既知の制約

- アクセスポイント側の制約は、Adoption-Playbook の制約ノートにあります。
- NFS や SMB の利用者がファイルを書くプレフィックスへ `rclone sync` するときは、先に `rclone sync --dry-run` を実行し、消える予定のファイルの一覧に、NFS や SMB の側で書いたファイルがないことを確かめます。確かめられないときは、転送先のファイルを消さない `copy` を使います。
  - 根拠: rclone の文書は、`sync` が転送先にだけあるファイルを削除すると書いています（[rclone sync の文書](https://rclone.org/commands/rclone_sync/)）。
  - 測ったこと: `sync` は、転送元になく NFS で書かれたファイルとディレクトリを消しました。`--dry-run` はそれらを削除対象として一覧に出し、`copy` は消しませんでした（2026-12-25、各 1 回、[記録](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。NFS と SMB の側の記録の所在は、Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)にあります。
- `sync` は、向きを取り違えるとボリュームのデータを消すので、初めて実行するときは `--dry-run` を付けます。251 ファイルのローカルのディレクトリで、1 ファイルを消して再実行すると、転送先の同じファイルが削除されました（2026-12-06、1 回）。
- サーバー側コピーには、コピーの向きに合わせた `--s3-storage-class` を付けます（表は「設定手順」）。付けないと、コピー元のストレージクラスを、コピー先への要求にそのまま付けて送ります（rclone 1.76.0 のソースの読み取りと、2026-12-24 の模擬のエンドポイントでの要求の確認）。汎用バケットのオブジェクトは `STANDARD`、アクセスポイントのオブジェクトは `FSX_ONTAP` として送られるため、指定しないと「設定手順」の表の失敗になりました（各 1 回、256 MiB）。`--s3-storage-class` を指定すると、指定した値が優先されます。ローカルのファイルをアップロードする `copyto` は、ストレージクラスを付けないので、指定なしで成功しました。
- 5 GiB を超えるコピー元でも、追加の指定なしで `copyto` を使えます。コピー元が `--s3-copy-cutoff`（既定 4.656 GiB、最大 5 GiB）を超えるため、マルチパートのコピーに切り替わり、6 GiB で成功しました（2 パート、両方向、各 1 回。[2026-12-06 の記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)に、5 GiB の境界の記録の所在があります。
- 移行後の中身の確認に、`rclone check` の既定と `--checksum` は使いません。アクセスポイントの ETag が MD5 ではなく、`check` が `hashes could not be checked` と数えて、`0 differences` と表示するためです（64 MiB の 1 件と、251 ファイルのすべて。どれも単一パートでアップロードしたオブジェクト）。`0 differences` は、中身の一致を示しません。
- 中身は、ボリュームを NFS でマウントして `sha256sum` か `md5sum` を求め、元と突き合わせて確かめます。この方法で、取得したファイルの一致を確かめました（2026-12-06 と 2026-12-21）。`--size-only` はサイズだけを比べ、251 ファイルが一致しました。
- `--download` は、rclone の文書ではデータを取得して比べる指定です。模擬のエンドポイントでは `GET` の発行を確認しました（2026-12-24）。アクセスポイントで、内容の食い違いを検出できるかは、測っていません（理由: 範囲外）。
- マルチパートでアップロードしたオブジェクトの `check` は、測っていません（理由: 範囲外。マルチパートの記録の所在は[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)）。
- ほかのクラウドから移すときは、まず公開バケットで試します。Google Cloud Storage の公開バケット（7 ファイル、合計 637 バイト）から、バケットを経由せずにアクセスポイントへコピーできました。NFS で読んだ md5 が、Cloud Storage が返す md5 と一致しました（2026-12-21、1 回）。認証が要る移行元、件数の多い移行、大きなファイルは、測っていません（理由: 範囲外。記録の目的は成否の確認）。
- 測っていないこと: `provider` を `AWS` 以外にした設定、`force_path_style = true` での大きなオブジェクトとサーバー側コピー、Dropbox と Google Drive からの移行（いずれも理由: 範囲外）。SaaS からの移行の計画は、Adoption-Playbook の[SaaS 移行のノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/playbooks/03-migrate/notes/saas-source-migration-scoping.md)にあります。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 差分同期と、リモートの種類をまたぐ転送 |
| 制約 | `provider = AWS` が要る。サーバー側コピーはコピーの向きでストレージクラスを指定する。`check` はハッシュを比べられない。`sync` は転送先のファイルを削除する |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

- クライアント側に残るものは、設定ファイルの `[ap]` と `[gcs]` の節です。`rclone config file` で場所を確かめ、そこから削除します。
- 転送が途中で失敗したときに、完了していないマルチパートアップロードが残るかは、測っていません（理由: 範囲外。マルチパートの記録の所在は、Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)にあります）。残る場合の一覧と中止は、[AWS CLI のパターン](../aws-cli/README.md)のスクリプトで行います。
- `sync` で消したファイルは、S3 側では戻せません。アクセスポイントは S3 のバージョニングに対応しないためです。ボリュームの Snapshot で戻せるかは、このリポジトリでは測っていません（理由: 範囲外）。
- 検証用に作ったボリュームとアクセスポイントの撤去は、[実機確認の手順書](../../../benchmarks/stage3-runbook.md)の後片付けに従います。

## 確認水準と出典

測った環境は、ap-northeast-1 の FSx for ONTAP（第 1 世代の単一 AZ）の UNIX セキュリティスタイルのボリューム、VPC 起点でファイルシステムユーザーが `root` のアクセスポイント、同じサブネットの EC2（Amazon Linux 2023）です。各操作は 1 回です。

| 項目 | 水準 | 出典 |
|---|---|---|
| 公開されている版 | `D` | [rclone リリース](https://github.com/rclone/rclone/releases)。2026-12-24 に v1.76.1（2026-12-09 公開）が最新でした（2026-12-04 は v1.76.0） |
| 測った版 | `M` | 1.76.0（実機）、1.76.1（模擬のエンドポイントだけ、2026-12-24）。1.76.1 の実機での結果と、より新しい版は測っていません |
| S3 バックエンドの設定項目 | `D` | [rclone の S3 ドキュメント](https://rclone.org/s3/)、2026-11-24 と 2026-12-24 |
| 設定手順と確認手順 | `M` | [2026-11-24 の記録](../../../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-11-30 の記録](../../../benchmarks/records/2026-11-30-client-tools-followup.md)。オブジェクトは 64 MiB まで |
| `sync`、`check`、`mtime` | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md)（251 ファイル） |
| サーバー側コピーのストレージクラス | `M` | [2026-11-24 の記録](../../../benchmarks/records/2026-11-24-client-tools-stage3.md)、[2026-11-27 の記録](../../../benchmarks/records/2026-11-27-client-tools-additional.md)（256 MiB）、2026-12-06 の記録（6 GiB）、[2026-12-24 の要求の確認](../../../benchmarks/records/2026-12-24-client-request-check.md) |
| Google Cloud Storage からのコピー | `M` | [2026-12-21 の記録](../../../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md) |
