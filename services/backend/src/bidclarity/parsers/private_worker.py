"""One-document local parser child. No credentials or network services are used."""

import importlib
import json
import os
import struct
import sys

from bidclarity.parsers.private_limits import MAX_FILE, PARSER_MEMORY_BYTES


def _limits() -> None:
    if os.name == "nt":
        from bidclarity.parsers.windows_job import install_memory_limit

        install_memory_limit()
        return
    if os.name != "posix":
        return
    resource = importlib.import_module("resource")

    # A hard per-process address-space cap is available on Unix.
    resource.setrlimit(resource.RLIMIT_AS, (PARSER_MEMORY_BYTES, PARSER_MEMORY_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (8, 8))


def main() -> None:
    _limits()
    from bidclarity.parsers.private_pack import extract_private

    raw = sys.stdin.buffer.read(MAX_FILE + 1027)
    if len(raw) < 3 or len(raw) > MAX_FILE + 1026:
        raise ValueError("Invalid parser input")
    name_size = struct.unpack(">H", raw[:2])[0]
    if not (1 <= name_size <= 1024) or len(raw) <= 2 + name_size:
        raise ValueError("Invalid parser name")
    name = raw[2 : 2 + name_size].decode("utf-8")
    data = raw[2 + name_size :]
    text, status, unprocessed = extract_private(name, data)
    sys.stdout.buffer.write(
        json.dumps(
            {"text": text, "status": status, "unprocessed": unprocessed}, ensure_ascii=False
        ).encode()
    )


if __name__ == "__main__":
    main()
