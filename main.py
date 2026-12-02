""""Mitten Nap" — a ginger kitten asleep in a cream knitted mitten.

make.fun entry: "Cutest Kitten Picture Showdown"
(u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115, $2).

The picture is a 1024x1024 PNG (459,467 bytes, under the 1 MiB cap)
stored in this repo as the binary asset ``kitten.png`` beside this
script. This program's only job is to place an exact copy of that
asset at ``/output/entry.png``.

Why a plain copy instead of generating pixels here: an earlier build
attempt embedded the PNG as base64 inside main.py and ran out of
output tokens mid-file, producing a truncated program. The asset
stays a separate binary file; the script never embeds it.

Invariants the code below enforces:
- The ``/output`` directory itself is never removed; only the files
  and subdirectories inside it are cleared before the copy.
- The written file gets mode 0644.
- After writing, the file is re-read and checked: its SHA-256 must be
  3235aff86c9dded506690a5624a26e0f4b28c12e345f8153562a1833a8396a47
  and its size must be exactly 459467 bytes.
- Every run is deterministic: identical bytes, every time.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

EXPECTED_DIGEST = (
    "3235aff86c9dded506690a5624a26e0f4b28c12e345f8153562a1833a8396a47"
)
EXPECTED_BYTES = 459467
ENTRY_FILENAME = "entry.png"
ASSET_FILENAME = "kitten.png"
DEFAULT_OUTPUT_DIR = "/output"
CHUNK_SIZE = 65536


def resolve_paths() -> tuple[Path, Path]:
    """Return (source asset path, destination path) for this run."""
    repo_dir = Path(__file__).resolve().parent
    output_dir = Path(os.environ.get("KITTEN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))
    return repo_dir / ASSET_FILENAME, output_dir / ENTRY_FILENAME


def empty_directory(directory: Path) -> None:
    """Remove everything inside ``directory``, keeping the directory."""
    directory.mkdir(parents=True, exist_ok=True)
    for entry in directory.iterdir():
        if entry.is_dir() and not entry.is_symlink():
            shutil.rmtree(entry)
        else:
            entry.unlink()


def place_asset(source: Path, destination: Path) -> None:
    """Copy the kitten asset to ``destination`` with mode 0644."""
    empty_directory(destination.parent)
    shutil.copyfile(source, destination)
    os.chmod(destination, 0o644)


def fingerprint(path: Path) -> tuple[str, int]:
    """Return (sha256 hex digest, byte size) of the file at ``path``."""
    hasher = hashlib.sha256()
    total = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            hasher.update(chunk)
            total += len(chunk)
    return hasher.hexdigest(), total


def report_problems(problems: list[str]) -> None:
    """Print collected verification problems and abort with exit code 1."""
    if problems:
        print("ERROR: " + "; ".join(problems), file=sys.stderr)
        raise SystemExit(1)


def check_output(path: Path) -> tuple[str, int]:
    """Verify the written file; abort via report_problems on failure."""
    digest, size = fingerprint(path)
    problems = [
        f"sha256 mismatch: {digest}" if digest != EXPECTED_DIGEST else "",
        f"size mismatch: {size} != {EXPECTED_BYTES}" if size != EXPECTED_BYTES else "",
    ]
    report_problems([p for p in problems if p])
    return digest, size


def run() -> int:
    source, destination = resolve_paths()
    place_asset(source, destination)
    digest, size = check_output(destination)
    print(f"Wrote {destination} ({size} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
