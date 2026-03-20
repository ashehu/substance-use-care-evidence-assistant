# POC Roadmap

## POC objective

Build a clinician-facing, source-grounded evidence translation tool that helps non-specialist clinicians answer common substance-use-related care questions quickly, safely, and without stigmatizing language.

For the first proof of concept, the tool should not try to cover all substance use care. It should prove that a bounded, curated corpus can produce better point-of-care answers than usual ad hoc searching.

## What the POC should prove

The POC should show four things:

1. Clinicians can ask realistic frontline questions and get usable answers in less than 2 minutes.
2. Answers are grounded in a known source set and can cite the underlying document and publication date.
3. Answers are more evidence-concordant and less stigmatizing than usual unaided responses.
4. The workflow is acceptable in primary care, hospital, ED, psychiatry, and behavioral health contexts.

## Recommended MVP boundary

### In scope

- Source-grounded answers for high-yield clinician questions
- Citation display with publication date and organization
- Short practical response format:
  - what to do now
  - why it is recommended
  - red flags / escalation
  - harm reduction considerations
  - source links
- Metadata filters by setting, topic, and source type
- Built-in abstention for out-of-scope requests

### Out of scope for the first POC

- State-specific legal advice
- Billing guidance
- EHR write-back
- Autonomous patient-specific treatment plans
- Open-web answering
- Broad coverage of every substance or every special population

## Recommended Wave 1 content boundary

Wave 1 should stay focused on six topic lanes:

1. OUD treatment basics, especially buprenorphine and referral pathways
2. Overdose prevention, naloxone, and post-overdose response
3. Harm reduction, syringe services, safer use counseling, and low-barrier care
4. Xylazine and stimulant-related harms
5. Co-occurring mental health and substance use
6. Non-stigmatizing, culturally responsive communication

Defer alcohol, benzodiazepines, nicotine, cannabis, adolescent workflows, pregnancy-specific pathways, and justice settings to later waves unless one becomes essential for a specific pilot site.

## Priority clinical use cases

These are the best initial scenarios because they are common, safety-relevant, and measurable.

1. Primary care clinician asks how to respond when a patient reports daily fentanyl use and wants help.
2. ED or hospital clinician asks what should happen after a nonfatal overdose besides discharge and a phone number.
3. Clinician asks how to counsel a patient who is not ready for abstinence but wants to reduce overdose risk.
4. Hospital or urgent care clinician asks how to think about xylazine exposure, wounds, and harm reduction.
5. Behavioral health clinician asks how to approach stimulant use disorder with co-occurring anxiety, psychosis, or housing instability.
6. Primary care or pain clinician asks how to talk about possible OUD in a patient already receiving prescribed opioids.
7. Any clinician asks for non-stigmatizing language to discuss substance use, relapse, toxicology, or overdose prevention.
8. Mental health setting asks how to assess and respond when SUD and psychiatric symptoms are both present.

## Product design for the first version

### Clinician-first interface principles

- Default screen should look like a point-of-care assistant, not a research dashboard.
- Put the clinical question box first.
- Show practical next steps before showing the source library.
- Use short answer sections that map to clinical action.
- Keep evidence visible but secondary so the UI supports fast workflow use.
- Hide corpus-management details from default clinician view.

### User flow

1. Clinician selects setting or enters a free-text question.
2. Tool classifies the question into one of the bounded topic lanes.
3. Retrieval is restricted to the curated corpus plus metadata filters.
4. The system generates a short answer only from retrieved evidence.
5. The UI shows:
   - answer
   - supporting sources
   - publication dates
   - confidence / coverage note
   - "out of scope" warning when relevant

### Response shape

Every answer should follow the same pattern:

1. Immediate practical guidance
2. Patient-centered language tips
3. Harm reduction and safety considerations
4. Referral / escalation suggestions
5. Sources used

### Safety rules

- Never answer from general model memory when the question is supposed to be corpus-grounded.
- Show publication date and organization for every cited source.
- Prefer guideline or government guidance over general educational pages when both exist.
- If the corpus does not support an answer, abstain and say what is missing.
- Tag policy-sensitive items separately from clinical guidance.

