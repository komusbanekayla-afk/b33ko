"""Chunking: long-input map-reduce, multipart reassembly, ASCII splitting."""
import math

LONG_CHUNK = 2000
CHUNK = LONG_CHUNK  # compat alias
ASCII_CHUNK = 4000
TELEGRAM_MAX = 4096


def chunk_text(text, size=LONG_CHUNK):
    text = text or ""
    return [text[i:i + size] for i in range(0, max(len(text), 1), size)] or [""]


def map_reduce(text, map_one, reduce_many=None, size=LONG_CHUNK):
    """Recursive map-reduce over ~2000-char chunks with cut disclosure."""
    chunks = chunk_text(text, size)
    if len(chunks) == 1:
        return {"summary": text, "chunks": 1, "chars_in": len(text),
                "cut": "none: input fit in one chunk"}
    parts = [map_one(c) for c in chunks]
    merged = "\n".join(parts)
    while len(merged) > size:
        merged = "\n".join(map_one(c) for c in chunk_text(merged, size))
    if reduce_many:
        merged = reduce_many(merged)
    return {"summary": merged, "chunks": len(chunks), "chars_in": len(text),
            "cut": f"compressed {len(text)} chars in {len(chunks)} chunks; detail reduced"}


def split_ascii(text, size=ASCII_CHUNK):
    """Split plain ASCII replies into <=size chunks."""
    return chunk_text(text or "", size)


def multipart_label(i, n):
    return f"(part {i + 1}/{n}) "


def needs_file(chunks):
    """Send a file when more than three message chunks are needed."""
    return len(chunks) > 3


def reassemble(parts):
    """Reassemble buffered multipart pieces; never silently truncate."""
    parts = parts or []
    body = "".join(parts)
    return {"text": body, "parts": len(parts), "chars": len(body),
            "cut": "none" if parts else "empty input"}
