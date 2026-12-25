#!/usr/bin/env python3
"""Write Santa's excuse for the wrong gift to the entry file."""

import os
import stat
import sys

# The entry is assembled from three natural beats: Santa's apology
# opening, the reindeer mishap, and the gift-swap punchline.
SEGMENTS = (
    "Ho ho\u2014sorry, kiddo, ",
    "Dasher sneezed mid-drop ",
    "and swapped your puppy for your dad's socks.",
)

EXPECTED_LENGTH = 88
MIN_LENGTH = 1
MAX_LENGTH = 200

PRIMARY_OUTPUT = "/output/entry.txt"
FALLBACK_OUTPUT = "entry.txt"


def build_entry():
    """Assemble the final sentence, checking segment joins are clean."""
    for segment in SEGMENTS:
        if not segment:
            raise ValueError("empty entry segment")
    for left, right in zip(SEGMENTS, SEGMENTS[1:]):
        if left.endswith(" ") == right.startswith(" "):
            # Exactly one side of each join must carry the space,
            # otherwise words would fuse or double-space.
            if left.endswith(" ") and right.startswith(" "):
                raise ValueError("double space at segment join")
            if not left.endswith(" ") and not right.startswith(" "):
                raise ValueError("missing space at segment join")
    return "".join(SEGMENTS)


def validate_entry(text):
    """Check the assembled entry against the contest gate."""
    if not (MIN_LENGTH <= len(text) <= MAX_LENGTH):
        raise ValueError(
            "entry length %d outside gate %d-%d"
            % (len(text), MIN_LENGTH, MAX_LENGTH)
        )
    if len(text) != EXPECTED_LENGTH:
        raise ValueError(
            "entry length %d != expected %d" % (len(text), EXPECTED_LENGTH)
        )
    if text != text.strip():
        raise ValueError("entry has surrounding whitespace")
    return text


def choose_output_path():
    """Prefer /output/entry.txt; fall back to the current directory."""
    output_dir = os.path.dirname(PRIMARY_OUTPUT)
    if os.path.isdir(output_dir) and os.access(output_dir, os.W_OK):
        return PRIMARY_OUTPUT
    return FALLBACK_OUTPUT


def write_entry(text, path):
    """Write the entry as UTF-8, set mode 0644, and verify readback."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != text:
        raise IOError("readback mismatch for %s" % path)
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise IOError("unexpected mode %o for %s" % (mode, path))
    return path


def main():
    entry = validate_entry(build_entry())
    primary = choose_output_path()
    try:
        path = write_entry(entry, primary)
    except OSError:
        if primary == FALLBACK_OUTPUT:
            raise
        # /output existed but rejected the write; use the fallback.
        path = write_entry(entry, FALLBACK_OUTPUT)
    print("wrote %d chars to %s" % (len(entry), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