## Suggested technical architecture

### Phase 1 architecture

- `CSV` manifest for the corpus
- `Markdown` or `JSON` source summaries
- `Streamlit` UI for rapid iteration
- Local metadata filters before any semantic retrieval
- Answer generation only after citation candidates are chosen

### Phase 2 architecture

- Section-level chunking of the curated documents
- Metadata-rich retrieval:
  - topic
  - setting
  - source type
  - publication date
  - volatility
- Citation-first generation prompt
- Evaluation harness using standardized vignettes

### Data model for each source

Each document should eventually have:

- canonical title
- organization
- publication date
- source type
- topic tags
- care setting tags
- volatility level
- one-paragraph summary
- usable sections
- excluded sections
- review cadence

## Corpus curation rules

Use a tiered corpus:

### Tier 1: core sources

- National guidelines
- SAMHSA, CDC, NIDA, ASAM, AAAP
- High-trust practice guidance

### Tier 2: workflow aids

- Toolkits
- pocket guides
- implementation checklists
- clinician communication resources

### Tier 3: update-sensitive references

- emerging drug trend pages
- live surveillance pages
- recent advisories

Use Tier 3 only with explicit date display and a shorter review cycle.

## What to build first

### Sprint 1: curation and evaluation backbone

- Finalize Wave 1 topic boundary
- Approve the initial corpus
- Write short structured summaries for each source
- Create 8 to 12 gold-standard clinician vignettes
- Define answer rubric:
  - evidence concordance
  - non-stigmatizing language
  - workflow usefulness
  - citation quality

### Sprint 2: browseable prototype

- Build a corpus browser
- Add search and metadata filters
- Add scenario explorer
- Add source cards with publication dates and "why it matters"

### Sprint 3: constrained Q and A

- Chunk documents
- Implement retrieval with metadata filters
- Generate short answers with citations only from retrieved chunks
- Add abstention and scope warnings

### Sprint 4: user-centered refinement

- Run think-aloud sessions with frontline clinicians
- Capture confusing answers, missing citations, and workflow friction
- Revise the answer format and topic taxonomy

### Sprint 5: pilot evaluation

- Compare clinician vignette responses with and without the tool
- Measure:
  - time to answer
  - evidence concordance
  - stigma-sensitive language quality
  - trust
  - perceived workflow fit

## Recommended evaluation design

### Primary early metrics

- Median time to useful answer
- Citation coverage rate
- Abstention rate on out-of-scope questions
- Usability score
- Trust rating

### Vignette scoring domains

- Correctness against source material
- Whether MOUD, naloxone, or harm reduction opportunities were missed
- Whether response language is person-first and nonjudgmental
- Whether co-occurring mental health issues are integrated rather than siloed
- Whether referrals and escalation steps are realistic

## Risks to handle early

### Risk 1: scope sprawl

If the team tries to cover all substance use care at once, the corpus will become noisy and evaluation will become vague.

### Risk 2: policy drift

Telehealth rules, state laws, and payer requirements change faster than guidelines. Keep policy-sensitive content tagged and separate.

### Risk 3: unsafe overreach

Do not let the prototype present itself as a substitute for emergency care, addiction specialist judgment, or patient-specific dosing advice outside source support.

### Risk 4: stigma hidden in summaries

Even if the source is strong, generated phrasing can reintroduce bias. Explicit communication checks should be part of evaluation.

## Recommended next 2 weeks

1. Lock the Wave 1 topic boundary and approve the manifest.
2. Convert each Wave 1A source into a one-page structured summary.
3. Build 8 core vignettes and a scoring rubric.
4. Stand up the browseable prototype.
5. Decide what counts as "enough evidence" to answer versus abstain.

## Best initial success condition

If, after 4 to 6 weeks, clinicians can answer a small set of common OUD, overdose, harm reduction, and dual-diagnosis scenarios faster and with better evidence-grounding and language quality than usual search behavior, the POC is doing the right job.
