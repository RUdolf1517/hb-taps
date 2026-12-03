#!/usr/bin/env python3
"""Check or refresh tap formulas from the three upstream repositories."""
import argparse
import base64
import json
from pathlib import Path
import re
import subprocess

OWNER = "RUdolf1517"
FORMULA_DIR = Path(__file__).resolve().parents[1] / "Formula"
PACKAGES = {"tzim": "musl", "tafas": "musl", "tummler": "gnu"}
VERSION = re.compile(r'^  version "((?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))"$', re.M)
PAIR = re.compile(r'^\s*url "([^"]+\.tar\.gz)"\s+sha256 "([a-f0-9]{64})"$', re.M)


def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint], text=True))


def version(formula):
    matches = VERSION.findall(formula)
    if len(matches) != 1:
        raise ValueError("expected exactly one explicit stable formula version")
    return matches[0]


def validate(package, formula):
    repo = f"{OWNER}/{package}"
    number = version(formula)
    tag = f"v{number}"
    release = api(f"repos/{repo}/releases/tags/{tag}")
    if release["tag_name"] != tag or release["draft"] or release["prerelease"]:
        raise ValueError(f"{package}: expected a published stable release for {tag}")
    flavor = PACKAGES[package]
    suffixes = (
        "aarch64-apple-darwin", "x86_64-apple-darwin",
        f"aarch64-unknown-linux-{flavor}", f"x86_64-unknown-linux-{flavor}",
    )
    expected = {f"{package}-{suffix}.tar.gz" for suffix in suffixes}
    assets = {asset["name"]: asset for asset in release["assets"]}
    pairs = PAIR.findall(formula)
    if len(pairs) != len(expected):
        raise ValueError(f"{package}: expected {len(expected)} binary archives")
    for url, digest in pairs:
        url = url.replace("#{version}", number)
        name = url.rsplit("/", 1)[-1]
        if name not in expected:
            raise ValueError(f"{package}: unexpected or repeated archive: {name}")
        expected.remove(name)
        asset = assets.get(name, {})
        if (url != f"https://github.com/{repo}/releases/download/{tag}/{name}"
            or asset.get("browser_download_url") != url
            or asset.get("digest") != f"sha256:{digest}"):
            raise ValueError(f"{package}: release URL or SHA-256 mismatch: {name}")
    return number


def upstream(package):
    repo = f"{OWNER}/{package}"
    default = api(f"repos/{repo}")["default_branch"]
    ref = api(f"repos/{repo}/branches/{default}")["commit"]["sha"]
    content = api(f"repos/{repo}/contents/Formula/{package}.rb?ref={ref}")
    if content.get("encoding") != "base64":
        raise ValueError(f"{package}: expected base64 formula content")
    raw = base64.b64decode(content["content"]).decode("utf-8")
    start = re.search(rf"^class {package.capitalize()} < Formula$", raw, re.M)
    if start is None:
        raise ValueError(f"{package}: unexpected formula class")
    return raw[start.start():]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="update local files; review diff before pushing")
    args = parser.parse_args()
    updates = {}
    for package in PACKAGES:
        target = FORMULA_DIR / f"{package}.rb"
        current = target.read_text()
        candidate = upstream(package)
        new, old = validate(package, candidate), version(current)
        if tuple(map(int, new.split("."))) < tuple(map(int, old.split("."))):
            raise ValueError(f"{package}: upstream {new} would downgrade {old}")
        if candidate != current:
            updates[target] = candidate
        print(f"{package} {new}: four release digests verified; "
              f"{'update available' if target in updates else 'up to date'}")
    if args.write:
        for target, candidate in updates.items():
            target.write_text(candidate)


if __name__ == "__main__":
    main()
