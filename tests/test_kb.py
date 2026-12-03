"""training.kb must produce exactly the chunks the app retrieves."""

import importlib.util
import sys
import types
from unittest import mock

import pytest

from training.config import APP_REPO_DIR, KNOWLEDGE_BASE_DIR
from training.kb import KnowledgeBase, split_markdown


def _load_app_module(name: str):
    path = APP_REPO_DIR / "app" / "rag" / f"{name}.py"
    if not path.exists():
        pytest.skip(f"app repo not found at {path}")
    spec = importlib.util.spec_from_file_location(f"app_{name}", path)
    module = importlib.util.module_from_spec(spec)
    # splitter.py uses langchain's Document only as a type annotation (since the
    # 2026-12-03 merge it imports it). This env has no langchain, so stub it.
    module.Document = object
    stub = types.ModuleType("langchain_core.documents")
    stub.Document = object
    with mock.patch.dict(sys.modules, {"langchain_core": types.ModuleType("langchain_core"),
                                       "langchain_core.documents": stub}):
        spec.loader.exec_module(module)
    return module


def test_chunks_match_app_splitter():
    loader, splitter = _load_app_module("loader"), _load_app_module("splitter")
    app_chunks = splitter.split_documents(loader.load_markdown_documents(KNOWLEDGE_BASE_DIR))
    ours = KnowledgeBase().chunks
    assert [(c["metadata"]["filename"], c["metadata"].get("section"), c["content"]) for c in app_chunks] == [
        (c.filename, c.section, c.content) for c in ours
    ]


def test_render_context_uses_app_layout():
    kb = KnowledgeBase()
    ref = kb.refs()[0]
    rendered = kb.render_context([ref])
    assert rendered.startswith(f"[source: {ref.split('#')[0]}]\n## ")


def test_unknown_ref_raises():
    with pytest.raises(KeyError):
        KnowledgeBase().resolve("nope.md#Nothing")


def test_long_section_is_split_with_overlap():
    body = "## Big\n" + "x" * 2000
    chunks = split_markdown("f.md", body)
    assert len(chunks) == 3 and all(c.section == "Big" for c in chunks)
    assert chunks[0].content[-100:] == chunks[1].content[:100]
