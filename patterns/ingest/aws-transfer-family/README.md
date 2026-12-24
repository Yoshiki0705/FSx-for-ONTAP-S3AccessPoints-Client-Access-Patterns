# AWS Transfer Family: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: `M` は、このリポジトリの実機で実行して結果を記録に残したもの（成功とは限りません）、`D` は公式文書に書かれているもの、`C` はどちらでもないものです（[凡例](../../../docs/compatibility-matrix.md)）。
>
> **結果**: AWS Transfer Family の SFTP で、Amazon FSx for NetApp ONTAP（以下、FSx for ONTAP）のアクセスポイントのエイリアスを使い、アップロード、取得、削除、ディレクトリの作成、既存のキーへの上書きが成功しました。5,905,580,032 バイト（5.5 GiB）のアップロードも 130 秒で成功し、NFS で SHA-256 が元と一致しました。失敗したのは、リネーム、一時名でアップロードしてからのリネーム、追記（いずれも `Operation unsupported`）と、ネットワーク起点が VPC のアクセスポイントへの接続（`Permission denied`）です。インターネット起点のアクセスポイントに `aws:SourceVpc` で VPC の外を拒否するポリシーを付けると、Transfer Family も拒否されました（2026-12-05 と 2026-12-06、各 1 回）。FTP、FTPS、AD の認証、カスタムの ID プロバイダ、WinSCP は測っていません（FTP と FTPS の記載は、Adoption-Playbook の[SFTP などの経路のノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/playbooks/02-design/notes/how-end-users-reach-the-data.md)と、FSx-for-ONTAP-Container-Datastore-Patterns の `docs/ja/s3-access-points-usecase-map.md` にあり、どちらも AWS の文書に基づきます。記録の所在は[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)にあります）。
>
> **最初の 1 回**: インターネット起点のアクセスポイント、Transfer Family のサーバー、ロール、ユーザーを用意し（「設定手順」）、「確認手順」の 5 行を、`<エイリアス>` などを置き換えて実行します。エイリアスの取得コマンドは「置き換える値」の表にあります。

## 概要と対象の利用場面

SFTP クライアントから、Transfer Family を通して、ボリュームのファイルを読み書きする構成です。Transfer Family は、アクセスポイントのエイリアスに対して S3 の API を呼びます（[Access your FSx for NetApp ONTAP file systems with Transfer Family](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html)）。取引先や外部の利用者に、SFTP でボリュームのファイルを渡したり受け取ったりする用途が対象です。

## 前提

- アクセスポイントの仕様と上限は、Adoption-Playbook（このリポジトリの上位の索引）の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にあります。このページには書き写しません。
- AWS の文書が挙げる条件（`D`、2026-12-24 に閲覧）: ONTAP 9.17.1 以降のファイルシステム、ファイルシステムとアクセスポイントが同じリージョンと同じアカウントにあること。測定したファイルシステムの ONTAP バージョンは、2026-12-05 と 2026-12-06 には読んでいません（同じファイルシステムで 2026-11-27 に 9.19.1P4）。
- アクセスポイントのネットワーク起点は、インターネットにします。Transfer Family からの要求は VPC の外から来るので、VPC 起点のアクセスポイントは拒否します（AWS の文書。記録でも、VPC 起点では一覧もアップロードも `Permission denied` でした）。Transfer Family とアクセスポイントの間の通信は、AWS のバックボーンを通ると AWS の文書は書いています。
- インターネット起点にする影響: インターネット起点のアクセスポイントは、ネットワークでは絞れません。判定は、IAM ロールとアクセスポイントのポリシー、ファイルシステムユーザーの権限だけです。`aws:SourceVpc` で VPC の外を拒否すると、Transfer Family も拒否されました（2026-12-06、1 回）。ブロックパブリックアクセスの設定がインターネット起点のアクセスポイントにどう作用するかは、測っていません（理由: 範囲外）。同じボリュームには、アクセスポイントを複数付けられます。2026-11-27 の記録では、VPC 起点 2 つとインターネット起点 1 つの計 3 つを付けました。Transfer Family 専用にインターネット起点のアクセスポイントを 1 つ別に作り、他のツールは VPC 起点のアクセスポイントに接続すれば、インターネット起点にする範囲を Transfer Family の経路に限れます。この分け方で Transfer Family と他のツールを併用した実機の検証は、していません（理由: 範囲外）。
- ファイルシステムユーザーの権限: Transfer Family の利用者ができる操作は、アクセスポイントに設定したファイルシステムユーザーの権限で決まります（[FSx for ONTAP ユーザーガイド](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html)）。

