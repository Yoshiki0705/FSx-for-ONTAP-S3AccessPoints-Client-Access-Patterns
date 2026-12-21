#!/usr/bin/env bash
# List, and optionally abort, incomplete multipart uploads on an FSx for ONTAP
# S3 access point. Access points do not support S3 Lifecycle, so the
# AbortIncompleteMultipartUpload rule that buckets use is not available.
#
# Usage:
#   abort-incomplete-uploads.sh --alias <access point alias> [--older-than-hours N] [--prefix P] [--apply]
#
# Without --apply the script only lists the uploads it would abort (dry run).
# Exit codes: 0 done, 1 an AWS call failed, 2 bad arguments.
set -euo pipefail

alias_name=""
older_hours=24
prefix=""
apply=0

usage() {
  sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'
}

while [ $# -gt 0 ]; do
  case "$1" in
    --alias) alias_name="${2:-}"; shift 2 ;;
    --older-than-hours) older_hours="${2:-}"; shift 2 ;;
    --prefix) prefix="${2:-}"; shift 2 ;;
    --apply) apply=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

if [ -z "$alias_name" ]; then
  echo "--alias is required" >&2
  exit 2
fi
case "$older_hours" in
  ''|*[!0-9]*) echo "--older-than-hours must be a whole number" >&2; exit 2 ;;
esac

cutoff_epoch=$(( $(date -u +%s) - older_hours * 3600 ))

list_args=(s3api list-multipart-uploads --bucket "$alias_name" --output text
  --query 'Uploads[].[Key,UploadId,Initiated]')
if [ -n "$prefix" ]; then
  list_args+=(--prefix "$prefix")
fi

if ! uploads="$(aws "${list_args[@]}")"; then
  echo "list-multipart-uploads failed for $alias_name" >&2
  exit 1
fi

# GNU date and BSD date parse ISO 8601 differently.
to_epoch() {
  local ts="${1%%.*}"
  ts="${ts%Z}"
  ts="${ts%+00:00}"
  if date -u -d "${ts}Z" +%s >/dev/null 2>&1; then
    date -u -d "${ts}Z" +%s
  else
    date -u -j -f '%Y-%m-%dT%H:%M:%S' "$ts" +%s
  fi
}

found=0
aborted=0
failed=0
while IFS=$'\t' read -r key upload_id initiated; do
  [ -z "${key:-}" ] && continue
  [ "$key" = "None" ] && continue
  started=$(to_epoch "$initiated")
  if [ "$started" -gt "$cutoff_epoch" ]; then
    continue
  fi
  found=$((found + 1))
  if [ "$apply" -eq 1 ]; then
    if aws s3api abort-multipart-upload --bucket "$alias_name" --key "$key" --upload-id "$upload_id"; then
      aborted=$((aborted + 1))
      printf 'aborted\t%s\t%s\t%s\n' "$key" "$upload_id" "$initiated"
    else
      failed=$((failed + 1))
      printf 'failed\t%s\t%s\t%s\n' "$key" "$upload_id" "$initiated" >&2
    fi
  else
    printf 'would-abort\t%s\t%s\t%s\n' "$key" "$upload_id" "$initiated"
  fi
done <<EOF
$uploads
EOF

echo "matched=$found aborted=$aborted failed=$failed apply=$apply older_than_hours=$older_hours" >&2
if [ "$failed" -gt 0 ]; then
  exit 1
fi
