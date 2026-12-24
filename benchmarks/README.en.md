# Benchmarks

🌐 **Language**: [日本語](README.md) | **English**

> **Real runs need approval**: Measuring on real infrastructure costs money. Before you run it, read the runbook's cost estimate and cleanup steps and set a cost cap. The measurements in this repository ran by hand with a cap of 20 USD, after approval. CI never runs it.

## Policy

- Records that fill in the environment fields of [docs/templates/benchmark-record.en.md](../docs/templates/benchmark-record.en.md) go under `records/`. A field I did not read is written as "not read", not left blank.
- Every measured value states whether it is a sample run or a production estimate. The default is a sample run.
- Evidence that disappears at teardown (bucket contents, files on a throwaway volume) is copied to `records/` before teardown.

## Real-environment measurements and records

Run real-environment measurements by the [real-environment runbook (stage3-runbook.en.md)](stage3-runbook.en.md) (`stage3` is the name for the stage that creates access points on a real FSx for ONTAP file system and measures). The runbook's scripts (`scripts/stage3-setup.sh`, `stage3-measure.sh`, `stage3-export-evidence.sh` and `stage3-teardown.sh`) are a dry run by default that creates nothing, and create the test resources only with `--execute`. For checks that the runbook's scripts do not include (the additional checks from 2026-11-27 on, and Transfer Family, File Mover Express, rclone mount, ingesting many files with s5cmd, and copying from another cloud), the operation tables in the records are the procedure.

The measurements that were done are in [`records/`](records/), in date order:

- 2026-11-24: [basic operations and server-side copy with AWS CLI, s5cmd, rclone and Mountpoint](records/2026-11-24-client-tools-stage3.en.md)
- 2026-11-27: [copy from the volume to a bucket, 6 GiB, use alongside NFS 4.1, and splitting access points](records/2026-11-27-client-tools-additional.en.md)
- 2026-11-30: [`force_path_style = true`, `rclone check`, a 6 GiB get-and-upload, and incomplete multipart uploads and usage](records/2026-11-30-client-tools-followup.en.md)
- 2026-12-05: [Transfer Family SFTP and AWS CLI 2.43.2](records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)
- 2026-12-06: [s5cmd, rclone, rclone mount and File Mover Express](records/2026-12-06-client-tools-aggregation.en.md)
- 2026-12-06: [overwrite with file system users of different permissions](records/2026-12-06-overwrite-permission-pcuser.en.md)
- 2026-12-06: [Mountpoint 1.25.0 and a recheck of items not measured earlier](records/2026-12-06-unmeasured-items-recheck.en.md)
- 2026-12-21: [copy from another cloud, and cleaning up incomplete uploads](records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md)
- 2026-12-24: [a check of the requests the clients send (no connection to AWS)](records/2026-12-24-client-request-check.en.md)
- 2026-12-25: [real-hardware checks of `rclone sync` deletion, recovery from a full volume, concurrent updates, and copies across separate remotes](records/2026-12-25-sync-capacity-concurrency-checks.en.md)
- 2026-12-25: [real-hardware check of the ONTAP CLI commands that confirm access point prerequisites](records/2026-12-25-ontap-cli-prerequisite-commands.en.md)
- 2026-12-25: [real-hardware check of attaching an access point on an SVM that has an ONTAP object store server](records/2026-12-25-object-store-server-svm-check.en.md)

## Scripts

`scripts/run_benchmark.py` is a dry run that connects to nothing by default. Run it with `make bench-dry-run`. The scripts that connect to real infrastructure and measure are the runbook scripts above.
