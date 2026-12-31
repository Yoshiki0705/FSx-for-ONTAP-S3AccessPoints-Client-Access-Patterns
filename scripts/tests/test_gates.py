"""Negative and positive tests for every gate. Each gate must fail on a bad input."""

from __future__ import annotations

import unittest

from helpers import PB_SHA, PIN, PLAYBOOK, SP, TAG, tree

import _common
import check_pins
import check_pins_exist
import check_first_read
import check_workload_entry
import check_make_targets
import check_markdown
import check_matrix
import check_naming
import check_prose_labels
import check_parity
import check_public_safety

# Bad inputs are assembled from pieces so this file does not trip the gates itself.
FSXN = "FS" + "xN"
BARE = "FS" + "x ONTAP"
S3AP = "S3" + " AP"
WF = "Workload" + " Factory"
BX = "Blue" + "XP"


class Pins(unittest.TestCase):
    def test_good(self):
        r = tree({"a.md": f"{SP}/blob/{TAG}/docs/x.md\n{PLAYBOOK}/blob/{PB_SHA}/docs/y.md\n"})
        self.assertEqual(check_pins.scan(r), [])

    def test_serverless_blob_main_fails(self):
        r = tree({"a.md": f"{SP}/blob/main/docs/x.md\n"})
        self.assertTrue(check_pins.scan(r))

    def test_serverless_other_tag_fails(self):
        r = tree({"a.md": f"{SP}/blob/v9.9.9/docs/x.md\n"})
        self.assertTrue(check_pins.scan(r))

    def test_playbook_blob_main_fails(self):
        r = tree({"a.md": f"{PLAYBOOK}/blob/main/README.md\n"})
        self.assertTrue(check_pins.scan(r))

    def test_playbook_other_sha_fails(self):
        r = tree({"a.md": f"{PLAYBOOK}/blob/{'c' * 40}/README.md\n"})
        self.assertTrue(check_pins.scan(r))

    def test_playbook_short_sha_fails(self):
        r = tree({"a.md": f"{PLAYBOOK}/blob/{PB_SHA[:12]}/README.md\n"})
        self.assertTrue(check_pins.scan(r))

    def test_tag_on_wrong_repo_fails(self):
        r = tree({"a.md": f"{PLAYBOOK}/blob/{TAG}/README.md\n"})
        self.assertTrue(check_pins.scan(r))

    def test_malformed_pin_fails(self):
        r = tree({"docs/reference-pins.md": "Pinned tag: v1\n"}, with_pin=False)
        self.assertTrue(check_pins.scan(r))

    def test_missing_playbook_pin_fails(self):
        body = f"Serverless-Patterns pinned tag: `{TAG}`\nServerless-Patterns pinned commit: `{'a' * 40}`\n"
        r = tree({"docs/reference-pins.md": body}, with_pin=False)
        self.assertTrue(check_pins.scan(r))

    def test_missing_pin_fails(self):
        self.assertTrue(check_pins.scan(tree({"a.md": "x\n"}, with_pin=False)))

    def test_link_in_yaml_is_scanned(self):
        r = tree({".github/workflows/x.yml": f"# {PLAYBOOK}/blob/main/a\n"})
        self.assertTrue(check_pins.scan(r))

    def test_issue_link_is_not_a_pinned_ref(self):
        r = tree({"a.md": f"{PLAYBOOK}/issues/new?template=cross-repo-finding.yml\n"})
        self.assertEqual(check_pins.scan(r), [])


class Naming(unittest.TestCase):
    def test_each_forbidden_term_fails(self):
        for bad in (FSXN, BARE, f"{S3AP}s", WF, BX, "NetApp" + " Console", "Amazon FS" + "x"):
            with self.subTest(bad=bad):
                self.assertTrue(check_naming.scan(tree({"a.md": f"text {bad} text\n"})))

    def test_good_forms_pass(self):
        ok = "Amazon FSx for NetApp ONTAP, FSx for ONTAP, S3 Access Points, FSx-for-ONTAP-S3AccessPoints\n"
        self.assertEqual(check_naming.scan(tree({"a.md": ok})), [])

    def test_allow_marker(self):
        r = tree({"a.md": f"title {FSXN} <!-- allow:naming -->\n"})
        self.assertEqual(check_naming.scan(r), [])


