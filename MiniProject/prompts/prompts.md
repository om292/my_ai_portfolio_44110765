# Prompt Engineering Portfolio — AI-41 NGO Donation Insight & Thank-You Writer

**Model used in the mini-project:** `openai/gpt-oss-20b` through the Groq API.

The five examples below show a weak first draft and a revised prompt. Scores are a transparent **self-review**, not marks from an external evaluator. Each prompt is scored out of 5 against clarity, context, constraints, and verifiability.

## Prompt 1 — Personalized donor thank-you letter

### Before (score: 2/5)
```text
Write a thank-you letter to a donor who gave money to our NGO.
```
**Why it needed improvement:** It does not define tone, length, privacy, or how to avoid unsupported impact claims.

### After (score: 5/5)
**System**
```text
You are an ethical NGO communications assistant. Write a concise, heartfelt thank-you letter body in two short paragraphs. Do not include digits, dates, currency symbols, percentages, or statistics. Do not invent beneficiary counts or claim a specific outcome. Use the exact placeholders [DONOR_ID], [AMOUNT], and [CAMPAIGN]. Focus on gratitude and the NGO's general mission. Return only the letter body.
```
**User template**
```text
Write a thank-you letter for masked donor [DONOR_ID]. Donor type: {donor_type}. Campaign context: [CAMPAIGN] (verified description: {campaign_clean}). Donation amount placeholder: [AMOUNT]. First-time donor: {first_time}. Tone: {tone_instruction}.
```
**Why it is better:** It protects donor privacy, defines the output, and leaves financial facts to deterministic Python substitution.

## Prompt 2 — Fundraising summary for the board

### Before (score: 2/5)
```text
Summarize our donations and tell the board how well we did.
```
**Why it needed improvement:** It does not identify trusted inputs or prohibit invented metrics.

### After (score: 5/5)
**System**
```text
You are an NGO fundraising analyst. Summarize only the verified metrics supplied by the application. Never calculate new totals, extrapolate, invent statistics, or promise future impact. If a metric is absent, say it was not provided. Return exactly three concise, professional bullet points for a board audience.
```
**User template**
```text
Prepare a board summary from these Pandas-calculated metrics:
Donation count: {total_count}
Total raised: INR {total_amount}
Average gift: INR {avg_gift}
Repeat donor rate: {repeat_rate}%
Top campaign: {top_campaign} — INR {top_campaign_amount}
Best month: {top_month} — INR {top_month_amount}
```
**Why it is better:** It explicitly limits the model to trusted figures and sets a predictable format.

## Prompt 3 — CSV data-quality review

### Before (score: 1/5)
```text
Check this donation CSV.
```

### After (score: 5/5)
```text
Act as a data-quality reviewer. Inspect the supplied CSV schema and a small, non-sensitive sample. Check for missing required columns, blank donor references, duplicate donation IDs, non-numeric or negative amounts, and invalid dates. Do not modify the source data. Return a table with: issue, affected row numbers, severity, and a safe correction suggestion. Never infer missing donation amounts or donor identities. If no sample rows are supplied, list only schema-level checks you can verify.
```
**Why it is better:** It specifies validation criteria, output columns, and boundaries against guessing.

## Prompt 4 — Explain a trend to a non-technical NGO manager

### Before (score: 2/5)
```text
Explain the donation chart.
```

### After (score: 5/5)
```text
Explain the monthly donation trend for a non-technical NGO manager using only the month labels and values provided. State the highest and lowest supplied months only if both can be identified from the data. Distinguish an observed pattern from a possible explanation. Do not claim that a campaign caused a change unless causal evidence is supplied. Use a short heading, three plain-language bullets, and one practical question the team could investigate next.
```
**Why it is better:** It distinguishes observation from causation and avoids overclaiming.

## Prompt 5 — Turn a technical result into a safe action list

### Before (score: 2/5)
```text
Tell us what to do next with the donation data.
```

### After (score: 5/5)
```text
You are assisting an NGO operations team. Based only on the verified findings below, propose up to five practical follow-up actions. For each action provide: action, reason linked to a supplied finding, owner role (not a person's name), and a measurable check. Do not invent donor contact details, make financial forecasts, or assume that correlation proves cause. If the findings do not support an action, state what additional information is needed.
FINDINGS:
{verified_findings}
```
**Why it is better:** It creates actionable, auditable suggestions without fabricating personal or financial information.

## Self-review score summary

| Prompt | Before | After | Main improvement |
|---|---:|---:|---|
| Thank-you letter | 2/5 | 5/5 | Privacy, tone, factual placeholders |
| Board summary | 2/5 | 5/5 | Verified metrics only |
| CSV review | 1/5 | 5/5 | Explicit checks and safe output |
| Trend explanation | 2/5 | 5/5 | Observation vs. causation |
| Action list | 2/5 | 5/5 | Traceable recommendations |

**Scoring note:** Scores are my own rubric-based assessment of prompt quality. They are not model accuracy scores or trainer-awarded marks.
