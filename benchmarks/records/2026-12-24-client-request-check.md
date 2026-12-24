# 2026-12-24 クライアントの要求の確認（模擬エンドポイント、AWS に接続しない）
🌐 **言語**: **日本語** | [English](2026-12-24-client-request-check.en.md)
> **区分**: クライアントの要求の確認（AWS に接続しない）です。サンプル測定ではありません。この記録の「模擬エンドポイント」は、AWS に接続せず、手元で立てた疑似の S3 エンドポイントです。クライアントが送る要求（ヘッダー）だけを確かめました。Amazon FSx for NetApp ONTAP（以下、FSx for ONTAP）の S3 Access Points の応答は再現しません。このため、この記録は成功や失敗を示すものではなく、クライアントがどのヘッダーを送るかだけを示します。サーバーの挙動を確かめた結果は、[2026-11-24](2026-11-24-client-tools-stage3.md)、[2026-12-05](2026-12-05-transfer-family-and-awscli-2-43-2.md)、[2026-12-06](2026-12-06-unmeasured-items-recheck.md) の記録にあります。

手元の Mac で、127.0.0.1 の模擬 S3 エンドポイントを起動し、rclone、AWS CLI、s5cmd が送る要求（メソッド、パス、ヘッダー）を 1 件ずつ記録しました。確かめたのは、rclone の既定のストレージクラスとサーバー側コピー、`force_path_style` の効き方、`rclone check`、AWS CLI の `--no-overwrite` と `If-None-Match`、マルチパートの閾値、s5cmd の `cp -n`、`--endpoint-url` のパス形式です。実機の記録が「なぜそうなったか」を、クライアントの送信内容から説明するために行いました。
## 環境欄
| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261224-client-request-check |
| 測定日 | 2026-12-24 21:36〜21:38（日本時間。要求の時刻 12:36〜12:38 UTC を換算） |
| リージョン | なし（AWS に接続していない）。署名に入るリージョンはダミーの `us-east-1` |
| FSx for ONTAP の構成 | なし。FSx for ONTAP のファイルシステムは作っていない |
| ONTAP バージョン | なし（ONTAP には接続していない） |
| S3 Access Points の設定 | なし。S3 Access Points は作っていない。接続先は 127.0.0.1:18080 の Python 製の模擬 S3 エンドポイント。HEAD の応答（`x-amz-storage-class`、ETag、存在の有無）は項目ごとに設定した |
| クライアント | 手元の Mac（macOS、arm64。AWS CLI の出力では Darwin 27.0.0）。ネットワークはループバックのみ |
| ツールと版 | rclone v1.76.1（go1.27.5、darwin/arm64）、s5cmd v2.3.0-991c9fb（darwin/arm64）、AWS CLI 2.38.3（既に導入済み）。mount-s3 は macOS で動かないため対象外。入手元は下の表 |
| オブジェクトサイズ | 5 バイト（`hello`）、8,388,607 バイト、8,388,608 バイト、9,437,184 バイト、20 MiB（20,971,520 バイト） |
| 並列度 | 各ツールの既定 |
| 繰り返し回数と集計 | 各項目 1 回。集計なし |
| 測定区分 | クライアントの要求の確認（AWS に接続しない）。サンプル測定でも本番見積りでもない |
| 結果 | 下の各表。要求のメソッド、パス、ヘッダー、コマンドの終了コード。性能の数値はない |
| 再現手順 | 下の「再現に要るコマンドの形」 |
| 後片付け | AWS のリソースは作っていない。模擬エンドポイントのプロセスは動いていない（2026-12-24 に確認） |

既存の記録で使った版は、rclone 1.76.0、AWS CLI 2.38.0（[2026-12-05 の記録](2026-12-05-transfer-family-and-awscli-2-43-2.md)の一部の操作は 2.43.2）、s5cmd 2.3.0 です。この記録の版は、rclone が 1.76.1、AWS CLI が 2.38.3、s5cmd が v2.3.0-991c9fb です。rclone は既存の記録より新しい版です。AWS CLI の 2.38.3 は、2.38.0 より新しく、2.43.2 より古い版です。s5cmd は v2.3.0 のリリースのバイナリで、`s5cmd version` の表記にコミットが付いているだけです。既存の記録の挙動をこの記録で裏づけるときは、この版の違いを前提にします。