class ProseLabels(unittest.TestCase):
    BAD = (
        "本番で root を避けるのは、" + "筆者の" + "推奨です。",
        "代替の方法（" + "筆者の" + "推定。確認していません）",
        "Avoiding root is " + "my " + "recommendation.",
        "原因は" + "順序からの" + "推論です。",
        "- **" + "限界" + ":** AWS 内部の動きは観測していません。",
        "どのツールを選ぶかは、" + "次の" + "目安で決められます。",
        "## " + "自" + "環境での再現",
    )

    def test_each_label_fails(self):
        for bad in self.BAD:
            with self.subTest(bad=bad):
                self.assertTrue(check_prose_labels.scan(tree({"a.md": bad + "\n"})))

    def test_sourced_prose_passes(self):
        ok = "AWS のユーザーガイドは、root（UID 0）に結び付けると、すべてのファイル操作が許可されると書いています。\n- 分からないこと: AWS のサービスの中の経路。\n## 自分の環境で検証をなぞる手順\n"
        self.assertEqual(check_prose_labels.scan(tree({"a.md": ok})), [])

    def test_allow_marker_and_fences(self):
        r = tree(
            {"a.md": "引用: " + "筆者の" + "推定 <!-- allow:prose -->\n```\n" + "筆者の" + "推定\n```\n"}
        )
        self.assertEqual(check_prose_labels.scan(r), [])

    def test_repository_is_clean(self):
        self.assertEqual(check_prose_labels.scan(_common.ROOT), [])


class PublicSafety(unittest.TestCase):
    def bad(self, text):
        return check_public_safety.scan(tree({"a.md": text + "\n"}))

    def test_bad_inputs_fail(self):
        # Assembled at run time so that the source holds no literal that looks like a real identifier.
        samples = [
            "account " + "1234" + "5678" + "9013",
            "ip " + ".".join(["192", "168", "1", "5"]),
            "ip " + ".".join(["8", "8", "8", "8"]),
            "mail someone" + "@" + "corp.test",
            "id fs-" + "0a1b2c3d" + "4e5f60718",
            "alias real-bucket-ext-" + "s3alias",
            "case " + "123" + "4567",
            "path /" + "Users" + "/somebody/x",
        ]
        for s in samples:
            with self.subTest(s=s):
                self.assertTrue(self.bad(s))

    def test_placeholders_pass(self):
        ok = " ".join(
            [
                "123456" + "789012",
                "1" * 12,
                "1111" + "2222" + "3333",
                "987654" + "321098",
                ".".join(["203", "0", "113", "9"]),
                ".".join(["198", "51", "100", "2"]),
                "10.0.1.0/24",
                "10.0.0.0/16",
                "user" + "@" + "example.com",
                "fs-" + "0123456789" + "abcdef0",
                "example-ap-ext-" + "s3alias",
                "127.0.0.1",
            ]
        )
        self.assertEqual(self.bad(ok), [])

    def test_allow_marker(self):
        self.assertEqual(self.bad(".".join(["8"] * 4) + " allow:safety"), [])


