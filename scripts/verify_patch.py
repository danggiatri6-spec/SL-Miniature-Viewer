#!/usr/bin/env python3
"""
Automated verification for patches/secondlife-viewer-hybridworld.patch:
1. Verifies patch has no UTF-8 BOM.
2. Verifies every hybridworld/ file referenced in the patch exists in hybridworld/.
3. If --viewer-dir is provided, runs `git apply --check` against that clean Viewer tree.
"""

import argparse
import os
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".", help="Path to SL-Miniature-Viewer root")
    parser.add_argument("--viewer-dir", default="", help="Optional path to clean secondlife/viewer checkout")
    args = parser.parse_args()

    patch_path = os.path.join(args.repo_root, "patches", "secondlife-viewer-hybridworld.patch")
    baseline_path = os.path.join(args.repo_root, "patches", "UPSTREAM_BASELINE.txt")

    if not os.path.isfile(patch_path) or not os.path.isfile(baseline_path):
        print("ERROR: Missing patch or UPSTREAM_BASELINE.txt")
        sys.exit(1)

    with open(patch_path, "rb") as f:
        raw = f.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        print("ERROR: Patch file contains UTF-8 BOM (will break git apply)")
        sys.exit(1)

    text = raw.decode("utf-8")
    referenced = set(re.findall(r"hybridworld/[A-Za-z0-9_./]+\.(?:h|cpp)", text))
    missing = []
    for rel in sorted(referenced):
        full = os.path.join(args.repo_root, rel.replace("/", os.sep))
        if not os.path.isfile(full):
            missing.append(rel)

    if missing:
        print("ERROR: Patch references missing hybridworld files:", missing)
        sys.exit(1)

    print(f"Verified BOM-free patch and {len(referenced)} referenced hybridworld files.")

    if args.viewer_dir:
        res = subprocess.run(
            ["git", "-C", args.viewer_dir, "apply", "--ignore-whitespace", "--check", os.path.abspath(patch_path)],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            print("ERROR: git apply --check failed:\n", res.stderr)
            sys.exit(res.returncode)
        print("Verified git apply --check passed cleanly on viewer-dir.")


if __name__ == "__main__":
    main()
