# Clinician UX Principles

This prototype should behave like a point-of-care support tool for practicing clinicians, not like a research portal.

## Core design principles

1. Summary first
   Start every answer with a short bottom line that can be understood in a few seconds.

2. Action over exposition
   Prioritize what to do next, how to talk about it, and what safety issues need escalation.

3. Progressive disclosure
   Show source details, evidence notes, and broader library views only after the fast answer is available.

4. Low cognitive load
   Keep the number of visible choices limited, reduce long paragraphs, and use predictable section names.

5. Respect clinician workflow
   Optimize for rapid orientation during visits, triage, discharge planning, or documentation rather than long-form reading.

6. Trust through transparency
   Make supporting organizations, dates, and source links easy to inspect without overwhelming the primary answer.

7. Non-stigmatizing by default
   Put suggested clinician language close to the action guidance rather than treating it as a separate educational module.

8. Safe boundaries
   Be explicit when the answer is not patient-specific, when local protocol matters, and when urgent escalation is needed.

## UX patterns to preserve in future versions

- Short question box with clear placeholder examples
- Quick-start scenario prompts
- "Bottom line" summary card
- Separate sections for:
  - what to do now
  - suggested language
  - harm reduction and safety
  - escalate now if
- Supporting sources behind an expander
- Clear reset path for the next question

## What to avoid

- Leading with corpus management or research metadata
- Long unbroken answer blocks
- Source dumps before actionable guidance
- Overly technical interface labels
- Ambiguous confidence without scope notes
- Hiding urgent escalation advice deep in the page
