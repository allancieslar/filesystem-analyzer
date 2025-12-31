import argparse
import hashlib
import json
import os
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


@dataclass
class FileInfo:
    path: str
    size_bytes: int
    extension: str
    sha256: str


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def human_bytes(n: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(n)
    for u in units:
        if size < 1024.0:
            return f"{size:.2f} {u}"
        size /= 1024.0
    return f"{size:.2f} PB"


def get_extension(p: Path) -> str:
    ext = p.suffix.lower().lstrip(".")
    return ext if ext else "(no_ext)"


def analyze_directory(root: Path, include_hashes: bool, skip_hidden: bool) -> Dict:
    files: List[FileInfo] = []
    total_size = 0
    total_files = 0

    for dirpath, dirnames, filenames in os.walk(root):
        # Optionally skip hidden directories
        if skip_hidden:
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            filenames = [f for f in filenames if not f.startswith(".")]

        for name in filenames:
            fpath = Path(dirpath) / name
            try:
                if not fpath.is_file():
                    continue
                size = fpath.stat().st_size
            except (OSError, PermissionError):
                continue

            total_files += 1
            total_size += size

            ext = get_extension(fpath)

            digest = ""
            if include_hashes:
                try:
                    digest = sha256_file(fpath)
                except (OSError, PermissionError):
                    digest = ""

            files.append(
                FileInfo(
                    path=str(fpath.relative_to(root)),
                    size_bytes=size,
                    extension=ext,
                    sha256=digest,
                )
            )

    # Aggregate stats
    by_ext_count = Counter([f.extension for f in files])
    by_ext_size = Counter()
    for f in files:
        by_ext_size[f.extension] += f.size_bytes

    largest_files = sorted(files, key=lambda x: x.size_bytes, reverse=True)[:10]

    # Duplicates by hash (only if hashes enabled)
    duplicates: Dict[str, List[FileInfo]] = {}
    if include_hashes:
        hash_map: Dict[str, List[FileInfo]] = {}
        for f in files:
            if f.sha256:
                hash_map.setdefault(f.sha256, []).append(f)
        duplicates = {h: flist for h, flist in hash_map.items() if len(flist) > 1}

    report = {
        "root": str(root),
        "total_files": total_files,
        "total_size_bytes": total_size,
        "total_size_human": human_bytes(total_size),
        "extensions": {
            "count_by_extension": dict(by_ext_count.most_common()),
            "size_bytes_by_extension": dict(by_ext_size.most_common()),
        },
        "largest_files": [
            {
                "path": f.path,
                "size_bytes": f.size_bytes,
                "size_human": human_bytes(f.size_bytes),
                "extension": f.extension,
            }
            for f in largest_files
        ],
        "duplicates_by_hash": {
            h: [
                {
                    "path": f.path,
                    "size_bytes": f.size_bytes,
                    "size_human": human_bytes(f.size_bytes),
                }
                for f in flist
            ]
            for h, flist in duplicates.items()
        },
    }

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a directory and produce a JSON report.")
    parser.add_argument("--path", required=True, help="Directory path to analyze")
    parser.add_argument("--out", default="out", help="Output directory (default: out)")
    parser.add_argument("--hashes", action="store_true", help="Compute SHA-256 hashes (enables duplicate detection)")
    parser.add_argument("--skip-hidden", action="store_true", help="Skip hidden files and directories (starting with .)")
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Path is not a directory: {root}")

    report = analyze_directory(root, include_hashes=args.hashes, skip_hidden=args.skip_hidden)

    report_path = out_dir / "filesystem_report.json"
    with report_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("Filesystem Analyzer")
    print(f"Analyzed: {report['root']}")
    print(f"Total files: {report['total_files']}")
    print(f"Total size: {report['total_size_human']}")
    print(f"Report written to: {report_path}")


if __name__ == "__main__":
    main()