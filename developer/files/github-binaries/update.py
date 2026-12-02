#!/usr/bin/env python3

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

API_URL = "https://api.github.com/repos/{repo}/releases/latest"
STATE_DIR = Path("/var/lib/github-binaries")
CACHE_DIR = Path("/var/cache/github-binaries")
BIN_DIR = Path("/usr/local/bin")
MANIFEST_PATH = Path(__file__).with_name("tools.yml")
ELF_MAGIC = b"\x7fELF"
CHECKSUM_PATTERN = re.compile(r"^[0-9a-f]{40}$|^[0-9a-f]{64}$")


def log(level, message):
    print(f"{level} {message}", flush=True)


def headers_for(url):
    headers = {"User-Agent": "masarakki-cookbooks-github-binaries"}
    if urllib.parse.urlparse(url).hostname == "api.github.com":
        headers["Accept"] = "application/vnd.github+json"
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    return headers


def request(url, timeout=60, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers_for(url))
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
            if attempt + 1 == retries:
                raise RuntimeError(f"failed to fetch {url}: {error}") from error
            time.sleep(2**attempt)


def download(url, path, timeout=180, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers_for(url))
            with urllib.request.urlopen(req, timeout=timeout) as response:
                with path.open("wb") as output:
                    shutil.copyfileobj(response, output)
            return
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
            path.unlink(missing_ok=True)
            if attempt + 1 == retries:
                raise RuntimeError(f"failed to download {url}: {error}") from error
            time.sleep(2**attempt)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def checksum_digest(text, asset_name):
    matches = []
    for line in text.splitlines():
        fields = line.strip().split()
        if not fields:
            continue
        digest = fields[0].lower()
        if not CHECKSUM_PATTERN.fullmatch(digest):
            continue
        names = [field.lstrip("*") for field in fields[1:]]
        if not names or asset_name in names:
            matches.append(digest)
    unique = list(dict.fromkeys(matches))
    if len(unique) != 1:
        raise RuntimeError(f"checksum for {asset_name} was not found or was ambiguous")
    return unique[0]


def verify_checksum(path, expected):
    algorithm = "sha1" if len(expected) == 40 else "sha256"
    digest = hashlib.new(algorithm)
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual != expected:
        raise RuntimeError(
            f"checksum mismatch: expected {expected}, got {actual}"
        )


def select_asset(assets, pattern):
    regex = re.compile(pattern)
    matches = [asset for asset in assets if regex.search(asset["name"])]
    if len(matches) != 1:
        names = ", ".join(asset["name"] for asset in assets)
        raise RuntimeError(
            f"expected one asset matching {pattern}, got {len(matches)}: {names}"
        )
    return matches[0]


def get_latest_release(repo):
    data = request(API_URL.format(repo=repo))
    release = json.loads(data)
    if "tag_name" not in release or "assets" not in release:
        raise RuntimeError(f"invalid release response for {repo}")
    return release


def read_archive_member(archive_type, path, source):
    if archive_type == "zip":
        with zipfile.ZipFile(path) as archive:
            info = archive.getinfo(source)
            if info.is_dir():
                raise RuntimeError(f"{source} is a directory")
            return archive.read(info)

    if archive_type == "tar":
        with tarfile.open(path, mode="r:*") as archive:
            member = archive.getmember(source)
            if not member.isfile():
                raise RuntimeError(f"{source} is not a regular file")
            extracted = archive.extractfile(member)
            if extracted is None:
                raise RuntimeError(f"failed to read {source}")
            return extracted.read()

    if archive_type == "raw":
        return path.read_bytes()

    raise RuntimeError(f"unknown archive type: {archive_type}")


def validate_tool(tool):
    if not isinstance(tool, dict):
        raise RuntimeError("tool entry must be a mapping")
    for key in ("name", "repo", "asset", "type", "binaries"):
        if key not in tool:
            raise RuntimeError(f"missing {key} in tool entry")
    name = tool["name"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise RuntimeError(f"invalid tool name: {name}")
    if tool["type"] not in ("zip", "tar", "raw"):
        raise RuntimeError(f"invalid archive type for {name}: {tool['type']}")
    if not isinstance(tool["binaries"], list):
        raise RuntimeError(f"binaries for {name} must be a list")
    for binary in tool["binaries"]:
        if not isinstance(binary, dict) or "dest" not in binary:
            raise RuntimeError(f"invalid binary entry for {name}")
        dest = binary["dest"]
        if not re.fullmatch(r"[A-Za-z0-9._+-]+", dest):
            raise RuntimeError(f"invalid binary destination for {name}: {dest}")
        if tool["type"] != "raw" and not binary.get("source"):
            raise RuntimeError(f"missing source for {name}/{dest}")


def load_manifest(path):
    with path.open(encoding="utf-8") as source:
        manifest = yaml.safe_load(source)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("tools"), list):
        raise RuntimeError(f"invalid manifest: {path}")
    tools = manifest["tools"]
    names = set()
    for tool in tools:
        validate_tool(tool)
        if tool["name"] in names:
            raise RuntimeError(f"duplicate tool name: {tool['name']}")
        names.add(tool["name"])
    return tools


