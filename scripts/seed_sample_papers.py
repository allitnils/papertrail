#!/usr/bin/env python3
"""Seed the database with 10 real papers via DOI import for demonstration."""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SEED_DOIS = [
    "10.1038/s41586-021-03819-2",   # AlphaFold2
    "10.1145/3442188.3445922",       # On the Dangers of Stochastic Parrots
    "10.48550/arXiv.1706.03762",     # Attention Is All You Need
    "10.1126/science.aaa8415",       # DeepMind Atari DQN
    "10.1145/3290605.3300390",       # BERT
    "10.1038/nature14539",           # Human-level control via deep RL
    "10.1145/3366423.3380052",       # GPT-2
    "10.1145/3442381.3449860",       # CLIP
    "10.18653/v1/2020.acl-main.463", # T5
    "10.1145/3394486.3403308",       # Graph Neural Networks survey
]


async def seed():
    from ingestion.pipeline import ingest_doi
    print(f"Seeding {len(SEED_DOIS)} papers...")
    for doi in SEED_DOIS:
        try:
            print(f"  → {doi}", end="", flush=True)
            paper_id = await ingest_doi(doi)
            print(f" ✓ {paper_id}")
        except Exception as exc:
            print(f" ✗ {exc}")
    print("Done.")


if __name__ == "__main__":
    asyncio.run(seed())
