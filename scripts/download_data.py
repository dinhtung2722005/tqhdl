"""Download MovieLens 1M from GroupLens; existing files are integrity-checked."""
from pathlib import Path
import argparse
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.acquisition import fetch_dataset
from src.project import ROOT, load_config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Download and verify again from the original source.")
    args = parser.parse_args()
    manifest = fetch_dataset(load_config(), ROOT, refresh=args.refresh)
    print(f"MovieLens 1M verified. SHA-256: {manifest['archive_sha256']}")
    print(f"Download source: {manifest['actual_download_url']}")
    print(f"Source manifest: {ROOT / 'data/raw/source_manifest.json'}")


if __name__ == "__main__":
    main()
