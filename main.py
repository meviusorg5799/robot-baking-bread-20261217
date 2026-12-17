# SPDX-License-Identifier: MIT
"""Copy the bundled entry.png to the make.fun output directory."""
import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from the IHDR chunk that must follow the signature."""
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    return struct.unpack(">II", data[16:24])


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"error: entry.png not found next to main.py: {source}", file=sys.stderr)
        return 1
    data = source.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        print("error: entry.png is not a valid PNG file", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"error: entry.png is {len(data)} bytes, over the 1 MiB limit", file=sys.stderr)
        return 1
    try:
        dimensions = png_dimensions(data)
    except ValueError as exc:
        print(f"error: entry.png is malformed: {exc}", file=sys.stderr)
        return 1
    if dimensions != EXPECTED_SIZE:
        print(
            f"error: entry.png is {dimensions[0]}x{dimensions[1]}, "
            f"expected {EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}",
            file=sys.stderr,
        )
        return 1
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    # Write atomically so a partial file is never left behind on failure.
    temporary = output_dir / ".entry.png.tmp"
    temporary.write_bytes(data)
    os.replace(temporary, destination)
    if destination.read_bytes() != data:
        print("error: written entry.png does not match the bundled image", file=sys.stderr)
        return 1
    print(f"wrote {destination} ({len(data)} bytes, {dimensions[0]}x{dimensions[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
