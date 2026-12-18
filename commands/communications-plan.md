---
name: communications-plan
description: Interactive 3-mode foundations workflow (draft / workshop / update) producing a Communication Plan and verified Claims Register from ingested space documents
recall:
  scopes:
    - command:communications-plan
  tags:
    - communications-plan
    - claims-register
    - comms
---

# Communications Plan (Foundations Workflow)

Turns a space's ingested documents and strategy into concrete messages, target audiences, brand communication rules, and a source-backed **Claims Register**. It does **not** alter organizational strategy. A named content owner approves it, and every downstream comms workflow (`/draft-post`, campaigns, video) reads it as the source of truth.

## Command Context

| Question | Answer |
|---|---|
| What does it produce? | `1-tracks/comms/communications-plan.md` (five sections) and `1-tracks/comms/claims-register.md` (verified claims register) |
| Inputs | Ingested space documents (`3-knowledge/literature/`, `3-knowledge/pages/`), stakeholder answers in conversation, PLUR memory |
| Language | Matches the space's working language and brand register (default English unless another language is configured or requested) |
| Who approves? | The named content owner in Section 5; nothing is marked approved without a named person and date |

## Modes

Select the mode from the state of `1-tracks/comms/communications-plan.md` and the user's request, and state explicitly which mode you chose:

- **`draft`** — No plan exists yet, or the user requests a fresh draft. Populate every section that ingested source documents support (with citations), and move every unsupported gap into **Open Questions**.
- **`workshop`** — A plan already exists with open questions. Walk through the open questions one at a time with the stakeholders, write each answer into the plan with attribution, and store durable style/messaging rules in memory.
- **`update`** — A new claim, product line, campaign, or style correction arrives. Modify only the affected sections or register rows, noting the date and who decided.

## Steps

1. **Recall first.** Call `plur_recall` / `plur_recall_hybrid` for the space's communication style, tone preferences, approved claims, and target audience corrections from previous sessions. Apply every recalled rule.
2. **Read ingested sources & enforce confidentiality gates.** Inspect ingested notes in `3-knowledge/literature/` (and extracted full texts where present). Use `datacore_search` with 1–2 distinctive keywords for targeted fact lookups rather than long phrases.
   - Never fabricate organizational facts from outside the space's notes; general market context may appear only as an *open question*.
   - **Obey confidentiality and usage frontmatter strictly:** any document marked `INTERNAL / CONTEXT ONLY` (or equivalent internal-only classification) may inform background understanding ONLY and MUST NEVER be cited in public messages or proposed for the Claims Register.
3. **Fill or update the Communication Plan** (`1-tracks/comms/communications-plan.md`) keeping five canonical sections:
   1. **Key Messages** — per product or service line: one core message and 2–3 supporting points, each citing a source note (`[[note name]]`) or `workshop YYYY-MM-DD, <name>`.
   2. **Target Audiences** — buyer/stakeholder profiles and sectors, each with their primary challenge and the message that addresses it.
   3. **Brand Communication Guidelines** — tone, formality/register, preferred and avoided terminology, post format conventions, and visual/media direction.
   4. **Claims Register Summary** — summary counts (verified vs. proposed) pointing to `1-tracks/comms/claims-register.md`.
   5. **Channels, Roles & Approval** — active channels, publishing cadence, content owner, named approvers, and review turnaround expectations.
   - Every unsupported detail goes into **Open Questions** at the end of the plan, worded so a stakeholder can answer each question in one sentence.
4. **Build or update the Claims Register** (`1-tracks/comms/claims-register.md`).
   - Propose claims taken verbatim or near-verbatim from non-internal source documents, each with a stable ID (`C-001`, `C-002`, ...).
   - Columns: `ID` · `Claim` · `Source (note + section)` · `Status` (`proposed` | `verified` | `retired`) · `Approved by` (empty until confirmed) · `Approved date`.
   - Only a named stakeholder moves a row from `proposed` to `verified` (recording name and date). Never invent metrics, certifications, customer names, or partner statuses.
5. **Workshop mode.** Ask open questions one at a time in the order of the plan. After each answer:
   - Write it into the plan attributed to `workshop YYYY-MM-DD, <name>`.
   - If the answer establishes a lasting communication rule (e.g. forbidden terms, register, framing), save it via `plur_learn` (type `behavioral`, domain `<space>.comms`).
   - Read back the exact text written so the stakeholder can confirm it.
6. **Record.** Append a concise summary to today's journal via `datacore_capture` (mode used, sections updated, claims proposed/verified, open questions remaining).
7. **Report.** Reply in the space's working language with: mode selected, sections completed, claims proposed vs. verified, open questions remaining, and output file paths.

## Boundaries

- Do not publish anything and do not mark the plan or any claim approved yourself.
- Never source public messages or claims from documents marked `INTERNAL / CONTEXT ONLY`.
- Do not delete open questions silently; either answer them with attribution or leave them open.
- If source documents contradict each other, cite both and ask the owner to resolve.