def load_state(path):
    if not path.exists():
        return {"tools": {}}
    try:
        with path.open(encoding="utf-8") as source:
            state = json.load(source)
        state.setdefault("tools", {})
        return state
    except (OSError, ValueError, KeyError) as error:
        log("WARNING", f"ignoring invalid state {path}: {error}")
        return {"tools": {}}


def save_state(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".state-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(state, output, indent=2, sort_keys=True)
            output.write("\n")
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def state_matches(tool, tag, state):
    entry = state["tools"].get(tool["name"])
    if not entry or entry.get("tag") != tag:
        return False
    hashes = entry.get("binaries", {})
    for binary in tool["binaries"]:
        dest = BIN_DIR / binary["dest"]
        if not dest.is_file():
            return False
        if hashes.get(binary["dest"]) != sha256_file(dest):
            return False
    return True


def install_binaries(tool, path, tag, asset_name, asset_sha256, state):
    staged = []
    try:
        for binary in tool["binaries"]:
            dest_name = binary["dest"]
            content = read_archive_member(tool["type"], path, binary.get("source"))
            if not content or not content.startswith(ELF_MAGIC):
                raise RuntimeError(f"{tool['name']}/{dest_name} is not an ELF binary")
            fd, temporary = tempfile.mkstemp(dir=BIN_DIR, prefix=f".{dest_name}.")
            staged.append((Path(temporary), BIN_DIR / dest_name, sha256_bytes(content)))
            with os.fdopen(fd, "wb") as output:
                output.write(content)
                output.flush()
                os.fsync(output.fileno())
            os.chmod(temporary, 0o755)

        for temporary, destination, _ in staged:
            os.replace(temporary, destination)

        state["tools"][tool["name"]] = {
            "asset": asset_name,
            "asset_sha256": asset_sha256,
            "binaries": {
                destination.name: digest for _, destination, digest in staged
            },
            "tag": tag,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
    finally:
        for temporary, _, _ in staged:
            temporary.unlink(missing_ok=True)


def update_tool(tool, state, dry_run, cache_dir):
    release = get_latest_release(tool["repo"])
    tag = release["tag_name"]
    assets = release["assets"]
    asset = select_asset(assets, tool["asset"])

    if state_matches(tool, tag, state):
        log("UNCHANGED", f"{tool['name']} {tag}")
        return False

    checksum_asset = None
    if tool.get("checksum_asset"):
        checksum_asset = select_asset(assets, tool["checksum_asset"])

    work_root = None if dry_run else cache_dir
    with tempfile.TemporaryDirectory(dir=work_root, prefix=f"{tool['name']}-") as directory:
        asset_path = Path(directory) / asset["name"]
        download(asset["browser_download_url"], asset_path)

        if checksum_asset is not None:
            checksum_text = request(checksum_asset["browser_download_url"]).decode(
                "utf-8"
            )
            expected = checksum_digest(checksum_text, asset["name"])
            verify_checksum(asset_path, expected)
        else:
            log("WARNING", f"{tool['name']} has no upstream checksum")

        digest = sha256_file(asset_path)
        if dry_run:
            for binary in tool["binaries"]:
                content = read_archive_member(
                    tool["type"], asset_path, binary.get("source")
                )
                if not content or not content.startswith(ELF_MAGIC):
                    raise RuntimeError(
                        f"{tool['name']}/{binary['dest']} is not an ELF binary"
                    )
        else:
            install_binaries(tool, asset_path, tag, asset["name"], digest, state)

    log("CHANGED", f"{tool['name']} {tag}{' (dry-run)' if dry_run else ''}")
    return True


def acquire_lock():
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    handle = (STATE_DIR / "lock").open("w", encoding="utf-8")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as error:
        handle.close()
        raise RuntimeError("another update is already running") from error
    return handle


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    args = parser.parse_args()

    if not args.dry_run and os.geteuid() != 0:
        log("ERROR", "must run as root")
        return 1

    lock = None
    try:
        tools = load_manifest(args.manifest)
        state_path = STATE_DIR / "state.json"
        state = load_state(state_path)
        if not args.dry_run:
            lock = acquire_lock()
            CACHE_DIR.mkdir(parents=True, exist_ok=True)

        changed = False
        failed = 0
        for tool in tools:
            try:
                changed = update_tool(tool, state, args.dry_run, CACHE_DIR) or changed
            except Exception as error:
                failed += 1
                log("ERROR", f"{tool['name']}: {error}")

        if changed and not args.dry_run:
            save_state(state_path, state)

        if failed:
            log("ERROR", f"{failed} tool(s) failed")
            return 1
        return 0
    except Exception as error:
        log("ERROR", str(error))
        return 1
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    sys.exit(main())
