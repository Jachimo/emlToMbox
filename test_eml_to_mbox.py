from contextlib import closing
import mailbox
from pathlib import Path
import tempfile
import unittest

from eml_to_mbox import main


class InputSelectionTest(unittest.TestCase):
  def test_directory_names_do_not_count_as_messages(self):
    with tempfile.TemporaryDirectory() as tmp:
      source = Path(tmp) / "archive.eml"
      nested = source / "folder.eml"
      nested.mkdir(parents=True)
      (nested / "one.eml").write_bytes(b"Subject: one\n\nfirst\n")
      (source / "two.EmL").write_bytes(b"Subject: two\n\nsecond\n")
      (source / "ignored.txt").write_bytes(b"Subject: ignored\n\n")
      dest = Path(tmp) / "out.mbox"

      self.assertEqual(main(["eml_to_mbox.py", str(source), str(dest)]), 0)
      with closing(mailbox.mbox(str(dest), create=False)) as messages:
        self.assertCountEqual([m["Subject"] for m in messages], ["one", "two"])

  def test_uppercase_file_appends_to_existing_mailbox(self):
    with tempfile.TemporaryDirectory() as tmp:
      dest = Path(tmp) / "out.mbox"
      for name in ("first.eml", "second.EML"):
        source = Path(tmp) / name
        source.write_bytes(b"Subject: " + name.encode() + b"\n\nbody\n")
        self.assertEqual(main(["eml_to_mbox.py", str(source), str(dest)]), 0)
      with closing(mailbox.mbox(str(dest), create=False)) as messages:
        self.assertEqual([m["Subject"] for m in messages], ["first.eml", "second.EML"])

  def test_output_inside_input_is_not_imported(self):
    with tempfile.TemporaryDirectory() as tmp:
      dest = Path(tmp) / "output.EML"
      (Path(tmp) / "one.eml").write_bytes(b"Subject: one\n\nfirst\n")
      self.assertEqual(main(["eml_to_mbox.py", tmp, str(dest)]), 0)
      with closing(mailbox.mbox(str(dest), create=False)) as messages:
        self.assertEqual([m["Subject"] for m in messages], ["one"])

  def test_unsupported_input_does_not_create_output(self):
    with tempfile.TemporaryDirectory() as tmp:
      dest = Path(tmp) / "out.mbox"
      self.assertEqual(main(["eml_to_mbox.py", str(Path(tmp) / "notes.txt"), str(dest)]), 1)
      self.assertFalse(dest.exists())

  def test_single_file_cannot_be_its_own_output(self):
    with tempfile.TemporaryDirectory() as tmp:
      source = Path(tmp) / "one.eml"
      original = b"Subject: one\n\nfirst\n"
      source.write_bytes(original)
      self.assertEqual(main(["eml_to_mbox.py", str(source), str(source)]), 1)
      self.assertEqual(source.read_bytes(), original)
      self.assertFalse(Path(str(source) + ".lock").exists())
