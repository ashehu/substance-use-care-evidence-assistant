# Chunk Retrieval Method

This prototype now retrieves and assembles answers from evidence chunks rather than matching only at the whole-source level.

## What changed

- The app now uses [`evidence_chunks.json`](/Users/as5547/Desktop/Curated%20AI-Assisted%20Clinical%20Evidence%20Translation%20Tool%20%20/data/evidence_chunks.json) as its retrieval layer.
- Each chunk represents a specific section of a curated source summary:
  - clinical summary
  - what to do now
  - suggested language
  - harm reduction and safety
  - escalate now if
- The UI now shows matched chunks grouped under each official source.

## Why this is better than whole-source retrieval

Whole-source retrieval made answers feel broad and less transparent. Chunk-level retrieval improves the POC by:

1. Making answer sections more focused
2. Reducing irrelevant source spillover
3. Showing which parts of a source supported which part of the answer
4. Creating a cleaner bridge to full passage-level RAG later

## Current limitation

These are still first-pass curated chunks derived from structured source summaries, not yet direct passage chunks extracted from full documents.

## Recommended next upgrade

Move from summary-derived chunks to passage-level chunks from the underlying official documents, keeping:

- source title
- publication date
- organization
- section heading
- chunk text
- topic tags
- setting tags
