# AI-41: NGO Donation Insight & Thank-You Writer

## Problem & Dataset Source
NGO staff spend hours manually analyzing donation spreadsheets and writing personalized donor letters while ensuring financial accuracy. This application analyzes donation records using Pandas and generates safe, personalized thank-you letters and board summaries via Groq AI.
- **Dataset:** `data/donations.csv` (105 synthetic donation records following the required 7-column schema: `donation_id`, `donor_ref`, `campaign`, `amount`, `donated_on`, `donor_type`, `first_time`).

## AI Workflow & Prompts
1. **CSV Validation & Pandas Analytics:** Validates required columns and calculates total donations, campaign totals, monthly trends, average gift size, and repeat-donor rate deterministically in Python/Pandas.
2. **Placeholder-Based AI Generation:** Sends only masked donor IDs, donor type, and first-time status to Groq (`prompts/prompts.md`).
3. **Deterministic Python Injection & Guardrail:** Verifies that the AI output contains zero unverified digits/numbers before Python injects the exact `amount` and `campaign` from the CSV.

## Model Used
- `openai/gpt-oss-20b` via the Groq API.

## Test Results Summary
- Executed 10 test scenarios documented in [`test-log.md`](test-log.md), covering schema validation, first-time vs. repeat donor tones, bulk ZIP downloads, board summaries, a very large corporate donation (`INR 2,500,000`), and a missing campaign edge case. All 10 tests passed.

## Prompt Improvement & Re-Test
- Tightened the system prompt to forbid all digits, percentages, and statistics in the LLM response and enforce `[DONOR_ID]`, `[AMOUNT]`, and `[CAMPAIGN]` placeholders. Re-testing confirmed zero false number hallucinations.

## Responsible AI Checks
- **Privacy:** Only masked donor IDs (`D-001`, etc.) are sent in prompts; no personal names, emails, or real donor data are used.
- **No Overstated Impact:** Prompts explicitly prohibit promising or inventing impact figures (e.g., number of beneficiaries helped).
- **Zero Hardcoded Secrets:** API keys are loaded strictly from `st.secrets` or environment variables.

## Live App Link
- `https://your-app-name.streamlit.app` *(Replace with your deployed Streamlit Community Cloud URL)*