| ツール | 版 | 入手元と照合 |
|---|---|---|
| rclone | v1.76.1 | downloads.rclone.org の `rclone-current-osx-arm64.zip`。v1.76.1 の `SHA256SUMS` にある `rclone-v1.76.1-osx-arm64.zip` の値（`f8a11796…eac292`）と一致。PGP 署名は検証していない |
| s5cmd | v2.3.0-991c9fb | GitHub の peak/s5cmd v2.3.0 の `s5cmd_2.3.0_macOS-arm64.tar.gz`。`s5cmd_checksums.txt` の値（`ae007bc9…c973f`）と一致 |
| AWS CLI | 2.38.3 | 既に導入済み。入手元は確認していない |

## 再現に要るコマンドの形
- 環境変数: `AWS_CONFIG_FILE=/dev/null`、`AWS_SHARED_CREDENTIALS_FILE=/dev/null`、ダミーの `AWS_ACCESS_KEY_ID` と `AWS_SECRET_ACCESS_KEY`、`AWS_EC2_METADATA_DISABLED=true`、`AWS_REGION=us-east-1`。`AWS_PROFILE` は unset。
- rclone の設定ファイル（`RCLONE_CONFIG` で指定）: `type = s3`、`provider = AWS`、ダミーの鍵、`region = us-east-1`。
- 模擬エンドポイント: 127.0.0.1:18080 で待ち受ける Python 製の HTTP サーバー（標準ライブラリの `http.server`）。受けた要求のメソッド、パス、クエリ、ヘッダー、本文の長さを 1 行の JSON で記録する。応答は次のとおりで、実際の S3 の応答を再現したものではない。スクリプト本体は公開していないが、再現に要る応答は次の一覧で足りる。
  - HEAD: 既定は 404（存在しない）。項目ごとに 200 へ切り替え、`ETag`、`Content-Length`、`x-amz-storage-class`（あり／なし）を設定した（設定がなければ、空ファイルの MD5 と 5 バイト）。PUT、CompleteMultipartUpload、CopyObject を受けたキーは、以降の HEAD で 200 を返す。
  - PUT（アップロード）: 200。`ETag` は受けた本文の MD5。
  - CreateMultipartUpload（`POST ?uploads`）: 200。UploadId は常に `mockupload1`。UploadPart: 200。`ETag` は受けたパートの MD5。CompleteMultipartUpload: 200。`ETag` は常に `"abc-2"`で、サイズは受けたパートの合計。
  - CopyObject: 200。`ETag` は `"copyetag"`。コピー先のサイズは、コピー元の HEAD に設定した値（設定がなければ 5 バイト）。UploadPartCopy: 200。`ETag` は `"cpart"`。
  - 一覧（ListObjectsV2 形式の XML）: 項目ごとに設定したキー、サイズ、ETag を返す。取得（GET）: 本文は `x` の繰り返し（長さは設定値。設定がなければ 5 バイト）。DELETE: 204。
  - `rclone check` の項目: 一覧と HEAD のどちらにも、キー `small.txt`、サイズ 5、ETag は MD5（`5d41402abc4b2a76b9719d911017c592`）か、末尾に `-1` を付けたものを設定した。
