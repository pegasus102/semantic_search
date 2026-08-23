# app/ingestion/chunker.py
from dataclasses import dataclass
from typing import List
import re


@dataclass
class Chunk:
    text: str
    chunk_index: int
    source_file: str
    char_start: int
    char_end: int


def clean_markdown(text: str) -> str:
    """Strip markdown syntax noise that doesn't help embedding quality."""
    text = re.sub(r"```[\s\S]*?```", "", text)   # drop code blocks
    text = re.sub(r"#+\s*", "", text)              # drop heading hashes
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)  # unwrap links
    text = re.sub(r"[*_`>]", "", text)              # strip emphasis/quote chars
    text = re.sub(r"\n{2,}", "\n", text).strip()
    return text


def chunk_text(
    text: str,
    source_file: str,
    chunk_size: int,
    chunk_overlap: int,
) -> List[Chunk]:
    cleaned = clean_markdown(text)
    chunks: List[Chunk] = []

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    start = 0
    idx = 0
    text_len = len(cleaned)

    while start < text_len:
        end = min(start + chunk_size, text_len)

        # Snap to sentence boundary
        if end < text_len:
            last_break = cleaned.rfind(". ", start, end)
            if last_break != -1 and last_break > start:
                end = last_break + 1

        chunk_str = cleaned[start:end].strip()
        if chunk_str:
            chunks.append(
                Chunk(
                    text=chunk_str,
                    chunk_index=idx,
                    source_file=source_file,
                    char_start=start,
                    char_end=end,
                )
            )
            idx += 1

        # THE FIX: Guarantee we always move forward, preventing infinite loops!
        start = max(start + 1, end - chunk_overlap)

    return chunks