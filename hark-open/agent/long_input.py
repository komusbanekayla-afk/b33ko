"""Long-input helpers (delegates to agent.chunking; kept for compatibility)."""
from .chunking import CHUNK, chunk_text, map_reduce  # noqa: F401
from .chunking import map_reduce as summarize_long  # noqa: F401
