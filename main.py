#!/usr/bin/env python3
"""Emit the chosen hotfix subject as a single-line text entry."""

import os
import sys
import tempfile
from pathlib import Path

LINE = "fix(checkout): stop double charges; pager gets the weekend off"


def checked_bytes(line):
    if not 1 <= len(line) <= 100:
        raise ValueError("entry must be between 1 and 100 characters")
    if not line.strip():
        raise ValueError("entry must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must fit on one line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("entry must not contain control characters")
    return (line + "\n").encode("utf-8")


def output_path():
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(base).expanduser() / "entry.txt"


def write_entry(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, path)
        dir_fd = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def main():
    data = checked_bytes(LINE)
    path = output_path()
    write_entry(path, data)
    if path.read_bytes() != data:
        raise OSError("written entry does not match intended bytes")
    if path.stat().st_mode & 0o777 != 0o644:
        raise OSError("written entry does not have mode 0644")
    return 0


if __name__ == "__main__":
    sys.exit(main())
