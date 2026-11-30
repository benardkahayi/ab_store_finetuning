"""Read the AB Store knowledge base exactly the way the app retrieves it.

The app (~/ab-store-ai/app/rag/splitter.py) splits each Markdown file at
level-two headings ("## ..."). Training examples reference those chunks as
"filename#section" (context_refs), and the formatter pastes in the CURRENT
chunk text at build time. Updating the knowledge base therefore only needs a
dataset rebuild, never hand-edited numbers inside training answers.

The splitting logic below mirrors the app's split_documents(); the test
tests/test_kb.py fails if the two ever disagree.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from training.config import KNOWLEDGE_BASE_DIR

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100


@dataclass(frozen=True)
class Chunk:
    filename: str
    section: str | None
    content: str

    @property
    def ref(self) -> str:
        return f"{self.filename}#{self.section}" if self.section else self.filename


def _split_text_simple(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
    text = text.strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]
    pieces, start = [], 0
    while start < len(text):
        end = start + chunk_size
        if end >= len(text):
            pieces.append(text[start:])
            break
        pieces.append(text[start:end])
        start = end - chunk_overlap
    return pieces


def split_markdown(filename: str, content: str) -> list[Chunk]:
    chunks = []
    for section in re.split(r"(?m)(?=^##\s+)", content):
        section = section.strip()
        if not section:
            continue
        if section.startswith("## "):
            heading = section.splitlines()[0].replace("## ", "").strip()
            if len(section) <= CHUNK_SIZE * 1.5:
                chunks.append(Chunk(filename, heading, section))
            else:
                chunks.extend(Chunk(filename, heading, p) for p in _split_text_simple(section, CHUNK_SIZE, CHUNK_OVERLAP))
        else:
            preamble = "\n".join(
                line for line in section.splitlines()
                if line.strip() and not re.match(r"^#\s+", line.strip())
            ).strip()
            if preamble:
                chunks.extend(Chunk(filename, None, p) for p in _split_text_simple(preamble, CHUNK_SIZE, CHUNK_OVERLAP))
    return chunks


def load_chunks(kb_dir: Path = KNOWLEDGE_BASE_DIR) -> list[Chunk]:
    if not kb_dir.is_dir():
        raise FileNotFoundError(f"Knowledge base not found: {kb_dir}")
    chunks = []
    # Same file discovery as the app: every non-empty *.md, recursively.
    for path in kb_dir.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        if text.strip():
            chunks.extend(split_markdown(path.name, text))
    return chunks


class KnowledgeBase:
    def __init__(self, kb_dir: Path = KNOWLEDGE_BASE_DIR):
        self.dir = kb_dir
        self.chunks = load_chunks(kb_dir)
        self._by_ref: dict[str, list[Chunk]] = {}
        for chunk in self.chunks:
            self._by_ref.setdefault(chunk.ref, []).append(chunk)
        self.full_text = "\n".join(c.content for c in self.chunks)

    def refs(self) -> list[str]:
        return list(self._by_ref)

    def resolve(self, ref: str) -> list[Chunk]:
        if ref not in self._by_ref:
            raise KeyError(f"Unknown context_ref {ref!r}. Known: {self.refs()}")
        return self._by_ref[ref]

    def render_context(self, refs: list[str]) -> str:
        """Same layout the app uses in format_retrieved_context()."""
        parts = []
        for ref in refs:
            for chunk in self.resolve(ref):
                parts.append(f"[source: {chunk.filename}]\n{chunk.content}")
        return "\n\n".join(parts)
