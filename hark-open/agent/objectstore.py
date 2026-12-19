"""Large payloads + KV buffers. Local driver real; R2/S3/EFS honest about config.
Env: HARK_OBJECT_STORE (local dir), HARK_R2_*, HARK_S3_*, HARK_EFS_PATH,
HARK_KV_BACKEND (local|postgres), HARK_POSTGRES_DSN (for KV)."""
import os
from pathlib import Path

LOCAL_LIMIT = 50 * 1024 * 1024


def _root():
    root = Path(os.getenv("HARK_OBJECT_STORE", "./data/objects")).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _gate():
    if not os.getenv("HARK_OBJECT_STORE") and os.getenv("HARK_ENABLE_OBJECT_STORE") != "1":
        return "DISABLED: object store is flag-gated (HARK_ENABLE_OBJECT_STORE=1)."
    return None


def backend_status():
    """Report actual limits and unavailable integrations honestly (no secrets)."""
    return {
        "local": {"available": True, "limit_bytes": LOCAL_LIMIT},
        "efs": {"available": bool(os.getenv("HARK_EFS_PATH")),
                "path_set": bool(os.getenv("HARK_EFS_PATH"))},
        "r2": {"available": bool(os.getenv("HARK_R2_ENDPOINT") and os.getenv("HARK_R2_KEY")),
               "reason": "ok" if (os.getenv("HARK_R2_ENDPOINT") and os.getenv("HARK_R2_KEY"))
               else "unavailable: HARK_R2_ENDPOINT/HARK_R2_KEY not configured"},
        "s3": {"available": bool(os.getenv("HARK_S3_BUCKET") and os.getenv("HARK_S3_KEY")),
               "reason": "ok" if (os.getenv("HARK_S3_BUCKET") and os.getenv("HARK_S3_KEY"))
               else "unavailable: HARK_S3_BUCKET/HARK_S3_KEY not configured"},
        "kv": kv_status(),
    }


def put(name, data: bytes, backend="local"):
    g = _gate()
    if g:
        return g
    if ".." in name or "/" in name:
        raise ValueError("bad object name")
    if len(data) > LOCAL_LIMIT:
        raise ValueError("object over 50 MB")
    if backend == "local":
        (_root() / name).write_bytes(data)
        return f"stored {name} ({len(data)} bytes, local)"
    if backend == "efs":
        base = os.getenv("HARK_EFS_PATH", "")
        if not base:
            return "unavailable: HARK_EFS_PATH not configured."
        p = (Path(base) / name).resolve()
        if Path(base).resolve() not in p.parents:
            raise ValueError("EFS path escape")
        p.write_bytes(data)
        return f"stored {name} ({len(data)} bytes, efs)"
    if backend in ("r2", "s3"):
        st = backend_status()[backend]
        if not st["available"]:
            return "unavailable: " + st["reason"]
        return f"unavailable: {backend} driver not implemented in this build (credentials present)."
    raise ValueError("unknown backend")


def get(name, backend="local"):
    if ".." in name or "/" in name:
        raise ValueError("bad object name")
    if backend == "local":
        return (_root() / name).read_bytes()
    if backend == "efs":
        base = os.getenv("HARK_EFS_PATH", "")
        if not base:
            raise ValueError("unavailable: HARK_EFS_PATH not configured.")
        return ((Path(base) / name).resolve()).read_bytes()
    raise ValueError(f"unavailable: {backend} get not implemented in this build.")


def kv_status():
    backend = os.getenv("HARK_KV_BACKEND", "local")
    if backend == "postgres":
        if os.getenv("HARK_POSTGRES_DSN"):
            return {"backend": "postgres", "available": False,
                    "reason": "driver not implemented in this build (DSN present)"}
        return {"backend": "postgres", "available": False,
                "reason": "unavailable: HARK_POSTGRES_DSN not configured"}
    if backend == "do":
        return {"backend": "do", "available": False,
                "reason": "unavailable: Durable Objects live in the Worker, not here"}
    return {"backend": "local", "available": True, "limit_bytes": LOCAL_LIMIT}


class KVBuffer:
    """Small KV for buffers/long state. Local file driver; others report honestly."""

    def __init__(self, namespace="kv"):
        self.ns = namespace
        d = _root() / namespace
        d.mkdir(parents=True, exist_ok=True)
        self.dir = d

    def set(self, key, value: bytes):
        if ".." in key or "/" in key:
            raise ValueError("bad kv key")
        (self.dir / key).write_bytes(value[:1024 * 1024])

    def get(self, key):
        p = self.dir / key
        return p.read_bytes() if p.exists() else None
