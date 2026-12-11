"""Hybrid RAG retrieval service (pgvector/embedding cosine + Chinese/English lexical scoring)."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import KnowledgeChunk

KB_DIR = Path(__file__).resolve().parent.parent / "data" / "knowledge_base"


def _tokenize(text: str) -> list[str]:
    """Tokenize mixed Chinese & English text into words and Chinese character bigrams."""
    text = text.lower()
    en_tokens = re.findall(r"[a-z0-9_]+", text)
    zh_seqs = re.findall(r"[\u4e00-\u9fff]+", text)
    zh_tokens: list[str] = []
    for seq in zh_seqs:
        if len(seq) == 1:
            zh_tokens.append(seq)
        else:
            for i in range(len(seq) - 1):
                zh_tokens.append(seq[i : i + 2])
            for ch in seq:
                zh_tokens.append(ch)
    return en_tokens + zh_tokens


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


async def fetch_embedding(text: str) -> list[float] | None:
    """Call OpenAI-compatible /embeddings API if configured; return None otherwise."""
    settings = get_settings()
    if not settings.llm_api_key or not settings.embedding_model:
        return None
    url = settings.llm_base_url.rstrip("/") + "/embeddings"
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={"model": settings.embedding_model, "input": text[:4000]},
            )
            resp.raise_for_status()
            data = resp.json()
            return data["data"][0]["embedding"]
    except Exception:
        return None


def _parse_markdown_chunks(file_path: Path) -> list[dict[str, Any]]:
    """Split a knowledge base Markdown file by level-2 headings (##)."""
    raw = file_path.read_text(encoding="utf-8")
    lines = raw.splitlines()

    doc_title = file_path.stem
    category = "general"
    source = "循证运动科学知识库"

    body_lines: list[str] = []
    for line in lines:
        if line.startswith("# "):
            doc_title = line[2:].strip()
        elif line.startswith("> Category:"):
            category = line.split(":", 1)[1].strip()
        elif line.startswith("> Source:"):
            source = line.split(":", 1)[1].strip()
        else:
            body_lines.append(line)

    body = "\n".join(body_lines).strip()
    sections = re.split(r"\n(?=## )", body)

    chunks: list[dict[str, Any]] = []
    for idx, sec in enumerate(sections):
        sec = sec.strip()
        if not sec:
            continue
        sec_lines = sec.splitlines()
        heading = doc_title
        content = sec
        if sec_lines[0].startswith("## "):
            heading = f"{doc_title} - {sec_lines[0][3:].strip()}"
            content = "\n".join(sec_lines[1:]).strip()
        if not content:
            continue
        keywords = sorted(set(_tokenize(heading + " " + content)))[:80]
        chunks.append(
            {
                "doc_id": f"{file_path.stem}_{idx}",
                "title": heading,
                "category": category,
                "source": source,
                "content": content,
                "keywords": keywords,
            }
        )
    return chunks


def index_knowledge_base_sync(db: Session, force: bool = False) -> int:
    """Index all Markdown files in data/knowledge_base into knowledge_chunks table."""
    existing = db.query(KnowledgeChunk).count()
    if existing > 0 and not force:
        return existing

    if force:
        db.query(KnowledgeChunk).delete()
        db.commit()

    if not KB_DIR.exists():
        return 0

    count = 0
    for md_file in sorted(KB_DIR.glob("*.md")):
        for item in _parse_markdown_chunks(md_file):
            chunk = KnowledgeChunk(
                doc_id=item["doc_id"],
                title=item["title"],
                category=item["category"],
                source=item["source"],
                content=item["content"],
                keywords=item["keywords"],
                embedding=None,
            )
            db.add(chunk)
            count += 1
    db.commit()
    return count


async def retrieve_knowledge(
    db: Session,
    query: str,
    top_k: int = 3,
    category: str | None = None,
) -> list[dict[str, Any]]:
    """Hybrid search over indexed knowledge chunks."""
    q = db.query(KnowledgeChunk)
    if category:
        q = q.filter(KnowledgeChunk.category == category)
    chunks = q.all()
    if not chunks:
        index_knowledge_base_sync(db)
        chunks = db.query(KnowledgeChunk).all()

    query_tokens = _tokenize(query)
    query_token_set = set(query_tokens)
    query_embedding = await fetch_embedding(query)

    scored: list[tuple[float, KnowledgeChunk]] = []
    for chunk in chunks:
        # 1. Lexical overlap score (bigrams weighted higher than unigrams)
        chunk_text = f"{chunk.title} {chunk.content}".lower()
        chunk_tokens = set(_tokenize(chunk_text))
        overlap = query_token_set.intersection(chunk_tokens)
        lex_score = 0.0
        for tok in overlap:
            weight = 2.0 if len(tok) >= 2 else 0.35
            if tok in chunk.title.lower():
                weight *= 1.5
            lex_score += weight
        norm_lex = min(lex_score / max(len(query_token_set) * 1.2, 1.0), 1.0)

        # 2. Vector cosine score (if embeddings exist)
        vec_score = 0.0
        if query_embedding and chunk.embedding:
            vec_score = max(_cosine_similarity(query_embedding, chunk.embedding), 0.0)
            final_score = 0.7 * vec_score + 0.3 * norm_lex
        else:
            final_score = norm_lex

        if final_score > 0.04:
            scored.append((final_score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    for score, ch in scored[:top_k]:
        excerpt = ch.content.replace("\n", " ").strip()
        if len(excerpt) > 160:
            excerpt = excerpt[:160] + "..."
        results.append(
            {
                "id": ch.id,
                "title": ch.title,
                "category": ch.category,
                "source": ch.source,
                "score": round(score, 3),
                "content": ch.content,
                "excerpt": excerpt,
            }
        )
    return results