- ローカルのファイル: `data/small.txt` と `data-check/small.txt` は `hello`（5 バイト）。`lt8m.bin`、`eq8m.bin`、`mid9m.bin`、`big20m.bin` は、上の「オブジェクトサイズ」の大きさのファイルで、中身は記録していない（要求の形を決めるのは大きさだけ）。
- コマンド: 下の各表の「実行したコマンド」の列。表の `$EP` は `http://127.0.0.1:18080`、ローカルのファイルは `data/` 以下。
- rclone のアップロードは、`http://` のエンドポイントでは既定のままだと `failed to compute payload hash: failed to seek body to start, request stream is not seekable` で失敗したので（最初の実行の画面出力のみ。ログは残していない）、以降は `--s3-use-unsigned-payload=true` を付けた。
## この記録が示すことと示さないこと
示すこと:
- 上の 3 つのツールが、模擬エンドポイントへ送った要求のヘッダー、パス、順序。コマンドと版を固定した、各 1 回の結果です。
- rclone は、サーバー側コピーでコピー元の HEAD からストレージクラスを読み、コピー先への要求に明示して送ります。HEAD にクラスが無いときは `STANDARD` を送ります。
- AWS CLI の `--no-overwrite` と s5cmd の `-n` は仕組みが違います。前者は `If-None-Match: *` を付けた PutObject を送って、存在の判定をサーバーに任せます。後者は先に HEAD を発行し、存在すれば PUT を送りません。

示さないこと:
- FSx for ONTAP の S3 Access Points が、`FSX_ONTAP` や `STANDARD` のクラス指定、`If-None-Match`、`x-amz-metadata-directive` をどう扱うか。
- 実際の HEAD の応答の内容。この記録の HEAD の応答は、模擬に設定した値です。
- 成功や失敗。rclone のマルチパートの 3 項目は、模擬の ETag とサイズが実際と合わず、完了後の検証で失敗しました（下の各表）。

