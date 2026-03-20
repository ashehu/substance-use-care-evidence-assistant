# Curated AI-Assisted Clinical Evidence Translation Tool

This workspace is a starter package for a point-of-care evidence translation POC focused on practicing clinicians who need fast, usable guidance in substance use care, overdose prevention, harm reduction, co-occurring mental health conditions, and non-stigmatizing communication.

## What is here

- `docs/poc-roadmap.md`: recommended MVP scope, build sequence, guardrails, and evaluation plan
- `data/initial_corpus_manifest.csv`: initial batch of source material for the curated corpus
- `data/clinical_scenarios.csv`: starter clinical scenarios for prompting, testing, and usability work
- `app/streamlit_app.py`: clinician-facing prototype with question-driven retrieval over structured source summaries
- `data/structured_source_summaries.json`: first pass of structured evidence summaries used for retrieval and answer assembly
- `data/evidence_chunks.json`: chunk-level evidence layer used by the current retrieval flow
- `docs/clinician-ux-principles.md`: UX rules for keeping the interface aligned with practicing clinician workflows
- `docs/chunk-retrieval-method.md`: notes on the current chunk-based evidence architecture and next upgrade path
- `requirements.txt`: minimal dependencies for the browser app

## Recommended Wave 1 scope

Keep the first POC intentionally narrow:

1. Opioid use disorder treatment and buprenorphine initiation
2. Overdose prevention and naloxone
3. Harm reduction and syringe services
4. Emerging drug supply issues such as xylazine and stimulant co-use
5. Co-occurring mental health and substance use
6. Non-stigmatizing, culturally responsive clinician communication

## Why this scope works for a POC

- It matches high-frequency frontline questions in primary care, hospital, ED, and behavioral health settings.
- It is clinically important but still bounded enough for a curated corpus.
- It supports your T3/T4 framing because the core problem is translation of evidence into workflow-ready guidance.
- It creates a clean evaluation target: source-grounded, evidence-concordant, non-stigmatizing responses to common scenarios.

## Suggested next build move

Use the corpus manifest and scenarios to create:

1. Structured source summaries for each Wave 1A document
2. Section-level chunking with metadata filters
3. A citation-first answer template that abstains when the question falls outside the corpus or enters policy-sensitive territory

## Clinician-facing UI intent

The default app experience should prioritize what a practicing clinician needs in the moment:

1. A short question box
2. Quick-start common scenarios
3. Practical next steps
4. Safety and harm reduction reminders
5. Visible supporting sources only after the guidance is shown

The corpus, metadata, and research-plan views should support the product team in the background, but they should not dominate the default clinician experience.

## Current retrieval layer

The current app now assembles answers from chunked evidence units derived from structured summaries of official sources. This is a bridge step between:

1. Static demo scenarios
2. A later passage-level RAG pipeline with granular citations

That means the current prototype is more realistic and more transparent than whole-source matching, but it is still not the final evidence engine.

## Run the browser app

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## OpenShift deployment

Deployment assets for `rts-genai-rag-apps-dev` are in [openshift/README.md](/Users/as5547/Desktop/Curated%20AI-Assisted%20Clinical%20Evidence%20Translation%20Tool%20%20/openshift/README.md), with a one-command deploy script at [deploy.sh](/Users/as5547/Desktop/Curated%20AI-Assisted%20Clinical%20Evidence%20Translation%20Tool%20%20/deploy.sh).

Team operations notes are in [openshift-runbook.md](/Users/as5547/Desktop/Curated%20AI-Assisted%20Clinical%20Evidence%20Translation%20Tool%20%20/docs/openshift-runbook.md).

## Streamlit Community Cloud

This project is now also prepared for Streamlit Community Cloud.

Recommended deployment settings:

1. Repository root contains `requirements.txt`
2. Entrypoint file: `streamlit_app.py`
3. Python version: `3.11` in Streamlit Community Cloud Advanced settings

Notes:

- Community Cloud initializes apps from the root of the repository, even when app code lives in subdirectories. Using the root-level [streamlit_app.py](/Users/as5547/Desktop/Curated%20AI-Assisted%20Clinical%20Evidence%20Translation%20Tool%20%20/streamlit_app.py) keeps the entrypoint simple.
- Python dependencies should be placed in the repo root or next to the entrypoint file. Source: [Streamlit app dependencies docs](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
- When deploying, choose the repository, branch, and entrypoint file path in the Community Cloud UI. Source: [Streamlit deploy docs](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
