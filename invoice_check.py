"""Offline, single-rate invoice preview checks. No network or file writes."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def units(value):
    """Parse a nonnegative decimal string as hundredths, without floats."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,14}(?:\.[0-9]{1,2})?", value):
        raise ValueError("expected unsigned decimal with up to two fractional digits")
    whole, _, fraction = value.partition(".")
    return int(whole) * 100 + int(fraction.ljust(2, "0"))


def decimal_text(n):
    return f"{n // 100}.{n % 100:02d}"


def preview(gross, rate, version, file=None):
    total, bp = units(gross), units(rate)
    if total == 0 or bp > 10000 or type(version) is not int or version < 1:
        raise ValueError("expected gross > 0, rate 0..100 and positive integer version")
    divisor = 10000 + bp
    net = (total * 10000 + divisor // 2) // divisor
    data = dict(gross=decimal_text(total), rate_percent=decimal_text(bp),
                net=decimal_text(net), tax=decimal_text(total - net), version=version)
    if file is not None:
        with Path(file).open("rb") as stream:
            data["file_sha256"] = hashlib.file_digest(stream, "sha256").hexdigest()
    payload = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    data["fingerprint"] = hashlib.sha256(payload).hexdigest()
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gross", help="tax-inclusive amount")
    parser.add_argument("rate", help="percentage, e.g. 5 for 5%%")
    parser.add_argument("version", type=int, help="material revision, starting at 1")
    parser.add_argument("--file", type=Path, help="optional preview file to bind")
    parser.add_argument("--expect", help="previously recorded fingerprint")
    args = parser.parse_args()
    try:
        result = preview(args.gross, args.rate, args.version, args.file)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.expect is not None:
        if not re.fullmatch("[0-9a-f]{64}", args.expect):
            parser.error("expected a lowercase SHA-256 fingerprint")
        result["matches"] = result["fingerprint"] == args.expect
    print(json.dumps(result, indent=2))
    return 1 if result.get("matches") is False else 0


if __name__ == "__main__":
    raise SystemExit(main())