class Parity(unittest.TestCase):
    def test_pair_ok(self):
        r = tree(
            {
                "docs/a.md": "# T\n\n## A\n\n| x | y |\n|---|---|\n",
                "docs/a.en.md": "# T\n\n## A\n\n| x | y |\n|---|---|\n",
            }
        )
        self.assertEqual(check_parity.scan(r), [])

    def test_missing_pair_fails(self):
        self.assertTrue(check_parity.scan(tree({"docs/a.md": "# T\n"})))
        self.assertTrue(check_parity.scan(tree({"docs/a.en.md": "# T\n"})))

    def test_heading_count_fails(self):
        r = tree({"docs/a.md": "# T\n## A\n", "docs/a.en.md": "# T\n"})
        self.assertTrue(check_parity.scan(r))

    def test_table_columns_fail(self):
        r = tree(
            {
                "docs/a.md": "# T\n\n| x | y |\n|---|---|\n",
                "docs/a.en.md": "# T\n\n| x | y | z |\n|---|---|---|\n",
            }
        )
        self.assertTrue(check_parity.scan(r))

    def test_note_count_fails(self):
        r = tree({"docs/a.md": "# T\n\n> note\n", "docs/a.en.md": "# T\n"})
        self.assertTrue(check_parity.scan(r))

    def test_exempt_needs_no_pair(self):
        self.assertEqual(check_parity.scan(tree({"AGENTS.md": "# A\n", "docs/agent/x.md": "# A\n"})), [])


MATRIX_HEAD = "| Tool | List | Get | Put | Multipart | Delete | Mount | Date | Pinned Playbook commit | Source |\n|---|---|---|---|---|---|---|---|---|---|\n"


def row(cells):
    return "| t | " + " | ".join(cells) + " | - | - | - |\n"


class Matrix(unittest.TestCase):
    def run_text(self, body):
        return check_matrix.scan_text("m.md", MATRIX_HEAD + body, PB_SHA[:12])

    def test_all_candidate_ok(self):
        p, stale, rows = self.run_text(row(["C"] * 6))
        self.assertEqual((p, stale, rows), ([], 0, 1))

    def test_candidate_with_number_fails(self):
        p, _, _ = self.run_text(row(["C 5 GiB"] + ["C"] * 5))
        self.assertTrue(p)

    def test_measured_without_link_fails(self):
        p, _, _ = self.run_text(row(["M"] + ["C"] * 5))
        self.assertTrue(p)

    def test_documented_without_url_fails(self):
        p, _, _ = self.run_text(row(["D 2026-01-01"] + ["C"] * 5))
        self.assertTrue(p)

    def test_documented_ok_and_stale_count(self):
        cells = ["D https://example.com/doc 2026-01-01"] + ["C"] * 5
        p, stale, _ = self.run_text(row(cells))
        self.assertEqual((p, stale), ([], 1))

    def test_unknown_cell_fails(self):
        p, _, _ = self.run_text(row(["maybe"] + ["C"] * 5))
        self.assertTrue(p)


class MakeTargets(unittest.TestCase):
    MK = ".PHONY: a b\na:\n\ttrue\nb:\n\ttrue\n"

    def test_ok(self):
        r = tree({"Makefile": self.MK, "AGENTS.md": "`make a`\n```\nmake b\n```\n"})
        self.assertEqual(check_make_targets.scan(r), [])

    def test_missing_target_fails(self):
        r = tree({"Makefile": self.MK, "AGENTS.md": "run `make nope`\n"})
        self.assertTrue(check_make_targets.scan(r))

    def test_missing_target_in_fence_fails(self):
        r = tree({"Makefile": self.MK, "AGENTS.md": "```\nmake nope\n```\n"})
        self.assertTrue(check_make_targets.scan(r))

    def test_not_phony_fails(self):
        r = tree({"Makefile": ".PHONY: a\na:\n\ttrue\nb:\n\ttrue\n"})
        self.assertTrue(check_make_targets.scan(r))

    def test_prose_make_is_ignored(self):
        r = tree({"Makefile": self.MK, "AGENTS.md": "make sure to read\n"})
        self.assertEqual(check_make_targets.scan(r), [])


