"""Command-line interface for bakcheck."""

import argparse
import json
import sys
from pathlib import Path

from bakcheck.scanner import ScanResult, compare_directories
from bakcheck.report import format_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bakcheck",
        description="Backup Integrity Verifier -- compare source and backup directories",
    )
    sub = parser.add_subparsers(dest="command")

    verify = sub.add_parser("verify", help="Compare source and backup directories")
    verify.add_argument("source", type=Path, help="Source directory path")
    verify.add_argument("backup", type=Path, help="Backup directory path")
    verify.add_argument(
        "--spot-check",
        type=int,
        default=None,
        metavar="N",
        help="Randomly sample N files for SHA256 verification",
    )
    verify.add_argument(
        "--full-hash",
        action="store_true",
        help="Hash ALL files (slow for large directories)",
    )
    verify.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )
    verify.add_argument(
        "--output",
        type=Path,
        default=None,
        metavar="FILE",
        help="Write report to file instead of stdout",
    )

    sub.add_parser("version", help="Show version")
    return parser


def cmd_verify(args: argparse.Namespace) -> int:
    source = args.source.resolve()
    backup = args.backup.resolve()

    if not source.is_dir():
        print(f"Error: source directory not found: {source}", file=sys.stderr)
        return 1
    if not backup.is_dir():
        print(f"Error: backup directory not found: {backup}", file=sys.stderr)
        return 1

    hash_mode = "full" if args.full_hash else ("spot" if args.spot_check else "none")

    result = compare_directories(
        source=source,
        backup=backup,
        hash_mode=hash_mode,
        spot_count=args.spot_check,
    )

    report = format_report(result, fmt=args.format)

    if args.output:
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(report)

    return 1 if result.has_issues() else 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "verify":
        return cmd_verify(args)
    elif args.command == "version":
        from bakcheck import __version__
        print(f"bakcheck {__version__}")
        return 0
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
