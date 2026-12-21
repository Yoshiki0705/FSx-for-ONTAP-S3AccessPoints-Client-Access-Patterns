"""abort-incomplete-uploads.sh: list and abort incomplete multipart uploads on an access point.

Access points do not support S3 Lifecycle, so this script stands in for the
AbortIncompleteMultipartUpload rule. The tests run it against a stub `aws` that records every call:
a dry run must not abort, --apply must abort only uploads older than the cutoff, and a failed abort
must exit 1 (the failing input the script must not pass).
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

from helpers import SCRIPTS

SCRIPT = SCRIPTS.parent / "patterns" / "ingest" / "aws-cli" / "abort-incomplete-uploads.sh"


def iso(delta_hours: int) -> str:
    t = datetime.now(UTC) - timedelta(hours=delta_hours)
    return t.strftime("%Y-%m-%dT%H:%M:%S.000000+00:00")


class AbortIncompleteUploads(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = Path(tempfile.mkdtemp())
        self.calls = self.dir / "calls"
        self.listing = self.dir / "listing"
        self.abort_rc = self.dir / "abort_rc"
        stub = self.dir / "aws"
        stub.write_text(
            "#!/bin/sh\n"
            f'echo "$*" >> "{self.calls}"\n'
            'case "$2" in\n'
            f'  list-multipart-uploads) cat "{self.listing}" ;;\n'
            f'  abort-multipart-upload) exit "$(cat "{self.abort_rc}")" ;;\n'
            "  *) exit 99 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        stub.chmod(0o755)
        self.abort_rc.write_text("0", encoding="utf-8")
        self.listing.write_text(
            f"old/a.bin\tU-OLD\t{iso(48)}\nnew/b.bin\tU-NEW\t{iso(0)}\n", encoding="utf-8"
        )

    def run_script(self, *args: str) -> subprocess.CompletedProcess:
        env = {**os.environ, "PATH": f"{self.dir}:{os.environ['PATH']}"}
        return subprocess.run(
            ["bash", str(SCRIPT), *args], capture_output=True, text=True, env=env, timeout=60, check=False
        )

    def aborts(self) -> list[str]:
        if not self.calls.exists():
            return []
        return [
            c for c in self.calls.read_text(encoding="utf-8").splitlines() if "abort-multipart-upload" in c
        ]

    def test_dry_run_lists_but_never_aborts(self) -> None:
        r = self.run_script("--alias", "example-ap-alias")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("would-abort\told/a.bin\tU-OLD", r.stdout)
        self.assertNotIn("new/b.bin", r.stdout)
        self.assertEqual(self.aborts(), [])
        self.assertIn(
            "s3api list-multipart-uploads --bucket example-ap-alias", self.calls.read_text(encoding="utf-8")
        )

    def test_apply_aborts_only_uploads_older_than_cutoff(self) -> None:
        r = self.run_script("--alias", "example-ap-alias", "--apply")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.aborts(),
            ["s3api abort-multipart-upload --bucket example-ap-alias --key old/a.bin --upload-id U-OLD"],
        )

    def test_empty_listing_does_nothing(self) -> None:
        self.listing.write_text("None\n", encoding="utf-8")
        r = self.run_script("--alias", "example-ap-alias", "--apply")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.aborts(), [])
        self.assertIn("matched=0", r.stderr)

    def test_failed_abort_exits_1(self) -> None:
        self.abort_rc.write_text("255", encoding="utf-8")
        r = self.run_script("--alias", "example-ap-alias", "--apply")
        self.assertEqual(r.returncode, 1)
        self.assertIn("failed=1", r.stderr)

    def test_bad_arguments_exit_2(self) -> None:
        self.assertEqual(self.run_script().returncode, 2)
        self.assertEqual(self.run_script("--alias", "a", "--older-than-hours", "x").returncode, 2)
        self.assertEqual(self.run_script("--alias", "a", "--bogus").returncode, 2)


if __name__ == "__main__":
    unittest.main()