class FirstRead(unittest.TestCase):
    L = "https://" + check_first_read.LIMITS
    P = "https://" + check_first_read.PERF
    BASE = {"AGENTS.md": f"{L} {P}\n", "docs/agent/primary-sources.md": f"{L} {P}\n"}

    def test_ok(self):
        self.assertEqual(check_first_read.scan(tree(self.BASE)), [])

    def test_missing_link_fails(self):
        r = tree({**self.BASE, "AGENTS.md": f"{self.L}\n"})
        self.assertTrue(check_first_read.scan(r))

    def test_missing_doc_fails(self):
        r = tree({"AGENTS.md": f"{self.L} {self.P}\n"})
        self.assertTrue(check_first_read.scan(r))

    def test_claim_without_link_fails(self):
        r = tree({**self.BASE, "docs/a.md": "ボリューム数の上限は 491 です。\n"})
        self.assertTrue(check_first_read.scan(r))

    def test_claim_with_link_ok(self):
        r = tree(
            {**self.BASE, "docs/a.md": f"The maximum number of volumes is listed in [Quotas]({self.L}).\n"}
        )
        self.assertEqual(check_first_read.scan(r), [])


class Markdown(unittest.TestCase):
    def test_unbalanced_fence_fails(self):
        self.assertTrue(check_markdown.scan(tree({"a.md": "```\nx\n"})))

    def test_no_final_newline_fails(self):
        self.assertTrue(check_markdown.scan(tree({"a.md": "x"})))

    def test_ja_verb_heading_fails(self):
        self.assertTrue(check_markdown.scan(tree({"a.md": "# 題\n\n## 設定を確認する\n"})))

    def test_ja_noun_heading_ok(self):
        self.assertEqual(check_markdown.scan(tree({"a.md": "# 題\n\n## 設定の確認手順\n"})), [])

    def test_en_heading_not_checked(self):
        self.assertEqual(check_markdown.scan(tree({"a.en.md": "# T\n\n## Check the setting\n"})), [])


class PinsExist(unittest.TestCase):
    def test_peeled_wins(self):
        out = "1111\trefs/tags/t\n2222\trefs/tags/t^{}\n"
        self.assertEqual(check_pins_exist.resolve(out, "t"), "2222")

    def test_missing_is_none(self):
        self.assertIsNone(check_pins_exist.resolve("1111\trefs/tags/other\n", "t"))


SPOKE = "Example-Spoke"
SPOKE_SHA = "d" * 40  # allow:safety
SPOKE_URL = f"https://github.com/Yoshiki0705/{SPOKE}"
SPOKE_PIN = f"Spoke pinned commit: {SPOKE} `{SPOKE_SHA}`\n"


def entry_page(lang, rows=None, questions=None, extra=""):
    """A minimal entry page. rows: [(name, design, build, operate)], questions: [(q, row, link)]."""
    wl, q = ("ワークロード", "問い") if lang == "ja" else ("Workload", "Question")
    page = f"{SPOKE_URL}/blob/{SPOKE_SHA}/docs/a.md"
    rows = rows if rows is not None else [("W1", f"[a]({page})", f"[a]({page})", f"[a]({page})")]
    questions = questions if questions is not None else [("q1", "W1", f"[a]({page})")]
    out = [f"| {wl} | d | b | o |", "|---|---|---|---|"] + [f"| {' | '.join(r)} |" for r in rows]
    out += ["", f"| {q} | row | page |", "|---|---|---|"] + [f"| {' | '.join(x)} |" for x in questions]
    return "\n".join(out) + "\n" + extra


def entry_tree(ja=None, en=None, pin=SPOKE_PIN):
    files = {
        "docs/reference-pins.md": PIN + pin,
        "docs/workload-entry.md": ja if ja is not None else entry_page("ja"),
        "docs/workload-entry.en.md": en if en is not None else entry_page("en"),
    }
    for rel in check_workload_entry.REACHED_FROM:
        files[rel] = "see workload-entry\n"
    return tree(files, with_pin=False)


