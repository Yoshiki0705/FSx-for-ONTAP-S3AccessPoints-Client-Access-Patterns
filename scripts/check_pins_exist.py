"""Manual gate (network): the pinned refs exist remotely and match the recorded values.

Not part of `make drift`; run with `make drift-pins` (see docs/reference-pins.md).
Serverless-Patterns: the release tag must still point at the recorded commit.
Playbook and the other Spokes: the recorded commit must exist (they publish no release tags).
Every pinned link in the documents (`blob/<ref>/<path>` on a Spoke) must open at that ref.
"""

from __future__ import annotations

import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from _common import (
    OWNER_URL,
    PINS_FILE,
    PLAYBOOK_REPO_URL,
    ROOT,
    SERVERLESS_REPO_URL,
    pinned,
    read,
    text_files,
)


def resolve(ls_remote_output: str, tag: str) -> str | None:
    """Commit SHA for the tag from `git ls-remote --tags` output (peeled entry wins)."""
    direct = peeled = None
    for line in ls_remote_output.splitlines():
        sha, _, ref = line.partition("\t")
        if ref == f"refs/tags/{tag}":
            direct = sha
        elif ref == f"refs/tags/{tag}^{{}}":
            peeled = sha
    return peeled or direct


def commit_url(repo_url: str, sha: str) -> str:
    return f"https://{repo_url}/commit/{sha}"


def commit_exists(repo_url: str, sha: str) -> bool:
    req = urllib.request.Request(commit_url(repo_url, sha), method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310  (fixed https URL)
            return resp.status == 200
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False
        raise


TARGET = re.compile(re.escape(OWNER_URL) + r"/([^/\s)>\"'`]+)/blob/([^/\s)>\"'`]+)/([^)\s>\"'`#]+)")


def linked_targets(root: Path) -> list[tuple[str, str, str]]:
    """Every distinct (repository, ref, path) that a document links with a pinned blob URL."""
    found = set()
    for rel in text_files(root):
        if rel == PINS_FILE:
            continue
        for m in TARGET.finditer(read(root, rel)):
            if m.group(2) != "main" and "<" not in m.group(3):
                found.add((m.group(1), m.group(2), m.group(3)))
    return sorted(found)


def target_exists(repo: str, ref: str, path: str) -> bool:
    url = f"https://raw.githubusercontent.com/Yoshiki0705/{repo}/{ref}/{path}"
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310  (fixed https URL)
            return resp.status == 200
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False
        raise


def main() -> int:
    pins = pinned(ROOT)
    out = subprocess.run(
        [
            "git",
            "ls-remote",
            "--tags",
            f"https://{SERVERLESS_REPO_URL}.git",
            f"refs/tags/{pins.serverless_tag}*",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:
        print(f"check_pins_exist: git ls-remote failed: {out.stderr.strip()}")
        return 1
    remote = resolve(out.stdout, pins.serverless_tag)
    if remote is None:
        print(f"check_pins_exist: tag {pins.serverless_tag} not found on the Serverless-Patterns remote")
        return 1
    if remote != pins.serverless_sha:
        print(
            f"check_pins_exist: tag {pins.serverless_tag} now points at {remote}, "
            f"recorded {pins.serverless_sha}"
        )
        return 1
    try:
        found = commit_exists(PLAYBOOK_REPO_URL, pins.playbook_sha)
    except OSError as exc:
        print(f"check_pins_exist: could not reach the Playbook remote: {exc}")
        return 1
    if not found:
        print(f"check_pins_exist: Playbook commit {pins.playbook_sha} not found")
        return 1
    for name, sha in pins.spokes.items():
        try:
            found = commit_exists(f"{OWNER_URL}/{name}", sha)
        except OSError as exc:
            print(f"check_pins_exist: could not reach {name}: {exc}")
            return 1
        if not found:
            print(f"check_pins_exist: {name} commit {sha} not found")
            return 1
    missing = []
    targets = linked_targets(ROOT)
    for repo, ref, path in targets:
        try:
            if not target_exists(repo, ref, path):
                missing.append(f"{repo}@{ref[:12]}:{path}")
        except OSError as exc:
            print(f"check_pins_exist: could not reach {repo}: {exc}")
            return 1
    if missing:
        print(f"check_pins_exist: {len(missing)} linked path(s) do not exist at the pinned ref")
        for m in missing:
            print(f"  {m}")
        return 1
    print(f"check_pins_exist: {len(pins.spokes)} Spoke commit(s) and {len(targets)} linked path(s) exist")
    print(
        f"check_pins_exist: ok (Serverless-Patterns {pins.serverless_tag} -> {pins.serverless_sha}; "
        f"Playbook {pins.playbook_sha})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