## 構成と流れ

SFTP クライアントが Transfer Family のサーバーに接続し、認証されると、Transfer Family が、ユーザーに結び付けた IAM ロールを引き受けて、アクセスポイントへ S3 の API を呼びます。IAM ロールとアクセスポイントのポリシーで判定したあと、ファイルシステムユーザーの権限で判定します。測定の構成は、SFTP だけのサーバー（ドメインは S3、サービスが管理するユーザー）を VPC に置き、Elastic IP を付けて公開し、セキュリティグループで操作者の接続元 IP の 22 番だけを許可した形です。2026-12-06 の 5.5 GiB の確認は、同じ VPC の中から、サーバーの内部 IP に接続して行いました。

## 設定手順

### 置き換える値

| 値 | 意味 | 取得方法 |
|---|---|---|
| `<エイリアス>` | アクセスポイントのエイリアス。ユーザーのホームの対応づけに使う | `aws fsx describe-s3-access-point-attachments --region <リージョン> --names <アクセスポイント名> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text`（`<リージョン>` と `<アクセスポイント名>` は作ったときの値。[AWS CLI のパターン](../aws-cli/README.md)の「置き換える値」の表と同じコマンド） |
| `<アクセスポイントの ARN>` | アクセスポイントの ARN。IAM ロールのポリシーの `Resource` に使う（エイリアスは使えない） | 上のコマンドで、`--query` を `S3AccessPointAttachments[0].S3AccessPoint.ResourceARN` にする |
| `<サーバー ID>` | Transfer Family のサーバーの ID（`s-` で始まる） | `aws transfer list-servers` |
| `<ロールの ARN>` | 下のポリシーを付けた、Transfer Family 用の IAM ロールの ARN | IAM のコンソールか `aws iam get-role` |
| `<ユーザー名>` と `<プレフィックス>` | SFTP のユーザー名と、そのユーザーのホームにするキーの前半 | 自分で決める |

### IAM ロールのポリシー

AWS の文書の例です（`D`）。`Resource` にはエイリアスではなくアクセスポイントの ARN を書きます。測定したロールは、2 つのアクセスポイントの読み書きだけを許可しました。

ロールの信頼ポリシーは、`Principal` の `Service` を `transfer.amazonaws.com`、`Action` を `sts:AssumeRole` にします（[Create an IAM role and policy](https://docs.aws.amazon.com/transfer/latest/userguide/requirements-roles.html)、2026-12-24 に閲覧）。コンソールで作るなら、信頼されたエンティティの種類に「AWS のサービス」、ユースケースに「Transfer」を選びます（[Access your FSx for NetApp ONTAP file systems with Transfer Family](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html)）。AWS は、混乱した代理の問題を避けるため、`aws:SourceAccount`（サーバーの持ち主のアカウント）と `aws:SourceArn`（`arn:aws:transfer:<リージョン>:<アカウント ID>:user/*`）の条件を付けることを勧めています。測定したロールの信頼ポリシーの本文は、記録に残していません。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowFileOperations",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:GetObjectTagging", "s3:PutObjectTagging"],
      "Resource": "<アクセスポイントの ARN>/object/*"
    },
    {
      "Sid": "AllowDirectoryOperations",
      "Effect": "Allow",
      "Action": ["s3:ListBucket", "s3:GetBucketLocation"],
      "Resource": "<アクセスポイントの ARN>"
    }
  ]
}
```

### ユーザーの作成

サーバーは、AWS の手順で作ります。測定したサーバーは、VPC に置いてインターネット向け（Internet Facing）にし、サブネットごとに Elastic IP とセキュリティグループを選ぶ形です（[Create a server in a virtual private cloud](https://docs.aws.amazon.com/transfer/latest/userguide/create-server-in-vpc.html)、2026-12-24 に閲覧）。VPC に置かない公開エンドポイントの作り方は [Create an SFTP-enabled server](https://docs.aws.amazon.com/transfer/latest/userguide/create-server-sftp.html) にあり、公開エンドポイントはセキュリティグループで通信を絞れないと、その文書は書いています。測定したサーバーの作成コマンドは、記録に残していません。下の `create-user` の引数も、AWS の文書の形に合わせたもので、測定で実行したものと同じかは確かめていません。ユーザーのホームは、論理ディレクトリで、アクセスポイントのエイリアスの下のキーの前半に対応づけます。ARN や仮想ホスト形式の URI は使えず、エイリアスだけが使えます（AWS の文書）。

```bash
aws transfer create-user \
    --server-id <サーバー ID> \
    --user-name <ユーザー名> \
    --role <ロールの ARN> \
    --home-directory-type LOGICAL \
    --home-directory-mappings '[{"Entry": "/", "Target": "/<エイリアス>/<プレフィックス>"}]'
