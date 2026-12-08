"""Download original MovieLens files and verify integrity without modifying them."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import re
import shutil
import ssl
import urllib.request
import urllib.error
import zipfile
import truststore

from src.project import write_json

MEMBERS = ("ml-1m/README", "ml-1m/ratings.dat", "ml-1m/users.dat", "ml-1m/movies.dat")


def digest(path: Path, algorithm: str = "sha256") -> str:
    hasher = hashlib.new(algorithm)
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def validate_members(archive: zipfile.ZipFile) -> None:
    names = archive.namelist()
    allowed = set(MEMBERS) | {"ml-1m/"}
    if set(names) - allowed or len(names) != len(set(names)):
        raise ValueError("ZIP contains unexpected or duplicate paths; nothing extracted.")
    if not set(MEMBERS).issubset(names):
        raise ValueError("ZIP is missing expected MovieLens source files.")
    if sum(info.file_size for info in archive.infolist()) > 128 * 1024 * 1024:
        raise ValueError("Unexpectedly large MovieLens ZIP.")
    if archive.testzip() is not None:
        raise ValueError("ZIP CRC validation failed.")


def _request(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": "PT10-MovieLens-Research/1.0"})
    context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    return urllib.request.urlopen(request, timeout=90, context=context)


def fetch_dataset(config: dict, root: Path, refresh: bool = False) -> dict:
    dataset = config["dataset"]
    raw = root / dataset["raw_dir"]
    raw.mkdir(parents=True, exist_ok=True)
    manifest_path = raw / "source_manifest.json"
    archive_path = raw / "ml-1m.zip"
    expected_sha256 = dataset["archive_sha256"]
    if re.fullmatch(r"[0-9a-f]{64}", expected_sha256) is None:
        raise ValueError("A pinned source SHA-256 is required before downloading.")

    if manifest_path.exists() and not refresh:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected = manifest.get("sha256", {})
        if set(expected) != set(MEMBERS):
            raise ValueError("Incomplete source manifest. Use --refresh to download again.")
        for member, expected_hash in expected.items():
            path = raw / member
            if not path.is_file() or digest(path) != expected_hash:
                raise ValueError(f"Source file changed or missing: {member}. Use --refresh.")
        if not archive_path.is_file() or digest(archive_path) != expected_sha256:
            raise ValueError("Source ZIP changed or missing. Use --refresh.")
        return manifest

    partial = raw / "ml-1m.zip.part"
    download_url = None
    failures = []
    try:
        for url in [dataset["archive_url"], *dataset.get("archive_mirrors", [])]:
            try:
                with _request(url) as response, partial.open("wb") as handle:
                    total = 0
                    while block := response.read(1024 * 1024):
                        total += len(block)
                        if total > 64 * 1024 * 1024:
                            raise ValueError("Archive exceeds expected download size.")
                        handle.write(block)
                actual_sha256 = digest(partial)
                if actual_sha256 != expected_sha256:
                    raise ValueError(f"SHA-256 mismatch at {url}; data will not be extracted.")
                download_url = url
                break
            except (OSError, urllib.error.URLError) as error:
                failures.append({"url": url, "error": str(error)})
        if download_url is None:
            raise OSError(f"All verified download routes failed: {failures}")
        with zipfile.ZipFile(partial) as archive:
            validate_members(archive)
            for member in MEMBERS:
                destination = raw / member
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, destination.open("wb") as target:
                    shutil.copyfileobj(source, target)
        partial.replace(archive_path)
    finally:
        partial.unlink(missing_ok=True)

    manifest = {
        "dataset": dataset["name"],
        "source_page": dataset["source_page"],
        "archive_url": dataset["archive_url"],
        "actual_download_url": download_url,
        "failed_download_routes": failures,
        "checksum_url": dataset["checksum_url"],
        "archive_sha256_source": dataset["archive_sha256_source"],
        "pinned_sha256_verified": True,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "archive_md5": digest(archive_path, "md5"),
        "archive_sha256": digest(archive_path),
        "sha256": {member: digest(raw / member) for member in MEMBERS},
        "license_note": "See ml-1m/README; research use with conditions, redistribution requires permission.",
        "citation_doi": "https://doi.org/10.1145/2827872",
    }
    write_json(manifest_path, manifest)
    return manifest