## rclone v1.76.1 の要求
項目の記号は、(a) アップロード、(b) サーバー側コピー、(c) パス形式か仮想ホスト形式か、(d) `rclone check` です。同じ記号の複数の行は、キー名（`a3.bin`、`dst-b5.txt` など）で区別します。
| 項目 | 実行したコマンド | 観測した要求（原文） | 結論 | 確かめられなかったこと |
|---|---|---|---|---|
| (a) PutObject、ストレージクラス指定なし | `rclone copyto data/small.txt mock:bkt/a1.txt --s3-endpoint $EP --s3-use-unsigned-payload=true` | `PUT /bkt/a1.txt?x-id=PutObject`。`x-amz-storage-class` は無し | 指定しなければ、クラスのヘッダーを送らない | なし |
| (a) PutObject、`FSX_ONTAP` | `rclone copyto data/small.txt mock:bkt/a2.txt --s3-endpoint $EP --s3-use-unsigned-payload=true --s3-storage-class FSX_ONTAP` | `PUT /bkt/a2.txt?x-id=PutObject`、`x-amz-storage-class: FSX_ONTAP` | 指定した値をそのまま送る | サーバーがこの値を受け付けるか（理由: 範囲外。AWS に接続しない） |
| (a) 20 MiB のアップロード（既定） | `rclone copyto data/big20m.bin mock:bkt/a3.bin --s3-endpoint $EP --s3-use-unsigned-payload=true --s3-storage-class FSX_ONTAP`（`a3.bin`）と、同じコマンドから `--s3-storage-class` を外したもの（`a4.bin`） | 1 回の `PUT /bkt/a3.bin?x-id=PutObject`、`content-length: 20971520`。`a3.bin` は `x-amz-storage-class: FSX_ONTAP`、`a4.bin` は無し | 既定の `upload_cutoff` では、20 MiB でも単一の PutObject | なし |
| (a) マルチパートのアップロード | `rclone copyto data/big20m.bin mock:bkt/a5.bin --s3-endpoint $EP --s3-use-unsigned-payload=true --s3-storage-class FSX_ONTAP --s3-upload-cutoff 5M --s3-chunk-size 5M` | `POST /bkt/a5.bin?uploads=` に `x-amz-storage-class: FSX_ONTAP`。`PUT ...?partNumber=1&uploadId=mockupload1&x-id=UploadPart` が 4 回で、クラスは無し | マルチパートでは、CreateMultipartUpload にだけクラスが付く | アップロードが最後まで成功するか（理由: 技術的に難しい。完了後に rclone が `multipart upload corrupted: Etag differ: expecting 0cdaffc8…-4 but got abc-2` で失敗した。模擬の ETag が実際の分割と合わないため。送信内容の確認には影響しない） |
| (b) サーバー側コピー、コピー元の HEAD が `x-amz-storage-class: FSX_ONTAP` を返す | `rclone copyto mock:bkt/src.txt mock:bkt/dst-b1.txt --s3-endpoint $EP` | `PUT /bkt/dst-b1.txt?x-id=CopyObject`、`x-amz-storage-class: FSX_ONTAP`、`x-amz-metadata-directive: COPY`、`x-amz-copy-source: bkt/src.txt` | コピー元の HEAD で得たクラスを、オプションの指定なしでコピー先に明示して送る | なし |
| (b) 同、コピー元の HEAD にクラスのヘッダーが無い | `rclone copyto mock:bkt/src.txt mock:bkt/dst-b2.txt --s3-endpoint $EP` | `PUT /bkt/dst-b2.txt?x-id=CopyObject`、`x-amz-storage-class: STANDARD`、`x-amz-metadata-directive: COPY`、`x-amz-copy-source: bkt/src.txt` | ヘッダーが無いと、`STANDARD` を明示して送る。クラスを持たないコピーにはならない | FSx for ONTAP の S3 Access Points が `STANDARD` を受け付けるか、HEAD の応答がクラスを返すか（理由: 範囲外。この確認の HEAD の応答は模擬の設定。実機の結果は、2026-11-24 と 2026-12-06 の記録にある） |
| (b) 同、`--s3-storage-class FSX_ONTAP` を指定。コピー元の HEAD はクラス有り（キー `dst-b5.txt`）と無し（キー `dst-b6.txt`） | `rclone copyto mock:bkt/src.txt mock:bkt/dst-b5.txt --s3-endpoint $EP --s3-storage-class FSX_ONTAP`（`dst-b6.txt` は、同じコマンドでコピー元の HEAD にクラスなし） | どちらも `x-amz-storage-class: FSX_ONTAP`、`x-amz-metadata-directive: COPY` | 指定したオプションが、コピー元のクラスより優先される | なし |
| (b) マルチパートのサーバー側コピー | `rclone copyto mock:bkt/src.bin mock:bkt/dst-b3.bin --s3-endpoint $EP --s3-copy-cutoff 5M --s3-chunk-size 5M`（20 MiB。コピー元の HEAD はクラス有りがキー `dst-b3.bin`、無しが `dst-b4.bin`） | `POST /bkt/dst-b3.bin?uploads=` に `x-amz-storage-class: FSX_ONTAP`（b4 は `STANDARD`）。`PUT ...?partNumber=1&uploadId=mockupload1&x-id=UploadPartCopy` は `x-amz-copy-source: bkt/src.bin` のみで、クラスと `x-amz-metadata-directive` は無し | クラスは CreateMultipartUpload にだけ付き、UploadPartCopy には付かない。コピー元のクラスを引き継ぐ点は、単一の CopyObject と同じ | コピーが最後まで成功するか（理由: 技術的に難しい。完了後に `corrupted on transfer: sizes differ ... 20971520 vs dst 0` で失敗した。模擬がコピー先のサイズを保持しないため。送信内容の確認には影響しない） |
| (c) パス形式か仮想ホスト形式か（`provider = AWS`） | `rclone copyto data/small.txt mock:bkt/c.txt --s3-endpoint http://localhost:18080 --s3-use-unsigned-payload=true`（さらに `--s3-force-path-style=true`、`=false` を付けた 3 通り） | 3 通りとも `host: bkt.localhost:18080`、`HEAD /c.txt`、`PUT /c.txt?x-id=PutObject`（仮想ホスト形式）。`--s3-endpoint http://127.0.0.1:18080` のときは `host: 127.0.0.1:18080`、`/bkt/...`（パス形式） | `provider = AWS` では、`force_path_style` の値を変えても形式は変わらない。ホスト名のエンドポイントでは仮想ホスト形式になり、IP アドレスのエンドポイントではパス形式になる | 実際のアクセスポイントのエンドポイント名での形式（理由: 範囲外。AWS に接続しない。ここでは `*.localhost` を 127.0.0.1 に解決する OS の挙動を使った） |
| (c) 同（`provider = Other`） | `rclone copyto data/small.txt mock:bkt/c.txt --s3-provider Other --s3-endpoint http://localhost:18080 --s3-use-unsigned-payload=true --s3-force-path-style=true`（`=false` も実行） | true: `host: localhost:18080`、`PUT /bkt/c.txt?x-id=PutObject`。false: `host: bkt.localhost:18080`、`PUT /c.txt?x-id=PutObject` | `provider = Other` では、オプションが効く。`rclone config providers` の説明にも、AWS などは provider から自動で false になると書かれている | なし |
| (d) `rclone check`、ETag が MD5（対照） | `rclone check data-check mock:bkt --s3-endpoint $EP -vv` | `INFO : Using md5 for hash comparisons`、`DEBUG : small.txt: md5 = 5d41402abc4b2a76b9719d911017c592 OK`、`NOTICE: S3 bucket bkt: 0 differences found`。要求は一覧の GET のみ | ハッシュで比べる | なし |
| (d) `rclone check`、ETag が `<md5>-1` | 同上 | `DEBUG : small.txt: size = 5 OK`、`DEBUG : small.txt: Dst hash empty - aborting Src hash check`、`DEBUG : small.txt: OK - could not check hash`、`NOTICE: S3 bucket bkt: 1 hashes could not be checked`、`1 matching files`。終了コード 0。要求は一覧の GET の後に `HEAD /bkt/small.txt` | ハッシュは比べず、サイズだけで一致と判定し、「ハッシュを確認できなかった」件数を出して成功で終わる。サイズが同じで内容が違うファイルでの出力は、確かめていない | サイズが同じで内容が違うファイルでの出力（理由: 範囲外。内容の違うファイルを作っていない）。HEAD の目的（メタデータ中の MD5 を探すものとみられる）は、ログからは確かめていない |
| (d) 同、`--size-only` | `rclone check data-check mock:bkt --s3-endpoint $EP --size-only -vv` | `small.txt: size = 5 OK`、`0 differences found`、`1 matching files`。ハッシュの文言は無し | `--size-only` は、ETag に `-` が付くときと結果は同じで、「ハッシュを確認できなかった」の通知が出ない | なし |
| (d) 同、`--download` | `rclone check data-check mock:bkt --s3-endpoint $EP --download -vv` | `GET /bkt/small.txt?x-id=GetObject` を発行。`ERROR : small.txt: contents differ`、終了コード 1 | `--download` は、本体を取得して比べる | 本文が一致するか（理由: 技術的に難しい。模擬は本文に固定の `xxxxx` を返すので、`contents differ` になる。取得して比べる動作が起きることだけが分かる） |

