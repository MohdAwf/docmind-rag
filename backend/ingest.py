from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass
class Chunk:
    chunk_id: str
    filename: str
    page: int
    text: str


def parse_pdf(path: Path) -> list[tuple[int, str]]:
    reader = PdfReader(str(path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        pages.append((i, (page.extract_text() or "").strip()))
    return pages


def chunk_pages(filename: str, pages: list[tuple[int, str]], size: int = 800, overlap: int = 150) -> list[Chunk]:
    chunks: list[Chunk] = []
    idx = 0
    for page, text in pages:
        if not text:
            continue
        start = 0
        while start < len(text):
            end = min(len(text), start + size)
            piece = text[start:end].strip()
            if piece:
                chunks.append(Chunk(f"{filename}-p{page}-{idx}", filename, page, piece))
                idx += 1
            if end == len(text):
                break
            start = max(0, end - overlap)
    return chunks


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]{2,}", text.lower())
