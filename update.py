#!/usr/bin/python3
"""Update all GitHub release packages in this Homebrew tap."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
RELEASE_URL = re.compile(
    r"https://github\.com/([\w.-]+/[\w.-]+)/releases/download/"
    r"(v?)(#\{version\}|\d+(?:\.\d+)*)/([^/]+)"
)


def download(url, destination):
    subprocess.run([
        "curl", "-qfsSL", "--proto", "=https", "--retry", "3", "--retry-all-errors",
        "--connect-timeout", "20", "--max-time", "300", "--output", str(destination), url,
    ], check=True)


def latest_release(repo, prefix, filename):
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory) / "download"
        download(f"https://api.github.com/repos/{repo}/releases/latest", data)
        release = json.loads(data.read_bytes())
        tag = release["tag_name"]
        if not re.fullmatch(prefix + r"\d+(?:\.\d+)*", tag):
            raise ValueError(f"unexpected release tag {tag!r}")

        version = tag[len(prefix):]
        filename = filename.replace("#{version}", version)
        url = f"https://github.com/{repo}/releases/download/{tag}/{filename}"
        asset = next((a for a in release["assets"] if a["browser_download_url"] == url), None)
        if not asset:
            raise ValueError(f"missing release asset {url}")

        # A release can be republished without changing its tag.
        download(url, data)
        digest = hashlib.sha256()
        with data.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        checksum = digest.hexdigest()
        if asset.get("digest") and asset["digest"] != f"sha256:{checksum}":
            raise ValueError(f"GitHub digest mismatch for {filename}")
        return version, checksum


def field(source, name):
    matches = re.findall(rf'^  {name} "([^"\n]*)"$', source, re.MULTILINE)
    if len(matches) != 1 or (name != "sha256" and not matches[0]):
        raise ValueError(f"expected one top-level {name} declaration")
    return matches[0]


def update(source):
    url = field(source, "url")
    sha = field(source, "sha256")
    match = RELEASE_URL.fullmatch(url)
    if not match:
        raise ValueError(f"expected a GitHub release URL, got {url!r}")

    repo, prefix, version, filename = match.groups()
    templated = version == "#{version}"
    current = field(source, "version") if templated else version
    latest, checksum = latest_release(repo, prefix, filename)
    if tuple(map(int, latest.split("."))) < tuple(map(int, current.split("."))):
        raise ValueError(f"refusing to downgrade {current} to {latest}")

    if templated:
        source = source.replace(f'\n  version "{current}"', f'\n  version "{latest}"', 1)
    else:
        new_url = url.replace(f"/download/{prefix}{current}/", f"/download/{prefix}{latest}/")
        source = source.replace(f'\n  url "{url}"', f'\n  url "{new_url}"', 1)
    source = source.replace(f'\n  sha256 "{sha}"', f'\n  sha256 "{checksum}"', 1)
    return source, current, latest, checksum


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="show changes without writing files")
    args = parser.parse_args()

    paths = sorted((ROOT / "Formula").rglob("*.rb")) + sorted((ROOT / "Casks").rglob("*.rb"))
    if not paths:
        sys.exit("No formulae or casks found.")

    changes = {}
    for path in paths:
        name = path.relative_to(ROOT)
        try:
            source = path.read_text()
            updated, current, latest, checksum = update(source)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            sys.exit(f"{name}: {error}. No files updated.")
        if updated == source:
            print(f"{name}: {current} is up to date", flush=True)
        else:
            version = latest if current == latest else f"{current} -> {latest}"
            print(f"{name}: {version}, sha256 {checksum}", flush=True)
            changes[path] = updated

    # Validate every package before modifying the tap.
    if not args.dry_run:
        for path, updated in changes.items():
            path.write_text(updated)


if __name__ == "__main__":
    main()
