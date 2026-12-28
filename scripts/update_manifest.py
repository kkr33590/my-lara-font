#!/usr/bin/env python3
"""
update_manifest.py
Rebuilds fonts.json so it lists every patched .ttf currently in the fonts/ folder,
pointing lara to the raw GitHub URL of each file.
"""

import json
import os

MANIFEST_PATH = "fonts.json"
FONTS_DIR = "fonts"
BRANCH = "main"


def get_repo_owner_and_name():
    repo = os.environ.get("GITHUB_REPOSITORY")  # e.g. "yourname/my-larafonts"
    if repo and "/" in repo:
        owner, name = repo.split("/", 1)
        return owner, name
    return "YOUR_GITHUB_USERNAME", "my-larafonts"


def main():
    owner, repo_name = get_repo_owner_and_name()

    if os.path.exists(MANIFEST_PATH):
        with open(MANIFEST_PATH, "r") as f:
            manifest = json.load(f)
    else:
        manifest = {}

    manifest.setdefault("repo_name", "My Custom Fonts")
    manifest.setdefault("repo_author", owner)
    manifest.setdefault("repo_icon", f"https://raw.githubusercontent.com/{owner}/{repo_name}/{BRANCH}/icon.png")

    entries = []
    if os.path.isdir(FONTS_DIR):
        for fname in sorted(os.listdir(FONTS_DIR)):
            if not fname.lower().endswith(".ttf"):
                continue
            display_name = fname.replace("-SFUI.ttf", "").replace("_", " ").replace("-", " ")
            raw_url = f"https://raw.githubusercontent.com/{owner}/{repo_name}/{BRANCH}/{FONTS_DIR}/{fname}"
            entries.append({
                "name": display_name,
                "author": manifest["repo_author"],
                "file": raw_url
            })

    manifest["fonts"] = entries

    with open(MANIFEST_PATH, "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"fonts.json updated with {len(entries)} font(s).")


if __name__ == "__main__":
    main()