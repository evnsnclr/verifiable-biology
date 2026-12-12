"""Offline regression tests. Neither the evidence nor downloaded code is executed."""
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import catalog
import release


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "random-rna"
        shutil.copytree(catalog.RESULTS / "random-rna", self.folder)
        catalog.read_record(self.folder)

    def test_unlisted_evidence(self):
        (self.folder / "evidence" / "extra.txt").write_text("unreviewed")
        with self.assertRaisesRegex(SystemExit, "evidence changed"):
            catalog.read_record(self.folder)

    def test_changed_evidence(self):
        path = self.folder / "evidence" / "run.py"
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaisesRegex(SystemExit, "evidence changed"):
            catalog.read_record(self.folder)

    def test_interval_mismatch(self):
        path = self.folder / "result.json"
        row = json.loads(path.read_bytes())
        row["interval"] = ["0", "1"]
        path.write_text(json.dumps(row))
        with self.assertRaisesRegex(SystemExit, "interval mismatch"):
            catalog.read_record(self.folder)

    def test_outside_link(self):
        page = self.folder / "README.md"
        page.write_text("[outside](../private.md)\n")
        with self.assertRaisesRegex(SystemExit, "broken local link"):
            catalog.check_links([page])


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.commit = release.git("rev-parse", "HEAD").decode().strip()
        cls.tag = "v0.0.0"
        cls.name = release.filename(cls.tag)
        cls.prefix = cls.name[:-4] + "/"
        cls.data = release.git("archive", "--format=zip", "--prefix=" + cls.prefix, cls.commit)
        cls.ids = list(release.compare_archive(cls.data, cls.tag, cls.commit))

    def test_replaced_file(self):
        changed = io.BytesIO()
        with ZipFile(io.BytesIO(self.data)) as original, ZipFile(changed, "w") as out:
            out.comment = original.comment
            for item in original.infolist():
                body = original.read(item)
                if item.filename == self.prefix + "README.md":
                    body = bytes([body[0] ^ 1]) + body[1:]
                out.writestr(item, body)
        with self.assertRaisesRegex(SystemExit, "wrong contents"):
            release.compare_archive(changed.getvalue(), self.tag, self.commit)

    def test_moved_tag(self):
        with self.assertRaisesRegex(SystemExit, "ZIP commit"):
            release.compare_archive(self.data, self.tag, "0" * 40)

    def test_missing_members(self):
        empty = io.BytesIO()
        with ZipFile(empty, "w") as out:
            out.comment = self.commit.encode()
        with self.assertRaisesRegex(SystemExit, "incomplete ZIP"):
            release.compare_archive(empty.getvalue(), self.tag, self.commit)

    def test_public_receipt(self):
        files = {self.name: self.data, "SHA256SUMS": release.sums(self.tag, self.data)}
        meta = dict(tag_name=self.tag, draft=False, published_at="2026-01-01T00:00:00Z",
                    assets=[dict(name=k, state="uploaded", digest="sha256:" + release.sha(v))
                            for k, v in files.items()])
        responses = {release.API + "/releases/tags/" + self.tag: json.dumps(meta).encode(),
                     release.API + "/commits/" + self.tag: json.dumps({"sha": self.commit}).encode()}
        base = release.REPO + "/releases/download/" + self.tag + "/"
        responses.update({base + name: data for name, data in files.items()})
        with patch.object(release, "get", side_effect=responses.__getitem__):
            row = release.receipt(self.tag, self.ids, None)
            self.assertEqual(row["sha256"], release.sha(self.data))
            with self.assertRaisesRegex(SystemExit, "first release"):
                release.receipt(self.tag, self.ids[:-1], None)
            with self.assertRaisesRegex(SystemExit, "differs from releases.json"):
                release.receipt(self.tag, self.ids, None, dict(row, sha256="0" * 64))
            responses[base + "SHA256SUMS"] = b"replacement"
            with self.assertRaisesRegex(SystemExit, "GitHub digest"):
                release.receipt(self.tag, self.ids, None)


if __name__ == "__main__":
    unittest.main()
