# AI Coding Exercise — Donation Data Validation

## Task
Review the donation analytics code for a bug that could make financial totals inaccurate. Explain the issue, make a small fix, and identify how it should be tested.

## Bug found
The original amount-cleaning line in `MiniProject/app.py` used:

```python
df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
```

When a CSV amount was blank or contained text, Pandas converted it to `NaN` and the code silently replaced it with zero. The application then calculated fundraising totals without telling the user that a donation amount was invalid. This could understate the reported total.

## Corrected code committed
The app now converts the column, identifies invalid rows, displays the affected CSV row numbers, and stops analytics until the file is corrected:

```python
numeric_amounts = pd.to_numeric(df["amount"], errors="coerce")
invalid_amount_rows = numeric_amounts[numeric_amounts.isna()].index.tolist()
if invalid_amount_rows:
    display_rows = ", ".join(str(index + 2) for index in invalid_amount_rows[:10])
    st.error(
        "The amount column contains blank or non-numeric values on CSV row(s): "
        f"{display_rows}. Correct these values and upload the file again. "
        "No fundraising totals were calculated."
    )
    st.stop()
df["amount"] = numeric_amounts
```

## AI assistance and human verification
AI was used as a coding/review assistant to identify the risk of silently treating invalid financial values as zero and to propose a validation-first approach. The change was checked against the actual source block before being committed. The app code now contains the validation. A full interactive Streamlit regression test with malformed uploaded files is still to be run; this document does not claim that such a live test has already passed.

## Test cases to run
1. A CSV where every amount is numeric: analytics should continue.
2. A CSV with one blank amount: show the row number and stop analytics.
3. A CSV with text such as `unknown` in amount: show the row number and stop analytics.
4. A CSV with multiple invalid amounts: list the first ten affected rows and indicate when more exist.

## Repository
[AI-41 portfolio repository](https://github.com/om292/my_ai_portfolio_44110765)
