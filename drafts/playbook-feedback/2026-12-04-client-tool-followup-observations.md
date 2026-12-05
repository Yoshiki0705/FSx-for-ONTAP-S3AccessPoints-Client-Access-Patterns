# Playbook フィードバック下書き / Playbook feedback draft
> 提出は利用者の承認後です。組織名、アカウント ID、リソース ID、実際のアクセスポイント別名を書きません。 / Submit only after the user approves. Do not write organization names, account IDs, resource IDs, or real access point aliases.
- 種別 / Kind: Issue（観測ごとに分ける案を下に書く） / Issue (a split by observation is proposed below)
- 宛先 / Destination: Playbook
- 状態 / Status: 提出済み（観測 A は Playbook の Issue #472、観測 B と D は #473、観測 C は #444 へのコメント、2026-12-04） / submitted (A: #472, B and D: #473, C: a comment on #444, 2026-12-04)
- 関係する文書と節 / Related document and section: https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/37146bade70b8187e1b93b25557a3765e258e720/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md （「完全性の検証がそのままでは移らないこと」、サーバー側コピーの節、マルチパートの節） / (the sections on integrity verification, server-side copy and multipart)
2026-11-24 の観測のうち、条件付き書き込みと rclone のストレージクラスは Playbook の Issue（#443、#444）として提出済みです。このファイルは、その後の 2026-11-27 と 2026-11-30 の記録にある観測のうち、Playbook に記録がないものです（Playbook の `main` を 2026-12-04 に `git grep` して確認）。 / The conditional-writes and rclone storage-class observations of 2026-11-24 were filed as Playbook issues #443 and #444. This file holds observations from the 2026-11-27 and 2026-11-30 records that the Playbook does not have (checked with `git grep` on its `main` on 2026-12-04).
## 観測した事実 / Observed facts
観測 A（`rclone check` の結果の読み方） / Observation A (reading `rclone check`)
1. `rclone check` は、アクセスポイントに単一パートでアップロードした 64 MiB のオブジェクトについて、`0 differences found`、`1 hashes could not be checked`、`1 matching files` と出力した。 / For a 64 MiB object uploaded to the access point as a single part, `rclone check` reported `0 differences found`, `1 hashes could not be checked` and `1 matching files`.
2. このときアクセスポイント越しの ETag は `<16 進>-1` で、32 桁の 16 進の MD5 ではなかった。 / The ETag through the access point was `<hex>-1`, not a 32-digit hex MD5.
3. rclone v1.76.0 のソースでは、大きさが一致してハッシュが空の組は「could not be checked」に数えられ、一致として扱われる。 / In the rclone v1.76.0 source, a pair with matching sizes and an empty hash is counted as "could not be checked" and treated as matching.
観測 B（未完了のマルチパートアップロードと使用量） / Observation B (incomplete multipart uploads and usage)
4. 100 MiB のパート 20 個（計 2,000 MiB）を完了させずに送ったとき、ONTAP REST のボリュームの `space.used` と CloudWatch のボリュームの `StorageUsed` は変わらなかった。 / After sending 20 parts of 100 MiB (2,000 MiB) without completing, the volume's `space.used` (ONTAP REST) and the volume's CloudWatch `StorageUsed` did not change.
5. 同じとき、ONTAP REST のアグリゲートの使用量と CloudWatch のファイルシステムの SSD の `StorageUsed` は約 1,984 MiB 増えた（最後のパートから 1 分以内）。 / At the same time, the aggregate usage (ONTAP REST) and the file system's SSD `StorageUsed` (CloudWatch) rose by about 1,984 MiB within a minute of the last part.
6. `AbortMultipartUpload` の後、アグリゲートの使用量は 8.5 分間では下がらなかった。それ以降は別の書き込みが混ざり、戻る時期は測っていない。 / After `AbortMultipartUpload`, the aggregate usage did not drop within 8.5 minutes. Later readings were mixed with other writes, so the time to return was not measured.
観測 C（クライアントツールの既定の動作） / Observation C (client tool defaults)
7. `s5cmd cp` で 6 GiB のオブジェクトをバケットからアクセスポイントへコピーすると、CloudTrail では `CopyObject` が 1 回で、`InvalidRequest`（コピー元が 5,368,709,120 バイトの上限を超える）だった。 / Copying a 6 GiB object from a bucket to the access point with `s5cmd cp` showed one `CopyObject` in CloudTrail, which failed with `InvalidRequest` (copy source larger than 5,368,709,120 bytes).
8. 同じ 6 GiB を `aws s3 cp` と `rclone copyto --s3-storage-class FSX_ONTAP` でコピーすると成功し、内容のハッシュが一致した。 / The same 6 GiB copied with `aws s3 cp` and with `rclone copyto --s3-storage-class FSX_ONTAP` succeeded and the content hash matched.
9. `rclone copyto` の既定で、アクセスポイントからバケットへコピーすると `InvalidArgument: FSX_ONTAP is not allowed` で失敗した。 / `rclone copyto` with defaults, from the access point to a bucket, failed with `InvalidArgument: FSX_ONTAP is not allowed`.
観測 D（6 GiB のアップロードの失敗） / Observation D (6 GiB upload failures)
10. 6 GiB の元ファイルがボリュームに残った状態で、同じ 6 GiB をアクセスポイントへ重ねてアップロードすると、`CompleteMultipartUpload` が 1 回目は `ServiceUnavailable` を 3 回、2 回目は `InsufficientCapacity`（Maximum storage capacity of file system has been reached）で失敗した。`UploadPart` は 768 回成功していた。 / With the 6 GiB source file still on the volume, uploading another 6 GiB to the access point failed at `CompleteMultipartUpload`: the first run returned `ServiceUnavailable` three times and the second returned `InsufficientCapacity`. All 768 `UploadPart` calls had succeeded.
11. 元ファイルを消したあと、同じコマンドが成功した。原因が空き容量であることは、この順序からの推論で、他の条件を変えた比較はしていない。 / After the source file was removed, the same command succeeded. That free space was the cause is an inference from this order; no other condition was varied.
## 再現手順 / Steps to reproduce
[2026-11-27 の記録](../../benchmarks/records/2026-11-27-client-tools-additional.md)と [2026-11-30 の記録](../../benchmarks/records/2026-11-30-client-tools-followup.md)の「使ったコマンド」。 / The "commands used" sections of the 2026-11-27 and 2026-11-30 records.
## 環境 / Environment
2026-11-27（日本時間）は ap-northeast-1、第 1 世代 `SINGLE_AZ_1`、128 MBps、ONTAP 9.19.1P4、EC2 c6in.xlarge。2026-11-30（UTC）は別のファイルシステム、ONTAP 9.19.1P4D1、20 GiB の UNIX ボリューム、EC2 t3.large。どちらも AWS CLI 2.38.0、s5cmd 2.3.0、rclone 1.76.0、各操作 1 回。 / 2026-11-27 (JST): ap-northeast-1, Gen1 `SINGLE_AZ_1`, 128 MBps, ONTAP 9.19.1P4, EC2 c6in.xlarge. 2026-11-30 (UTC): another file system, ONTAP 9.19.1P4D1, a 20 GiB UNIX volume, EC2 t3.large. Both with AWS CLI 2.38.0, s5cmd 2.3.0, rclone 1.76.0; one run per operation.
## 成功した対照 / Control that succeeded
観測 B は、ボリュームの値が変わらないことを、同じ手順でファイルシステム側の値が増えることと対にして読んだ。観測 C は、同じオブジェクトを別のツールでコピーして成功した。観測 D は、元ファイルを消した後の成功。 / For B, the unchanged volume values were read against the rise on the file system side in the same run. For C, the same object copied with another tool succeeded. For D, the run after the source file was removed.
## 提案する変更 / Proposed change
観測ごとに別の Issue にし、各 Issue でノートの 1 か所に 1〜2 文を足す案。 / One Issue per observation, each adding one or two sentences at one place in the note.
- A: 完全性の検証の節に、`rclone check` の `0 differences` が内容の一致を示さない場合があること。 / A: in the integrity section, that `0 differences` from `rclone check` can occur without proving the content is equal.
- B: マルチパートの節に、未完了のパートがファイルシステムの使用量に現れ、ボリュームの使用量には現れないこと（AWS の互換性ページの記述と合う）。 / B: in the multipart section, that incomplete parts show in file system usage and not in volume usage (matches the AWS compatibility page).
- C: サーバー側コピーの節に、6 GiB の `s5cmd cp` が `CopyObject` で上限に当たること、`rclone copyto` の既定でアクセスポイントからバケットへ失敗すること。#444 に追記する案もある。 / C: in the server-side copy section, that `s5cmd cp` of 6 GiB hits the limit through `CopyObject`, and that `rclone copyto` defaults fail from the access point to a bucket. These could be added to #444.
- D: Playbook は、PUT の `InsufficientCapacity`（HTTP 507）と、コピー前の空き容量の確認をすでに書いている（制約ノートと、サーバー側コピーの利用場面のノート）。足す案は、`CompleteMultipartUpload` でも `InsufficientCapacity` か `ServiceUnavailable` で失敗しうるという 1 文だけ。1 回の観測で、原因は推論。 / D: the Playbook already records `InsufficientCapacity` (HTTP 507) on PUT and a free-space check before copying (the constraints note and the server-side copy use-case note). The proposal is one sentence: `CompleteMultipartUpload` can also fail with `InsufficientCapacity` or `ServiceUnavailable`. One observation; the cause is an inference.
## 公開安全の確認 / Public safety check
- [x] 組織名、個人名、アカウント ID、リソース ID、別名、ケース番号を含まない / No organization or personal names, account IDs, resource IDs, aliases, or case numbers
- [ ] `make drift` が通る / `make drift` passes
