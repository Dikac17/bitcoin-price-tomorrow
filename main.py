#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason.

Writes one Bitcoin price call plus one sentence of reasoning to
/output/entry.txt: the Binance BTC/USDT daily close at 00:00 UTC on
7 Dec 2026, called at $42,000.

The call was fixed at build time from live Binance US data (06:08 WIB,
6 Dec 2026): BTC/USD $42,946, 24h high $46,090, 24h low $40,806. After
the 4 Dec crash to $41,501, every bounce was sold and hourly closes
kept printing lower highs, so the Dec 6 daily close is expected to
grind back to the $42,000 shelf where buyers first stepped in.

Deterministic, stdlib-only, no network access: the program only writes
the fixed call text, so every run produces byte-identical output.
"""

import hashlib
import os
import re
import sys

CALL = (
    "$42,000 \u2014 after the Dec 4 crash to $41,501, every bounce was sold "
    "and hourly closes kept printing lower highs, so the Dec 6 daily "
    "close grinds back to the $42,000 shelf where buyers first stepped in."
)


CALL_PRICE = "$42,000"
HISTORICAL_LEVEL = "$41,501"


def validate(text: str) -> str | None:
    """Return an error message if the call text is invalid, else None."""
    if not 1 <= len(text) <= 280:
        return f"entry text is {len(text)} chars, outside 1-280"
    if not text.strip():
        return "entry text is whitespace only"
    # Only non-ASCII character allowed is the em dash used in the call.
    stray = sorted({ch for ch in text if ord(ch) > 127 and ch != "\u2014"})
    if stray:
        return f"unexpected non-ASCII characters: {[hex(ord(c)) for c in stray]}"
    # The call price must appear exactly twice (headline + shelf), and the
    # historical crash level exactly once; any other $-price is rejected.
    prices = re.findall(r"\$[0-9]+(?:,[0-9]+)*", text)
    if prices.count(CALL_PRICE) != 2:
        return f"call price {CALL_PRICE} must appear exactly twice, found {prices.count(CALL_PRICE)}"
    if prices.count(HISTORICAL_LEVEL) != 1:
        return f"historical level {HISTORICAL_LEVEL} must appear exactly once, found {prices.count(HISTORICAL_LEVEL)}"
    if len(prices) != 3:
        return f"expected exactly 3 $-prices (2 call + 1 historical), found {prices}"
    return None


def main(argv: list[str] | None = None) -> int:
    text = CALL

    if error := validate(text):
        print(error, file=sys.stderr)
        return 1

    # Output dir: optional positional argv[1], else env OUTPUT_DIR, else /output.
    args = list(sys.argv[1:] if argv is None else argv)
    out_dir = args[0] if args else os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = text.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)

    # Read-back verification: the file must byte-match the intended text.
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if on_disk != data:
        print(
            f"read-back mismatch: wrote {len(data)} bytes, file holds "
            f"{len(on_disk)} bytes",
            file=sys.stderr,
        )
        return 1

    digest = hashlib.sha256(on_disk).hexdigest()
    print(f"wrote {len(text)} chars to {path}")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
