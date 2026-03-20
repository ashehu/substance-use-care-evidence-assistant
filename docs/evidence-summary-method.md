# Structured Summary Method

This prototype now uses a structured-summary layer rather than fully hardcoded scenario answers.

## What these summaries are

- Concise, hand-curated summaries of official sources already selected for the POC
- Designed for first-pass retrieval and answer assembly
- Focused on high-yield clinical actions, language choices, harm reduction, and escalation

## What these summaries are not

- They are not section-level extractions of full documents
- They are not patient-specific decision support
- They are not substitutes for local protocols, toxicology support, or emergency workflows

## Why this step matters

This lets the clinician-facing app move from static demo cards to:

1. Source selection based on the user’s question
2. Transparent linking back to official sources
3. A clearer bridge toward a later chunked RAG implementation

## Recommended next upgrade after this

Replace structured summaries with section-level document chunks and citation-level retrieval for each answer section.
