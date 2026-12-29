"""Build the stage editor as its own Windows executable."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys


# {
#   Responsibility: [build_stage_editor: Build the stage editor as a separate Windows executable.]
#   Action: [1: Build the stage editor as a separate Windows executable.]
#   Param: [project_root: Repository root containing the standalone stage-editor source and build configuration.]
#   Return: [Path]
# }
def build_stage_editor(project_root: Path) -> Path:
    root = project_root.resolve()
    if sys.platform != "win32":
        raise RuntimeError("The standalone stage editor build is supported on Windows.")

    # Keep every PyInstaller output inside tools/stage_editor. The game build
    # uses the repository-level build/ and dist/ directories independently.
    tool_dir = root / "tools" / "stage_editor"
    entry = tool_dir / "stage_editor.py"
    if not entry.is_file():
        raise FileNotFoundError(f"stage editor source not found: {entry}")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onefile",
            "--windowed",
            "--name",
            "BreakoutForgeStageEditor",
            "--collect-all",
            "PIL",
            "--distpath",
            str(tool_dir / "dist"),
            "--workpath",
            str(tool_dir / "build"),
            "--specpath",
            str(tool_dir),
            str(entry),
        ],
        cwd=root,
        check=True,
    )
    return tool_dir / "dist" / "BreakoutForgeStageEditor.exe"


# {
#   Responsibility: [main: Parse command-line arguments and invoke the requested build or release check.]
#   Action: [1: Parse command-line arguments and invoke the requested build or release check.]
#   Param: [[]]
#   Return: [int]
# }
def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Build the separate stage editor executable.")
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    output = build_stage_editor(args.project_root)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
