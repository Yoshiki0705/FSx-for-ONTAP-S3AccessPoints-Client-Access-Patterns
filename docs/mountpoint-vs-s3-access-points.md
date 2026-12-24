# Mountpoint for Amazon S3 と S3 Access Points の使い分け

🌐 **言語**: **日本語** | [English](mountpoint-vs-s3-access-points.en.md)

> **区分**: 表の内容は、2026-11-24 に読んだ公式文書の記載に、実機で確かめた結果（日付と記録へのリンク付き）を足したものです。出典 ID は [ツールの事実確認](tool-facts.md) の出典一覧にあります。実機で確かめた結果の全体は、最後の節にあります。実機で確かめた結果は、ap-northeast-1 の第 1 世代 `SINGLE_AZ_1` ファイルシステム（UNIX セキュリティスタイルのボリューム、クライアントは Amazon Linux 2023 の EC2）で、各操作を 1 回ずつ実行したものです。`C` は未確認、つまり文書に記載がなく、実機でも確かめていない項目です。

FSx for ONTAP のデータを使う経路は、次の 3 つです。このページは、3 つの経路の制約を同じ軸で並べ、選ぶ手がかりを示します。どの経路にも向く場面と向かない場面があり、順位は付けません。

## 比べる 3 つの経路

| 記号 | 経路 | 入口 | FSx for ONTAP での前提 |
|---|---|---|---|
| a | Mountpoint for Amazon S3 でアクセスポイントをマウントする | `mount-s3 <エイリアス> <マウント先>`。同じ目的で `rclone mount` も使える（挙動の差は[記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)） | Mountpoint が FSx for ONTAP のアクセスポイントを受け付けるか、文書に記載なし。2026-11-24（1.24.0）と 2026-12-06（1.25.0）に、マウントと基本の操作が動くことを各 1 回確認した（[下の節](#fsx-for-ontap-のデータに-mountpoint-を使う根拠の有無)） |
| b | S3 API を直接使うツール（AWS CLI、s5cmd、rclone）でアクセスポイントを使う | `aws s3 ...`、`s5cmd ...`、`rclone ...` | ARN またはエイリアスを指定できる。AWS CLI は文書にあり（S6）、s5cmd と rclone は文書に記載がなく、2026-11-24 の測定でエイリアスを受け付けた（各 1 回） |
| c | FSx for ONTAP のボリュームを NFS または SMB で直接マウントする（参考） | OS の `mount` | アクセスポイントを付けても、NFS と SMB での動作は変わらない（S4） |

## 軸ごとの制約

| 軸 | a: Mountpoint | b: S3 API のツール | c: NFS または SMB（参考） | 出典 |
|---|---|---|---|---|
| ファイル名の変更 | S3 の汎用バケットでは、リネームを模倣しない。リネームは S3 Express One Zone だけが対象。汎用バケットでも FSx for ONTAP のアクセスポイントでも `Function not implemented` で失敗した（1.24.0 と 1.25.0）。1.25.0 のログでは、Mountpoint が名前の変更の要求を S3 へ送り、どちらも HTTP 501 `NotImplemented` を返した（クライアント側の拒否ではなく、サービスの応答） | FSx for ONTAP のアクセスポイントの対応表に、リネームに当たる操作はない（部分的な一覧）。Transfer Family の文書は、リネームと追記が使えないと書く | NFS でリネームし、S3 API で新しい名前を一覧できた（2026-11-27、1 回。[記録](../benchmarks/records/2026-11-27-client-tools-additional.md)） | S14、S17 |
| 追記 | S3 Express One Zone のディレクトリバケットだけが対象。`--incremental-upload` が要る。汎用バケットでも FSx for ONTAP のアクセスポイントでも `Operation not permitted` で失敗した（`--allow-overwrite --allow-delete` を付けても同じ。`--incremental-upload` は付けていない） | `PutObject` は全体を書き直す形（S3 API の一般仕様、`C`） | NFS で追記し、S3 API で追記後の内容と大きさを読めた（2026-11-27、1 回） | S14、S17 |
| 上書き | 既定では新規ファイルの作成だけ。ただし、存在確認のあとに別のクライアントが同じキーを作ると、書き込みの完了時に置き換わりうる（S14。キャッシュを有効にすると、この窓が広がる）。FSx for ONTAP のアクセスポイントでの競合の起き方は、測っていません（理由: 範囲外。条件付き書き込みは、AWS の文書が未対応と書きます）。上書きは `--allow-overwrite` と切り詰めての書き込みが要る。`--allow-overwrite --allow-delete` を付けると、上書きと削除が成功した（1.24.0 と 1.25.0） | `PutObject` で同じキーに書ける。条件付き書き込みは未対応 | ファイルシステムの操作として実行できる（`C`） | S1、S14 |
| ディレクトリ | キーの `/` から推定する。`mkdir` はローカルだけの操作。ただし、同名のキーのプレフィックスが既にあると `File exists` で失敗した（`--allow-overwrite --allow-delete` を付けた 1.25.0 のマウントで 1 回。汎用バケットも同じ。[記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。既存のディレクトリは削除もリネームもできない | キーのプレフィックスとして一覧する。S3 API でプレフィックス付きのキーを書くと、NFS には同名のディレクトリ（モード 777）ができた（2026-11-27、各 1 回） | 実ディレクトリを作成、削除できる（`C`） | S14 |
| メタデータ | 所有者や権限の変更を模倣しない。更新日時とサイズは限定的で、変更できない | オブジェクトのメタデータ。NFS から見た所有者とモードは、書いたアクセスポイントのファイルシステムユーザーに従った（[記録](../benchmarks/records/2026-11-27-client-tools-additional.md)）。S3 側のメタデータとして見えるかは、確認していない | ファイルの所有者、権限、ACL を持つ | S4、S14 |
| 権限の判定場所 | プロセスの IAM 認証情報で S3 側が判定し、その後に、アクセスポイントに設定したファイルシステムユーザーの権限で判定する。ローカルでは、既定でマウントしたユーザーだけが読める（`--allow-other` で広げる） | IAM とアクセスポイントのポリシーで判定し、その後にファイルシステムユーザーの権限で判定する | クライアントの ID を、ボリュームのセキュリティスタイル（UNIX のモードビットか NFSv4 ACL、NTFS の ACL）で判定する | S4、S14 |
| ネットワーク経路 | S3 のエンドポイントへ HTTPS。VPC 起点のアクセスポイントなら、同じ VPC の VPC エンドポイントを通す。インターフェイスエンドポイントを使うときは、プライベート DNS を有効にしない限り `--endpoint-url` が要る（ゲートウェイエンドポイントは自動で使われる） | 同じ。ツールによって `--endpoint-url` の扱いが違う（s5cmd はパススタイルに戻る） | SVM のエンドポイントへ、ファイルプロトコルで直接（`C`: 未確認。このページでは出典を取っていない） | S3、S9、S13 |
| キャッシュ | メタデータとデータの任意のキャッシュがある。有効にすると、メタデータの有効期間は既定で 1 分。キャッシュを有効にしなくても、他のクライアントが変更または削除したオブジェクトは、直前に Mountpoint でアクセスしていれば、`stat` で最大 1 秒（既定）古いメタデータが見える | ツール側のキャッシュは持たない（`C`） | NFS と SMB のクライアントのキャッシュに従う（`C`） | S14 |
| 向く用途 | Mountpoint が想定する用途（S3 の大きなオブジェクトを、多くのクライアントから高いスループットで読む。新規ファイルを 1 つのクライアントから順に書く）。FSx for ONTAP のアクセスポイントでのスループットは測っていません（理由: 範囲外。どの記録も性能の数値を取っていない） | 一括コピー、同期、バッチ。サーバー側コピー（[サーバー側コピー](server-side-copy.md)） | POSIX の操作（リネーム、追記、権限変更）を要するアプリケーション | S14 |

## 選び方

| 条件 | 先に検討する経路 | 確認が要ること |
|---|---|---|
| アプリケーションはファイルのパスしか受け付けず、データの正本が FSx for ONTAP のボリュームにある | c | クライアントの ID と ACL の設計。ボリュームへのネットワーク到達 |
| アプリケーションはファイルのパスしか受け付けず、データの正本が S3 の汎用バケットにある | バケットを Mountpoint でマウントする（このページの経路の外） | 両者の間でデータを写すなら、[サーバー側コピー](server-side-copy.md) |
| 一括コピー、定期同期、バッチの取り込み | b | ツールがアクセスポイントのエイリアスを受け付けるか、AWS の対応表（[互換性マトリクス](compatibility-matrix.md#ツールが使う-s3-操作と対応表の照合)）が未対応とする操作を発行しないか |
| リネーム、追記、権限変更を使うアプリケーション | c | S3 API 側から同じデータをどう使うか |
| S3 側の権限を IAM とアクセスポイントで絞りたい | b | アクセスポイントのファイルシステムユーザーの権限が、実際の上限になる点 |
| 別アカウントのバケットとの間でデータを移す | b | 同一リージョンのコピーだけ。[サーバー側コピー](server-side-copy.md) |
| IAM ロールで S3 を読む Linux の計算環境から、NFS または SMB で書かれたデータを読む（NFS のエクスポートや AD への参加を用意しない） | a | アプリケーションがリネーム、追記、既存ファイルの編集をしないこと。サポートの対象かは文書に書かれていないので、使う操作を先に試す |

## FSx for ONTAP のデータに Mountpoint を使う根拠の有無

2026-12-06 に、Mountpoint を FSx for ONTAP のアクセスポイントに使う用途を、AWS の文書、AWS のブログ、AWS re:Post、Mountpoint の GitHub の Issue で探しました。この使い方を示す公開の資料は見つかりませんでした。見つからないことは、用途がないことの証明ではありません。

読んだ資料の記述は次のとおりです（2026-12-06 に閲覧）。README は全文を読みました。ブログとユーザーガイドは、本文の全文を取得して、Mountpoint と mount の語を検索しました。

| 資料 | 記述 |
|---|---|
| [Mountpoint の README](https://github.com/awslabs/mountpoint-s3/blob/main/README.md)（S16） | Amazon S3 のために設計されている。向く使い方として、S3 の大きなオブジェクトを多数のインスタンスから読む、大きなデータの一部を事前に予測できないまま読む、出力を S3 へ直接書く、の 3 つを挙げる。S3 に似た API を持つ他のストレージでは動く場合があるが、サポートの対象外とする |
| AWS Storage Blog「[Bridge legacy and modern applications with Amazon S3 Access Points for Amazon FSx](https://aws.amazon.com/blogs/storage/bridge-legacy-and-modern-applications-with-amazon-s3-access-points-for-amazon-fsx/)」（2026-03-05 掲載） | ファイルを使う既存のアプリは、EC2 から NFS か SMB でファイルシステムをマウントする。コンテナのアプリは、AWS SDK でアクセスポイントを使う。Mountpoint は出てこない | <!-- allow:naming: verbatim page title -->
| FSx for ONTAP ユーザーガイド「[Accessing your data via Amazon S3 access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/accessing-data-via-s3-access-points.html)」 | アクセスポイントの目的は、S3 で動くアプリとサービスから、ファイルのデータを移さずに使うこと。Mountpoint は出てこない |

このリポジトリでは、次のように扱います。

- ファイルのパスを使うアプリが FSx for ONTAP のボリュームのデータを使うなら、NFS か SMB でボリュームをマウントします（経路 c）。Mountpoint の書き込みの制約（上書き、追記、リネーム）を受けません。
- データの正本が S3 の汎用バケットにあり、ファイルのパスで読むなら、そのバケットを Mountpoint でマウントします。Mountpoint の README が想定する使い方です。ボリュームとバケットの間でデータを写すときは、[サーバー側コピー](server-side-copy.md)を使います。
- IAM ロールで S3 を読む Linux の計算環境から、NFS または SMB で書かれたデータを読む場合は、Mountpoint でアクセスポイントをマウントする形が選択肢になります（「選び方」の表の最終行）。マウントと基本の操作は、2026-11-24 と 2026-12-06 に動くことを確かめました。
- ほかのクライアントツールの利用者の課題と、FSx for ONTAP に集めたときの形は、[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。

## 実機で確かめた結果

経路 a と経路 b は、2026-11-24 に 1 回ずつ実機で確かめました（[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)）。Mountpoint 1.24.0 は、FSx for ONTAP のアクセスポイントをエイリアスでも ARN でもマウントできました。新規書き込みと読み出しは成功しました。既定のフラグでは、上書き、追記、削除が `Operation not permitted`、リネームが `Function not implemented` で失敗しました。`--allow-overwrite --allow-delete` を付けると、上書きと削除が成功し、リネームと追記は失敗しました。どの結果も、同じ回の通常のバケットのマウントと同じでした。

2026-12-06 には、Mountpoint 1.25.0 で同じ種類の 20 項目（既定のフラグで 10 項目、`--allow-overwrite --allow-delete` を付けて 10 項目）を、バケットのマウントとアクセスポイントのマウントの両方で実行し、成否が 20 項目とも一致しました（[2026-12-06 の記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md#mountpoint-1250)）。`--allow-overwrite --allow-delete` を付けたマウントの `mkdir` は、同名のキーのプレフィックスが既にあるため、両方で `File exists` で失敗しました。

`rclone mount`（`--vfs-cache-mode writes`）は、Mountpoint が拒否するリネームと追記を実行できました。ファイルの名前の変更は、同じアクセスポイントの中のサーバー側コピーと削除の 2 段で行われ、`chmod 600` は成功しても NFS から見たモードは 644 のままでした。シンボリックリンクは `--links` を付けないと失敗しました（2026-12-06、各 1 回。[記録](../benchmarks/records/2026-12-06-client-tools-aggregation.md)）。

経路 c は、2026-11-27 に NFS v4.1 のマウントで、S3 API と同じファイルを読み書きできることを確かめました（[2026-11-27 の記録](../benchmarks/records/2026-11-27-client-tools-additional.md)）。
