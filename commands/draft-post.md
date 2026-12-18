---
name: draft-post
description: Memory-first post drafting workflow — recalls brand/style corrections first, grounds claims in the Communication Plan and Claims Register, tags unverified claims, runs voice-enforcer, and queues for named approval
recall:
  scopes:
    - command:draft-post
  tags:
    - draft-post
    - claims-register
    - voice
    - comms
---

# Draft Post (Memory-First Posts Workflow)

Drafts a post on request or from the content calendar, recalls prior brand/style corrections first, grounds factual statements in the Communication Plan and Claims Register, checks voice compliance, and saves the draft for approval by a named person. Never publishes autonomously.

## Command Context

| Question | Answer |
|---|---|
| What does it produce? | A draft in `1-tracks/comms/drafts/YYYY-MM-DD-<slug>.md` (or `1-tracks/comms/campaigns/{quarter}/{month}/drafts/YYYY-MM-DD-<slug>.md` when inside an active campaign) |
| Inputs | The request, PLUR engram memory, `1-tracks/comms/communications-plan.md`, `1-tracks/comms/claims-register.md` |
| Formats | LinkedIn post (default, 120–220 words), blog post (400–700 words), or short-form social post when requested |
| Language | Matches the space's configured language unless the request specifies another |
| Who approves? | A named approver from Section 5 of the Communication Plan; `approved_by` and `approved_at` stay empty until explicit human approval |

## Steps

1. **Recall brand & style memory FIRST.** Call `plur_recall` / `plur_recall_hybrid` for the space's brand voice, formatting preferences, banned phrases, sign-offs, and prior user corrections **before drafting anything**. Every recalled correction or preference is a hard rule for this draft.
2. **Read the Communication Plan & Claims Register.**
   - Read `1-tracks/comms/communications-plan.md` and `1-tracks/comms/claims-register.md`.
   - For additional fact lookups in space notes, call `datacore_search` with 1–2 distinctive keywords. Never pull facts from documents marked `INTERNAL / CONTEXT ONLY`.
   - Select the matching Key Message (Section 1), Target Audience (Section 2), and Brand Guidelines (Section 3).
   - Prefer claims with status `verified`.
   - If a needed claim is `proposed` (not yet verified) or newly identified from a non-internal source, **do not silently assert it and do not refuse to draft**: include it and tag it inline as `[UNVERIFIED — C-xxx]` (using its Claims Register ID, or `[UNVERIFIED — C-new]` if not yet registered, and propose adding it to `claims-register.md`).
3. **Write the draft.** Follow a tight structure: hook -> one clear point -> grounded proof (referencing its claim ID) -> clear call to action. No invented statistics, customer names, certifications, or unsourced superlatives.
4. **Run `voice-enforcer`.** Validate the draft against `voice-enforcer` criteria:
   - Every recalled rule from Step 1 is applied.
   - Tone, register, and vocabulary match Section 3 of `communications-plan.md`.
   - Every factual claim maps to a `verified` Claims Register row or carries an explicit `[UNVERIFIED — C-xxx]` tag.
   - Zero leakage from `INTERNAL / CONTEXT ONLY` documents.
   - Append the structured check results beneath the draft.
5. **Save with named-approver frontmatter.** Save the draft file with YAML frontmatter:
   ```yaml
   ---
   status: draft
   channel: linkedin
   language: en
   claims: [C-001, C-004]
   unverified_claims: [C-004]
   voice_check: pass
   approved_by: ""
   approved_at: ""
   recalled_rules:
     - "<summary of each hard rule loaded in step 1>"
   ---
   ```
6. **Learn from feedback & handle approval.**
   - When the user edits, rejects, or states a style correction, save it immediately with `plur_learn` (type `behavioral`, domain `<space>.comms.style`) and confirm it will govern future drafts.
   - Only when a named human explicitly approves the draft (and all `[UNVERIFIED — C-xxx]` tags have been verified or removed), set `status: approved`, `approved_by: "<name>"`, and `approved_at: "<ISO-8601 timestamp>"`.
7. **Reply.** Present the draft text, claims referenced (calling out any `[UNVERIFIED — C-xxx]` items needing sign-off), `voice-enforcer` check results, and the saved file path.

## Boundaries

- Never publish automatically. Publishing is a separate, explicitly approved step.
- Never mark a draft approved or populate `approved_by` without a named human in the conversation.
- Never silently remove `[UNVERIFIED — C-xxx]` tags before the underlying claim is verified in `claims-register.md`.
