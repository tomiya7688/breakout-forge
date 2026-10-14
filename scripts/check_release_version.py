"""Verify release tag/version consistency using the package version source of truth."""

from __future__ import annotations

import argparse

from breakout_forge import __version__


# {
#   Responsibility: [verify_release_version: Require a release tag matching the package version.]
#   Action: [1: Require a release tag matching the package version.]
#   Param: [tag: Release tag whose version must match the project version.]
#   Return: [None]
# }
def verify_release_version(tag: str) -> None:
    expected_tag = f"v{__version__}"
    if tag != expected_tag:
        raise ValueError(
            f"release tag/version mismatch: tag={tag!r}, expected={expected_tag!r}"
        )


# {
#   Responsibility: [main: Parse command-line arguments and run this validation check.]
#   Action: [1: Parse command-line arguments and run this validation check.]
#   Param: [[]]
#   Return: [int]
# }
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", required=True)
    args = parser.parse_args()
    verify_release_version(args.tag)
    print(__version__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