class SpokePins(unittest.TestCase):
    def test_spoke_link_with_pinned_ref_passes(self):
        r = tree(
            {"docs/reference-pins.md": PIN + SPOKE_PIN, "a.md": f"{SPOKE_URL}/blob/{SPOKE_SHA}/x.md\n"},
            with_pin=False,
        )
        self.assertEqual(check_pins.scan(r), [])

    def test_spoke_link_with_other_ref_fails(self):
        r = tree(
            {"docs/reference-pins.md": PIN + SPOKE_PIN, "a.md": f"{SPOKE_URL}/blob/main/x.md\n"},
            with_pin=False,
        )
        self.assertTrue(check_pins.scan(r))

    def test_spoke_without_pin_fails_on_the_entry_page(self):
        r = tree(
            {"docs/reference-pins.md": PIN, "docs/workload-entry.md": f"{SPOKE_URL}/blob/{SPOKE_SHA}/x.md\n"},
            with_pin=False,
        )
        self.assertTrue(check_pins.scan(r))

    def test_pin_parsing(self):
        r = tree({"docs/reference-pins.md": PIN + SPOKE_PIN}, with_pin=False)
        self.assertEqual(_common.pinned(r).spokes, {SPOKE: SPOKE_SHA})

    def test_linked_targets_lists_pinned_blob_links_only(self):
        r = tree({"a.md": f"{SPOKE_URL}/blob/{SPOKE_SHA}/x.md#h and {SPOKE_URL}/blob/main/y.md\n"})
        self.assertEqual(check_pins_exist.linked_targets(r), [(SPOKE, SPOKE_SHA, "x.md")])


class WorkloadEntry(unittest.TestCase):
    def test_good(self):
        self.assertEqual(check_workload_entry.scan(entry_tree()), [])

    def test_empty_phase_cell_fails(self):
        ja = entry_page("ja", rows=[("W1", "[a](docs/x.md)", "none", "[a](docs/x.md)")])
        self.assertTrue(any("build" in p for p in check_workload_entry.scan(entry_tree(ja=ja))))

    def test_question_with_unknown_row_fails(self):
        ja = entry_page("ja", questions=[("q1", "W9", "[a](x)")])
        self.assertTrue(any("unknown row" in p for p in check_workload_entry.scan(entry_tree(ja=ja))))

    def test_row_without_a_question_fails(self):
        page = f"{SPOKE_URL}/blob/{SPOKE_SHA}/docs/a.md"
        cells = (f"[a]({page})",) * 3
        ja = entry_page("ja", rows=[("W1", *cells), ("W2", *cells)])
        self.assertTrue(
            any("no question reaches row 'W2'" in p for p in check_workload_entry.scan(entry_tree(ja=ja)))
        )

    def test_first_page_outside_the_row_fails(self):
        ja = entry_page("ja", questions=[("q1", "W1", "[z](https://example.com/z)")])
        self.assertTrue(any("not a link in row" in p for p in check_workload_entry.scan(entry_tree(ja=ja))))

    def test_unlinked_pinned_spoke_fails(self):
        extra = f"Spoke pinned commit: Other-Spoke `{'e' * 40}`\n"
        problems = check_workload_entry.scan(entry_tree(pin=SPOKE_PIN + extra))
        self.assertTrue(any("Other-Spoke" in p for p in problems))

    def test_missing_relative_link_fails(self):
        ja = entry_page("ja", extra="[x](nothing-here.md)\n")
        self.assertTrue(any("does not exist" in p for p in check_workload_entry.scan(entry_tree(ja=ja))))

    def test_language_mismatch_fails(self):
        page = f"{SPOKE_URL}/blob/{SPOKE_SHA}/docs/a.md"
        cells = (f"[a]({page})",) * 3
        en = entry_page(
            "en",
            rows=[("W1", *cells), ("W2", *cells)],
            questions=[("q1", "W1", f"[a]({page})"), ("q2", "W2", f"[a]({page})")],
        )
        self.assertTrue(any("differ" in p for p in check_workload_entry.scan(entry_tree(en=en))))

    def test_page_not_reachable_from_readme_fails(self):
        r = entry_tree()
        (r / "README.md").write_text("nothing\n", encoding="utf-8")
        self.assertTrue(any("README.md" in p for p in check_workload_entry.scan(r)))

    def test_real_page_passes(self):
        self.assertEqual(check_workload_entry.scan(_common.ROOT), [])


if __name__ == "__main__":
    unittest.main()
