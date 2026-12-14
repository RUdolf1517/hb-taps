#!/usr/bin/env python3
"""Check or refresh shared formulas from their published upstream releases."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import tomllib

OWNER = "RUdolf1517"
FORMULA_DIR = Path(__file__).resolve().parents[1] / "Formula"
PACKAGES = {"tzim": "musl", "tafas": "musl", "tummler": "gnu", "pi-clock": "gnu"}
VERSION = re.compile(r'^  version "((?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))"$', re.M)
PAIR = re.compile(r'^\s*url "([^"]+\.tar\.gz)"\s+sha256 "([a-f0-9]{64})"$', re.M)
BEER_URL = re.compile(
    r'^  url "https://github\.com/RUdolf1517/beer-rs/archive/refs/tags/v'
    r'((?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))\.tar\.gz"$',
    re.M,
)
BEER_SHA = re.compile(r'^  sha256 "[a-f0-9]{64}"$', re.M)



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
    class_name = "".join(part.capitalize() for part in package.split("-"))
    start = re.search(rf"^class {class_name} < Formula$", raw, re.M)
    if start is None:
        raise ValueError(f"{package}: unexpected formula class")
    return raw[start.start():]


def version_key(number):
    return tuple(map(int, number.split(".")))


def beer_update(current):
    versions = BEER_URL.findall(current)
    if len(versions) != 1 or len(BEER_SHA.findall(current)) != 1:
        raise ValueError("beer-rs: expected one versioned source URL and SHA-256")

    old = versions[0]
    release = api(f"repos/{OWNER}/beer-rs/releases/latest")
    tag = release["tag_name"]
    if (
        release["draft"] or release["prerelease"]
        or not re.fullmatch(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", tag)
    ):
        raise ValueError(f"beer-rs: expected a published stable release, got {tag}")

    new = tag[1:]
    if version_key(new) < version_key(old):
        raise ValueError(f"beer-rs: upstream {new} would downgrade {old}")
    if new == old:
        return current, new

    url = f"https://github.com/{OWNER}/beer-rs/archive/refs/tags/{tag}.tar.gz"
    with tempfile.TemporaryFile() as archive:
        subprocess.run(["curl", "-fsSL", "--retry", "2", url], stdout=archive, check=True)
        archive.seek(0)
        digest = hashlib.file_digest(archive, "sha256").hexdigest()
        archive.seek(0)
        with tarfile.open(fileobj=archive, mode="r:gz") as source:
            manifest = source.extractfile(f"beer-rs-{new}/Cargo.toml")
            if manifest is None or tomllib.load(manifest)["package"]["version"] != new:
                raise ValueError(f"beer-rs: source manifest does not match {tag}")

    formula = BEER_URL.sub(f'  url "{url}"', current)
    return BEER_SHA.sub(f'  sha256 "{digest}"', formula), new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write verified updates to local formula files")
    args = parser.parse_args()
    updates = {}
    for package in PACKAGES:
        target = FORMULA_DIR / f"{package}.rb"
        current = target.read_text()
        candidate = upstream(package)
        new, old = validate(package, candidate), version(current)
        if version_key(new) < version_key(old):
            raise ValueError(f"{package}: upstream {new} would downgrade {old}")
        if candidate != current:
            updates[target] = candidate
        print(f"{package} {new}: four release digests verified; "
              f"{'update available' if target in updates else 'up to date'}")
    target = FORMULA_DIR / "beer-rs.rb"
    current = target.read_text()
    candidate, new = beer_update(current)
    if candidate != current:
        updates[target] = candidate
    print(f"beer-rs {new}: {'version and source digest verified' if target in updates else 'up to date'}")

    if args.write:
        for target, candidate in updates.items():
            target.write_text(candidate)


if __name__ == "__main__":
    main()