補足の観測: どのアップロードの前にも `HEAD`（コピー先の有無）が飛び、続いてバケット作成の `PUT /bkt`（`--s3-no-check-bucket` を付けていない）が飛びました。アップロードの後に `HEAD` をもう一度発行します。コピーでは、コピー元への `HEAD` が 2 回発行されました。
## AWS CLI 2.38.3 の要求
| 項目 | 実行したコマンド | 観測した要求（原文） | 結論 | 確かめられなかったこと |
|---|---|---|---|---|
| `aws s3 cp --no-overwrite`、コピー先なし | `aws s3 cp --no-overwrite data/small.txt s3://bkt/n1.txt --endpoint-url $EP --no-cli-pager` | `PUT /bkt/n1.txt`、`if-none-match: *`。事前の HEAD や一覧は無し | `If-None-Match: *` を付けた PutObject だけを送る | なし |
| 同、コピー先あり（模擬の HEAD は 200 だが、PUT も 200 を返す） | 同上（模擬の HEAD を 200 に設定） | 要求は上と同じで、HEAD は発行されなかった。CLI は `upload: data/small.txt to s3://bkt/n1.txt`、終了コード 0 | クライアント側では、存在を調べない。既存の判定は、サーバーが `412` を返すかに任せる | 模擬が `412 PreconditionFailed` を返したときの CLI の表示と終了コード（理由: 範囲外。汎用バケットが 412 を返した実機の結果は、[2026-12-05 の記録](2026-12-05-transfer-family-and-awscli-2-43-2.md)の追記にある）。S3 Access Points が `If-None-Match` を実装しているか（理由: 範囲外。AWS に接続しない） |
| `aws s3api put-object --if-none-match '*'` | `aws s3api put-object --bucket bkt --key n2.txt --body data/small.txt --if-none-match '*' --endpoint-url $EP --no-cli-pager` | `PUT /bkt/n2.txt`、`if-none-match: *`、`x-amz-sdk-checksum-algorithm: CRC64NVME` | 指定した値を付ける | サーバーが `If-None-Match` を実装しているか（理由: 範囲外。AWS に接続しない） |
| マルチパートの閾値 | `aws s3 cp data/lt8m.bin s3://bkt/lt8m.bin --endpoint-url $EP --no-cli-pager`（8,388,607 バイト）、`data/eq8m.bin` から `s3://bkt/eq8m.bin`（8,388,608）、`data/mid9m.bin` から `s3://bkt/mid9m.bin`（9,437,184） | 8,388,607 と 8,388,608 は、`PUT /bkt/<key>` の 1 回。9,437,184 は `POST /bkt/mid9m.bin?uploads`（`x-amz-checksum-algorithm: CRC64NVME`）、`PUT ...?partNumber=1`（8 MiB）、`partNumber=2`（1 MiB）、`POST ...?uploadId=mockupload1` | この Mac の AWS CLI 2.38.3 で、転送クライアントを指定せずに測った結果は、8 MiB（8,388,608 バイト）ちょうどまでが単一の PutObject、9 MiB（9,437,184 バイト）がパート 8 MiB と 1 MiB のマルチパート。公開ドキュメント（[AWS CLI の S3 設定](https://docs.aws.amazon.com/cli/latest/topic/s3-config.html)）は、ファイルがしきい値（`multipart_threshold`、既定 8MB）に達するとマルチパートに切り替わると書く。この観測と文書の記述は、境界の読み方が同じ向きではない | 2.38.3 で決まった転送クライアント（`classic` か `crt`）は、この記録に書いていない。2.43.2 の実機の測定では、転送クライアントが `crt` に決まった（[2026-12-05 の記録](2026-12-05-transfer-family-and-awscli-2-43-2.md)の追記）。転送クライアントや版によって、しきい値とパートの大きさが変わるかは測っていない（理由: 範囲外）。8 MiB 超 9 MiB 未満の細かい値も測っていない <!-- spoke-checked: size-boundary --> |
| `--no-overwrite` とマルチパート（20 MiB、この Mac の AWS CLI 2.38.3、転送クライアントは未記録） | `aws s3 cp --no-overwrite data/big20m.bin s3://bkt/big.bin --endpoint-url $EP --no-cli-pager` | `POST /bkt/big.bin?uploads`（`if-none-match` なし）、`UploadPart` 3 回（8 MiB、8 MiB、4 MiB。ヘッダーなし）、`POST /bkt/big.bin?uploadId=mockupload1` に `if-none-match: *` | この条件では、`If-None-Match: *` は CompleteMultipartUpload にだけ付いた。転送クライアントが違うときの要求の形は測っていない | サーバーが Complete で `412` を返したときの挙動（理由: 範囲外。模擬が返さない）。転送クライアントを変えたときの要求の形（理由: 範囲外） |
| `--storage-class FSX_ONTAP`（`s3 cp`） | `aws s3 cp data/small.txt s3://bkt/sc.txt --storage-class FSX_ONTAP --endpoint-url $EP --no-cli-pager` | 要求は発行されず、`argument --storage-class: Found invalid choice 'FSX_ONTAP'`、終了コード 252 | 2.38.3 の `aws s3 cp` は、この値を受け付けない（CLI 側の検証） | 他の版（理由: 範囲外。測った版は 2.38.3 のみ） |
| `--storage-class FSX_ONTAP`（`s3api put-object`） | `aws s3api put-object --bucket bkt --key sc2.txt --body data/small.txt --storage-class FSX_ONTAP --endpoint-url $EP --no-cli-pager` | `PUT /bkt/sc2.txt`、`x-amz-storage-class: FSX_ONTAP` | `s3api` は受け付けて送る | なし |

## s5cmd v2.3.0-991c9fb の要求
| 項目 | 実行したコマンド | 観測した要求（原文） | 結論 | 確かめられなかったこと |
|---|---|---|---|---|
| `cp -n`、コピー先なし | `s5cmd --endpoint-url $EP cp -n data/small.txt s3://bkt/s1.txt` | `HEAD /bkt/s1.txt` の後に `PUT /bkt/s1.txt`。`if-none-match` は無し。標準出力は `cp data/small.txt s3://bkt/s1.txt` | PutObject の前に HeadObject を発行する。一覧（ListObjects）は発行しない。`If-None-Match` は付けない | なし |
| `cp -n`、コピー先あり（HEAD 200） | `s5cmd --endpoint-url $EP cp -n data/small.txt s3://bkt/s1.txt`（模擬の HEAD は 200） | `HEAD /bkt/s1.txt` のみ。PUT は発行されない。出力なし、終了コード 0 | エラーにせず、黙って飛ばす | 飛ばしたことを知らせるログ（`--log` を指定した場合）（理由: 範囲外。`--log` を指定していない） |
| `cp -n`、20 MiB | `s5cmd --endpoint-url $EP cp -n data/big20m.bin s3://bkt/s6.bin` | `HEAD /bkt/s6.bin`、続いて単一の `PUT /bkt/s6.bin`（`content-length: 20971520`）。マルチパートにならない | 20 MiB では、単一の PutObject | 20 MiB より大きいサイズ（理由: 範囲外。20 MiB だけで確認した） |
| パス形式か仮想ホスト形式か | `s5cmd --endpoint-url $EP cp data/small.txt s3://bkt/s3.txt`（127.0.0.1）、`s5cmd --endpoint-url http://localhost:18080 cp data/small.txt s3://bkt/s4.txt` | どちらも `PUT /bkt/<key>`（パス形式）。後者は `host: localhost:18080` | エンドポイントを指定すると、パス形式になる（ホスト名でも仮想ホスト形式にならない） | 仮想ホスト形式へ切り替えるオプション（理由: 対象外。`--use-path-style` は `flag provided but not defined` で終了コード 1 になり、v2.3.0 には無い） |

## 確かめられなかったこと
- FSx for ONTAP の S3 Access Points が、ストレージクラスの指定、`If-None-Match`、`x-amz-metadata-directive` をどう扱うか（理由: 範囲外。AWS に接続しない。実機の結果は既存の記録）。
- HTTPS、リージョンの署名、実際のアクセスポイントのエイリアス名での挙動（理由: 範囲外。rclone は HTTP のため `--s3-use-unsigned-payload=true` を付けた。ペイロードの署名の挙動は確かめていない）。
- rclone の事後検証が失敗した 3 項目（マルチパートのアップロード、マルチパートのコピー 2 件）で、操作が最後まで成功するか（理由: 技術的に難しい。模擬の ETag とサイズが、実際のマルチパートと合わない）。
- mount-s3（Mountpoint）の要求（理由: 対象外。macOS では動かない）。
- 他の OS、他の版、オプションの別の組み合わせ（理由: 範囲外）。各項目 1 回の実行で、macOS の arm64 と、環境欄のツールの版に限ります。
## 後片付けの結果
AWS のリソースは作っていないので、削除したものはありません。模擬エンドポイントのプロセスは動いていないことを確認しました。要求のログに入っている署名は、ダミーの鍵で作ったものだけです。
## 参照
- [2026-11-24 の記録](2026-11-24-client-tools-stage3.md)（rclone のサーバー側コピーが `InvalidStorageClass` で失敗した実機の結果）
- [2026-12-05 の記録](2026-12-05-transfer-family-and-awscli-2-43-2.md)（AWS CLI 2.43.2 の `--no-overwrite`）
- [2026-12-06 の記録](2026-12-06-unmeasured-items-recheck.md)（rclone の `force_path_style`、6 GiB のサーバー側コピー）
- [実機確認の手順書](../stage3-runbook.md)