```

SSH の公開鍵は、`create-user` の `--ssh-public-key-body` か、`aws transfer import-ssh-public-key` で登録します。

### SFTP クライアントの設定

一時名でアップロードしてからリネームする機能、転送の再開、追記を、無効にします（AWS の文書。WinSCP は「Endurance」の設定で、一時名への転送を無効にします）。測定には、OpenSSH の `sftp` を使いました。WinSCP は測っていません（理由: 範囲外。記録の目的は SFTP の成否の確認）。

## 確認手順

数分で終わる確認です。操作の前に、AWS CLI で同じエイリアスを一覧し、アクセスポイント自体が使えることを確かめます（対照）。

```bash
aws s3api list-objects-v2 --bucket <エイリアス> --max-keys 1
echo hello > ./check.txt
printf 'ls\nput check.txt check.txt\nget check.txt check.copy.txt\nrm check.txt\n' > batch.txt
sftp -b batch.txt -i <秘密鍵のパス> <ユーザー名>@<サーバーのエンドポイント>
sha256sum ./check.txt ./check.copy.txt
```

- 1 行目（対照）: 成功することを確かめます。ここで失敗するなら、Transfer Family ではなく IAM、ネットワーク起点、エイリアスの綴りを調べます。
- 4 行目: 一覧、アップロード、取得、削除が、エラーなしで終わります。
- 5 行目: 2 つのハッシュが一致すれば、取得したファイルは元と同じです（macOS では `shasum -a 256`）。
- 失敗したとき、記録で観測した原因は、アクセスポイントのネットワーク起点が VPC のとき（`readdir("/"): Permission denied`、アップロードは `dest open ... Permission denied`）と、`aws:SourceVpc` の拒否を付けたとき（`Permission denied`）です。どちらも、拒否の理由は SFTP のメッセージに出ません。サービスの裏で S3 の API が返したエラーは、CloudTrail を読んでいないので確認していません（理由: 範囲外）。

## 既知の制約

- アクセスポイント側の制約は、Adoption-Playbook の制約ノートにあります。
- SFTP クライアントは、一時名でアップロードしてからのリネーム、転送の再開、追記を無効にしてから使います。リネーム、一時名でアップロードしてからのリネーム、追記は、`Operation unsupported` で失敗しました（2026-12-05、各 1 回）。一時名でアップロードする SFTP クライアントでは、アップロード自体は成功し、リネームで失敗して、一時名のファイルがボリュームに残ります。AWS の文書も、リネームと追記は対応しないと書きます。
- Transfer Family で使うアクセスポイントのネットワーク起点は、インターネットにします。ネットワーク起点が VPC のアクセスポイントは、一覧もアップロードも `Permission denied` でした（2026-12-05、1 回）。インターネット起点のアクセスポイントに、`aws:SourceVpc` で VPC の外を拒否するポリシーを付けると、1 MiB と 5.5 GiB のアップロードが `Permission denied` になり、ポリシーを外すと成功しました（2026-12-06、1 回）。VPC の外のサービスを使うアクセスポイントには、この拒否を付けられません。
- 大きなファイルを送る前に、1 つのオブジェクトの上限（50 GiB。AWS の文書）と、測った最大の大きさ（5.5 GiB）を確かめます。
  - 観測: 5,905,580,032 バイト（5.5 GiB）のアップロードは、130 秒で成功し、NFS で同じ大きさのファイルが見え、SHA-256 が元と一致しました（2026-12-06、1 回）。成功した操作は、アップロード、取得（SHA-256 が元と一致）、削除、ディレクトリの作成と削除、別名でのアップロード、既存のキーへの上書きです。
  - 根拠の食い違い: FSx-for-ONTAP-Container-Datastore-Patterns の `docs/ja/s3-access-points-usecase-map.md` によると、AWS Storage Blog の SFTP の記事は 1 ファイル 5 GB と書いており、その文書はこの食い違いを未解決として整理しています。5.5 GiB が成功した記録は、その材料になります。
  - 測っていないこと: 5.5 GiB を超えるアップロード（理由: 範囲外）。5 GiB の境界の記録の所在は、Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)にあります。
- 測っていないこと: FTP、FTPS、AD の認証、カスタムの ID プロバイダ、WinSCP などの他の SFTP クライアント、並列の転送と性能（いずれも理由: 範囲外。記録の目的は SFTP の成否の確認）。Adoption-Playbook と FSx-for-ONTAP-Container-Datastore-Patterns は、FTP と FTPS を AWS の文書に基づいて記載しており、実測ではありません。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | SFTP でボリュームのファイルを渡したり受け取ったりする用途。リネームと追記を使わない SFTP クライアント |
| 制約 | ネットワーク起点がインターネットのアクセスポイントが要る。`aws:SourceVpc` の拒否は付けられない。リネームと追記は使えない |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

- 作ったものを、依存の少ない順に削除します: Transfer Family のユーザー、サーバー、サービス用の IAM ロール、Elastic IP、セキュリティグループ。記録では、削除したあとに各リソースを describe で読み戻し、`ResourceNotFoundException`、`InvalidAllocationID.NotFound`、`InvalidGroup.NotFound`、`NoSuchEntity` を確認しました（2026-12-05）。
- 一時名でアップロードして失敗したファイルがボリュームに残った場合は、SFTP の `rm` で消します。
- SFTP で上書きや削除をしたファイルは、S3 側では戻せません。アクセスポイントは S3 のバージョニングに対応しないためです。ボリュームの Snapshot で戻せるかは、このリポジトリでは測っていません（理由: 範囲外）。
- 検証用に作ったボリュームとアクセスポイントの撤去は、[実機確認の手順書](../../../benchmarks/stage3-runbook.md)の後片付けに従います。

## 確認水準と出典

測った環境は、ap-northeast-1 の FSx for ONTAP（第 1 世代の単一 AZ）の UNIX セキュリティスタイルのボリューム、ファイルシステムユーザーが `root` のアクセスポイント、操作者の Mac の OpenSSH の `sftp` です。各操作は 1 回です。

| 項目 | 水準 | 出典 |
|---|---|---|
| 構成、IAM、制約の記載 | `D` | [Transfer Family と FSx for ONTAP](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html)、2026-12-24 |
| SFTP の操作（1 MiB と 512 KiB）と、ネットワーク起点の拒否 | `M` | [2026-12-05 の記録](../../../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md) |
| 5.5 GiB のアップロードと、`aws:SourceVpc` の拒否 | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)。5 GiB の境界の所在は、Adoption-Playbook の[確認済みの所在マップ](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)にもある |
| FTP、FTPS、AD の認証、カスタムの ID プロバイダ、WinSCP | `C` | ここでは測っていません。FTP と FTPS は、Adoption-Playbook の[SFTP などの経路のノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/playbooks/02-design/notes/how-end-users-reach-the-data.md)が AWS の文書に基づいて記載しています |
