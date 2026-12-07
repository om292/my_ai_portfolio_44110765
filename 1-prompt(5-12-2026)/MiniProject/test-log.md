# Test Log — AI-41: NGO Donation Insight & Thank-You Writer

| Test # | Input / Scenario | Expected Result | Actual Result (Pass/Fail) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Load default `data/donations.csv` (105 rows) | Dataframe previews cleanly; Pandas metrics & charts render | Pass | All 7 columns validated accurately |
| 2 | Upload empty CSV file | Clear error message shown in UI without crashing | Pass | `st.error` displays empty file warning |
| 3 | Upload CSV missing `campaign` column | Clear error listing missing required columns | Pass | Validation catches missing schema columns |
| 4 | Individual first-time donor (`DON-0001`, `first_time=Yes`) | Warm welcoming tone; exact INR amount & campaign inserted | Pass | No extra numbers hallucinated by LLM |
| 5 | Individual repeat donor (`DON-0004`, `first_time=No`) | Loyal, returning-supporter tone; exact amount & campaign | Pass | Distinct tone verified |
| 6 | Edge Case 1: Very large corporate donation (`DON-0101`, `INR 2,500,000`, Corporate) | Quotes `INR 2,500,000` accurately without inventing impact stats | Pass | Passed regex number-guard check |
| 7 | Edge Case 2: Missing campaign (`DON-0102`, blank campaign) | Defaults cleanly to `General Fund` and generates letter | Pass | Handled null campaign gracefully |
| 8 | Bulk letter generation (3 records) | Downloads ZIP archive containing 3 individual `.txt` letters | Pass | All 3 files verified |
| 9 | Monthly Fundraising Summary for the Board | 3 concise bullets citing only Pandas-computed totals & rates | Pass | Zero extrapolated metrics |
| 10 | Missing / invalid `GROQ_API_KEY` | Friendly UI error alert instead of Python traceback | Pass | Handled cleanly via `try/except` |

---

## Prompt Improvement & Re-Test

* **Initial Issue Observed:** In an early draft of Prompt 1, the LLM occasionally wrote phrases like *"100% of your gift"* or *"over the past 12 months"*, which failed the strict zero-extra-numbers guardrail check.
* **Prompt Change Made:** Added explicit rule: *"Do NOT write ANY numbers, digits, currency symbols, dates, or statistics anywhere in your response"* and instructed the model to strictly use `[AMOUNT]`, `[CAMPAIGN]`, and `[DONOR_ID]` placeholders.
* **Re-Test Result:** Re-tested on `DON-0101` (large corporate gift) and `DON-0001`. The model produced clean placeholder text every time, allowing Python to inject exact CSV figures with a 100% pass rate.
