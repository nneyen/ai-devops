"""Bound scanning and discard overlong lines without parsing fragments."""


def collect(stream, limit=2_000_000, width=8192):
    remaining = limit
    while remaining > 0:
        chunk = stream.readline(min(width + 1, remaining + 1))
        if not chunk or len(chunk) > remaining:
            return
        remaining -= len(chunk)
        if len(chunk) <= width:
            yield chunk
            continue
        while not chunk.endswith("\n") and remaining:
            chunk = stream.readline(min(width, remaining))
            if not chunk:
                return
            remaining -= len(chunk)
