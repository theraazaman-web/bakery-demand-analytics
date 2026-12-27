"""Download and inspect the raw Bread Basket (Edinburgh) transactions dataset."""

from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.request import urlretrieve

DATASET_URL = (
    "https://raw.githubusercontent.com/prasertcbs/basic-dataset/master/BreadBasket_DMS.csv"
)
DEFAULT_RAW_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "BreadBasket_DMS.csv"


def download_breadbasket_csv(
    url: str = DATASET_URL,
    destination: Path = DEFAULT_RAW_PATH,
    overwrite: bool = False,
) -> Path:
    """Download BreadBasket_DMS.csv if absent or when overwrite=True."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists() and not overwrite:
        return destination

    urlretrieve(url, destination)
    return destination


def file_sha256(path: Path) -> str:
    """Compute SHA-256 digest for provenance verification."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    out_path = download_breadbasket_csv()
    size_kb = out_path.stat().st_size / 1024
    print(f"Dataset ready at: {out_path} ({size_kb:.1f} KB)")
    print(f"SHA-256: {file_sha256(out_path)}")
