#!/usr/bin/env python3

""" Converts a directory full of .eml files to a single Unix "mbox" file.
This is similar to http://www.cosmicsoft.net/emlxconvert.html

Accepts as input either an individual .eml file or a directory containing one
or more .eml files.

Usage:
$ ./emlToMbox.py inputdir/ output.mbox
$ ./emlToMbox.py input.eml output.mbox

STATUS:  Lightly tested using Python 3.9.1 
"""

from contextlib import closing
import sys
import mailbox
from pathlib import Path

global debug
debug = True


def main(arguments):
  infile_name = arguments[1]
  dest_name = arguments[2]

  if debug:
    print("Input is:  " + infile_name)
    print("Output is: " + dest_name)

  source = Path(infile_name)
  directory = source.is_dir()
  if not directory and (source.suffix.lower() != ".eml" or not source.is_file()):
    sys.stderr.write("Expected an .eml file or directory: " + infile_name + "\n")
    return 1

  with closing(mailbox.mbox(dest_name, create=True)) as dest_mbox:
    dest_mbox.lock()
    count = 0
    paths = source.rglob("*") if directory else [source]
    for path in paths:
      if path.suffix.lower() != ".eml" or (directory and not path.is_file()):
        continue
      if path.samefile(dest_name):
        if directory:
          continue
        sys.stderr.write("Input and output must be different files.\n")
        return 1
      with path.open("rb") as fi:
        addFileToMbox(fi, dest_mbox)
      count += 1
    if debug:
      print("Processed " + str(count) + " total files.")
  return 0


def addFileToMbox(fi, dest_mbox):
  # Any additional preprocessing logic goes here...
  dest_mbox.add(fi)


if __name__ == "__main__":
  if len(sys.argv) != 3:
    sys.stderr.write("Usage: ./emlToMbox.py input outbox.mbox\n")
    sys.exit(1)
  sys.exit(main(sys.argv))
