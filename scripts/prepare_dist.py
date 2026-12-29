"""Prepare editable external data beside a PyInstaller onedir executable."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil


EXTERNAL_DIRS = ("config", "assets", "stages", "mods", "third_party_licenses")
TOP_LEVEL_FILES = ("README.md", "LICENSE", "THIRD_PARTY_NOTICES.md")


# {
#   Responsibility: [prepare_distribution: Copy required editable data, notices, user guide, and userdata beside the executable.]
#   Action: [1: Copy required editable data, notices, user guide, and userdata beside the executable.]
#   Param: [project_root: Repository root containing files to package. dist_root: Destination directory for the external distribution layout.]
#   Return: [None]
# }
def prepare_distribution(project_root: Path, dist_root: Path) -> None:
    project_root = project_root.resolve()
    dist_root = dist_root.resolve()
    dist_root.mkdir(parents=True, exist_ok=True)

    for name in EXTERNAL_DIRS:
        source = project_root / name
        target = dist_root / name
        if not source.is_dir():
            raise FileNotFoundError(f"required external directory not found: {source}")
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)

    for name in TOP_LEVEL_FILES:
        source = project_root / name
        if not source.is_file():
            raise FileNotFoundError(f"required distribution file not found: {source}")
        shutil.copy2(source, dist_root / name)

    guide_source = project_root / "docs" / "USER_GUIDE.md"
    if not guide_source.is_file():
        raise FileNotFoundError(f"user guide not found: {guide_source}")
    guide_dir = dist_root / "docs"
    guide_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(guide_source, guide_dir / guide_source.name)

    (dist_root / "userdata").mkdir(parents=True, exist_ok=True)


# {
#   Responsibility: [main: Parse command-line arguments and invoke the requested build or release check.]
#   Action: [1: Parse command-line arguments and invoke the requested build or release check.]
#   Param: [[]]
#   Return: [int]
# }
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--dist-root", type=Path, required=True)
    args = parser.parse_args()
    prepare_distribution(args.project_root, args.dist_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
