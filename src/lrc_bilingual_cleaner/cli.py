"""Command-line interface: ``lrc-clean``.

Examples::

    lrc-clean song.lrc                  # writes song.cleaned.lrc
    lrc-clean --in-place *.lrc          # rewrite files in place
    lrc-clean -o out/ a.lrc b.lrc       # write cleaned copies into out/
    cat song.lrc | lrc-clean -          # stdin -> stdout
    lrc-clean --check song.lrc          # exit 1 if anything would change
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import clean_text

def decode(data: bytes) -> str:
    """Decode .lrc bytes, tolerating UTF-8/UTF-16/GBK/Big5 sources.

    UTF-16 is only trusted with a BOM or the tell-tale NUL bytes of ASCII
    timestamps -- otherwise GBK text would happily "decode" as UTF-16
    gibberish instead of failing.
    """
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    if b"\x00" in data:
        for encoding in ("utf-16-le", "utf-16-be"):
            try:
                text = data.decode(encoding)
            except UnicodeDecodeError:
                continue
            if "\x00" not in text:
                return text
    for encoding in ("utf-8-sig", "gb18030", "big5"):
        try:
            return data.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", errors="replace")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lrc-clean",
        description=(
            "Strip timestamps from Chinese translation lines in bilingual "
            ".lrc files, leaving original-language and credit lines intact."
        ),
    )
    parser.add_argument("files", nargs="+", help=".lrc files, or - for stdin")
    parser.add_argument(
        "-i", "--in-place", action="store_true", help="rewrite files in place"
    )
    parser.add_argument(
        "-o", "--output-dir", type=Path, help="write cleaned copies to this directory"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="write nothing; exit 1 if any file would change",
    )
    parser.add_argument(
        "--strip-credits",
        action="store_true",
        help="also strip timestamps from credit lines (作词/作曲/...)",
    )
    parser.add_argument(
        "-q", "--quiet", action="store_true", help="suppress per-file summary"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.in_place and args.output_dir:
        print("error: --in-place and --output-dir cannot be combined", file=sys.stderr)
        return 2

    would_change = False
    for name in args.files:
        if name == "-":
            result = clean_text(
                decode(sys.stdin.buffer.read()), strip_credits=args.strip_credits
            )
            would_change |= result.stripped_lines > 0
            if not args.check:
                sys.stdout.write(result.text)
            continue

        path = Path(name)
        try:
            raw = path.read_bytes()
        except OSError as exc:
            print(f"error: cannot read {path}: {exc}", file=sys.stderr)
            return 2

        result = clean_text(decode(raw), strip_credits=args.strip_credits)
        would_change |= result.stripped_lines > 0

        if not args.quiet:
            print(
                f"{path}: {result.stripped_lines}/{result.total_lines} "
                "translation lines cleaned",
                file=sys.stderr,
            )
        if args.check:
            continue

        if args.in_place:
            target = path
        elif args.output_dir:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            target = args.output_dir / path.name
        else:
            target = path.with_name(f"{path.stem}.cleaned{path.suffix}")

        target.write_text(result.text, encoding="utf-8", newline="")

    if args.check and would_change:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
