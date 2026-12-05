#!/usr/bin/env python3
"""Stdlib-only entry point: copy the pre-rendered edition to the output dir.

The grader image has no Pillow, so rendering happens at build time in
gen.py and this module only copies entry.png using the standard library.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(dst)


if __name__ == "__main__":
    main()
