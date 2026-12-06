# rclone mount: クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: ファイル操作の挙動は公式文書で確認（`D`、2026-12-06）。FSx for ONTAP のアクセスポイントに対する動作は、2026-12-06 に 1 回ずつ実測（`M`）しました。 実測: `--vfs-cache-mode writes` で、作成、追記、途中の書き換え、名前の変更、上書き、削除が成功し、NFS でも同じ内容が見えた。`chmod` は反映されず、シンボリックリンクは失敗した。

## 概要と対象の利用場面

手元の端末から、アクセスポイントの先のボリュームをドライブとしてマウントします。その端末から NFS や SMB でボリュームに接続できない場合でも、S3 の HTTPS でボリュームのファイルを開き、書いた結果は同じボリュームに入ります。ほかのツールとの比較は[ユースケースの集約の表](../../../docs/use-cases.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。NFS や SMB が届くなら、そちらの方がファイル操作の制約がありません。

## 前提

S3 Access Points の前提と上限は [Playbook の S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。このページには書き写しません。

## 構成と流れ

rclone は、ファイル操作を S3 API の呼び出しに変えます。`--vfs-cache-mode writes` では、書き込みを手元のディスクに一度ためてからアップロードし、通常のファイル操作に対応します（[rclone mount の文書](https://rclone.org/commands/rclone_mount/)、2026-12-06 に閲覧）。名前の変更は、同じアクセスポイントの中のサーバー側コピーと削除で行われました（2026-12-06 の実測）。

## 設定手順

リモートの設定は [rclone のパターン](../../ingest/rclone/README.md) と同じです（`provider = AWS`、`force_path_style = false`）。マウントは次のとおりです。

```bash
rclone mount ap:<エイリアス>/<プレフィックス> /mnt/rc --vfs-cache-mode writes --daemon
```

## 確認手順

成功するはずの対照として、先に `rclone lsf ap:<エイリアス>/` で一覧します。マウントしたあと、作成、追記、名前の変更、削除を行い、同じボリュームを NFS でマウントして結果を確かめます。手順と結果は [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md#rclone-mount-による端末からのドライブとしての利用)にあります。

## 既知の制約

- `chmod` はコマンドとしては成功しますが、ボリュームのモードは変わりませんでした。
- シンボリックリンクは `--links` なしでは作れませんでした。
- 空のディレクトリは残りません。S3 のようなバケット型のストレージは空のディレクトリを保存できず、S3 ではディレクトリのマーカーを付ける設定で残せる、と rclone の文書は書いています（マーカーは試していません）。
- 名前の変更はコピーと削除の 2 段です。途中で失敗すると両方の名前が残りえます。NFS から見ると別のファイルとして作り直されます。
- 同じキャッシュを 2 つの rclone で共有しないよう、rclone の文書は注意しています。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | NFS や SMB で接続できない端末から、ボリュームのファイルを開いて編集する |
| 制約 | 上の「既知の制約」。VPC の外の端末からは試していない（ネットワーク起点がインターネットのアクセスポイントが要る） |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

`fusermount3 -u /mnt/rc`（Linux）でマウントを外します。アップロード待ちの書き込みがキャッシュに残っていないことを、ログで確かめてから外します。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| ファイル操作の挙動 | `D` | [rclone mount の文書](https://rclone.org/commands/rclone_mount/)、2026-12-06 |
| 設定手順 | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
| 確認手順 | `M` | [2026-12-06 の記録](../../../benchmarks/records/2026-12-06-client-tools-aggregation.md) |
