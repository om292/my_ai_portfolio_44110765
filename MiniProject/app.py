import os
import re
import io
import zipfile
import pandas as pd
import streamlit as st
from groq import Groq

st.set_page_config(page_title="AI-41: NGO Donation Insight & Thank-You Writer", layout="wide")

REQUIRED_COLUMNS = [
    "donation_id",
    "donor_ref",
    "campaign",
    "amount",
    "donated_on",
    "donor_type",
    "first_time",
]

MODEL_NAME = "openai/gpt-oss-20b"

# Resolve bundled data relative to this script so Streamlit Cloud works even
# when the app entry point is MiniProject/app.py and the working directory is the repo root.
APP_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_CSV_PATH = os.path.join(APP_DIR, "data", "donations.csv")


def get_groq_client():
    api_key = None
    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        api_key = None
    if not api_key:
        api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here" or api_key.startswith("gsk_paste"):
        return None
    return Groq(api_key=api_key)


def extract_ai_text(response) -> str:
    """Read common chat-completion response shapes without assuming one SDK wrapper."""
    content = None

    if isinstance(response, dict):
        choices = response.get("choices")
        if choices:
            first = choices[0] if isinstance(choices, list) else None
            if isinstance(first, dict):
                message = first.get("message") or {}
                content = message.get("content") if isinstance(message, dict) else None
        content = content or response.get("output_text") or response.get("content")
    else:
        choices = getattr(response, "choices", None)
        if choices:
            first = choices[0]
            message = getattr(first, "message", None)
            content = getattr(message, "content", None) if message is not None else None
        content = content or getattr(response, "output_text", None) or getattr(response, "content", None)

    if isinstance(content, list):
        # Some compatible providers return content blocks rather than one string.
        parts = []
        for block in content:
            if isinstance(block, dict):
                value = block.get("text")
            else:
                value = getattr(block, "text", None)
            if value:
                parts.append(str(value))
        content = "\n".join(parts)

    if not isinstance(content, str) or not content.strip():
        raise ValueError("The AI provider returned an empty or unsupported response format.")
    return content.strip()


def validate_dataframe(df: pd.DataFrame):
    if df is None or df.empty:
        return False, "The uploaded CSV file is empty. Please upload a valid donations CSV."
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        return False, f"Missing required columns: {', '.join(missing)}"
    return True, ""


def contains_extra_numbers(text: str) -> bool:
    """Verify no digits/numbers appear in AI-generated text before Python injects amount."""
    return bool(re.search(r"\d", text))


def generate_thank_you_letter(client: Groq, donor_ref: str, campaign_clean: str, amount: float, donor_type: str, first_time: str):
    tone_instruction = (
        "Use a warm, welcoming, and appreciative tone suitable for a brand-new supporter joining our mission for the first time."
        if str(first_time).strip().lower() == "yes"
        else "Use a deeply grateful, familiar, and loyal tone acknowledging their ongoing commitment as a returning supporter."
    )

    system_prompt = (
        "You are an ethical NGO communications assistant. Write a concise, heartfelt thank-you letter body (2 short paragraphs) "
        "for a donor. STRICT RULES: "
        "1. Do NOT write ANY numbers, digits, currency symbols, dates, or statistics anywhere in your response. "
        "2. Do NOT promise or invent specific impact figures (e.g., never say 'feeds 10 children' or 'builds 2 wells'). "
        "3. Use the exact placeholders [DONOR_ID], [AMOUNT], and [CAMPAIGN] in your text where appropriate. "
        "4. Keep the focus on gratitude and general mission support."
    )

    user_prompt = (
        f"Write a thank-you letter for masked donor [DONOR_ID] ({donor_type} donor). "
        f"Campaign context: [CAMPAIGN] (actual campaign focus: {campaign_clean}). "
        f"Donation amount placeholder: [AMOUNT]. "
        f"Tone requirement: {tone_instruction}"
    )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
            max_tokens=300,
        )
        draft = extract_ai_text(response)

        # Check that AI did not hallucinate any numbers before Python substitution
        if contains_extra_numbers(draft):
            return None, "Safety Check Failed: AI output contained unverified numbers. Please regenerate."

        # Python strictly inserts exact values from CSV
        formatted_amount = f"INR {amount:,.2f}" if float(amount) % 1 != 0 else f"INR {int(amount):,}"
        final_letter = (
            draft.replace("[DONOR_ID]", str(donor_ref))
            .replace("[AMOUNT]", formatted_amount)
            .replace("[CAMPAIGN]", str(campaign_clean))
        )

        # Ensure exact amount and campaign are present
        if formatted_amount not in final_letter:
            final_letter = f"Dear {donor_ref},\n\nThank you for your generous gift of {formatted_amount} toward our {campaign_clean} initiative.\n\n" + final_letter

        return final_letter, ""
    except Exception as e:
        return None, f"Groq API Error: {str(e)}"


def generate_board_summary(client: Groq, summary_stats: dict):
    system_prompt = (
        "You are an NGO fundraising analyst preparing a brief executive summary for the Board of Directors. "
        "STRICT RULES: "
        "1. Rely ONLY on the exact figures provided in the prompt. "
        "2. Do NOT invent, extrapolate, or promise future impact numbers. "
        "3. Keep it professional, clear, and structured into 3 short bullet points."
    )

    user_prompt = (
        f"Summarize these verified Pandas fundraising metrics for the NGO board:\n"
        f"- Total Donations Count: {summary_stats['total_count']}\n"
        f"- Total Funds Raised: INR {summary_stats['total_amount']:,.2f}\n"
        f"- Average Gift Size: INR {summary_stats['avg_gift']:,.2f}\n"
        f"- Repeat Donor Rate: {summary_stats['repeat_rate']:.1f}%\n"
        f"- Top Performing Campaign: {summary_stats['top_campaign']} (INR {summary_stats['top_campaign_amount']:,.2f})\n"
        f"- Best Fundraising Month: {summary_stats['top_month']} (INR {summary_stats['top_month_amount']:,.2f})"
    )

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=350,
        )
        return extract_ai_text(response), ""
    except Exception as e:
        return None, f"Groq API Error: {str(e)}"


st.title("NGO Donation Insight & Thank-You Writer")
st.caption("AI-41 Mini-Project | Powered by Streamlit, Pandas & Groq API")

# Sidebar: Data Upload & API Status
st.sidebar.header("1. Data Source")
use_sample = st.sidebar.checkbox("Use the included sample donations.csv", value=True)
st.sidebar.caption("The sample dataset is loaded automatically. Uncheck this box to remove it, or upload your own CSV to use different data.")
uploaded_file = st.sidebar.file_uploader("Or upload your own donations.csv", type=["csv"])

client = get_groq_client()
if client:
    st.sidebar.success("Groq API Key detected")
else:
    st.sidebar.error("GROQ_API_KEY missing! Add it to .streamlit/secrets.toml or Streamlit Cloud Secrets.")

df = None
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Could not read CSV file: {e}")
elif use_sample and os.path.isfile(SAMPLE_CSV_PATH):
    df = pd.read_csv(SAMPLE_CSV_PATH)
else:
    st.info("The sample dataset is disabled. Check the sample dataset box or upload your own CSV file.")

if df is not None:
    is_valid, err_msg = validate_dataframe(df)
    if not is_valid:
        st.error(err_msg)
        st.stop()

    # Clean & prepare data with Pandas.
    # Invalid/missing amounts must not silently become zero: that would understate donations.
    df = df.copy()
    numeric_amounts = pd.to_numeric(df["amount"], errors="coerce")
    invalid_amount_rows = numeric_amounts[numeric_amounts.isna()].index.tolist()
    if invalid_amount_rows:
        display_rows = ", ".join(str(index + 2) for index in invalid_amount_rows[:10])
        suffix = " (showing first 10)" if len(invalid_amount_rows) > 10 else ""
        st.error(
            "The amount column contains blank or non-numeric values on CSV row(s): "
            f"{display_rows}{suffix}. Correct these values and upload the file again. "
            "No fundraising totals were calculated."
        )
        st.stop()
    df["amount"] = numeric_amounts
    df["campaign_clean"] = df["campaign"].fillna("General Fund").astype(str).str.strip()
    df.loc[df["campaign_clean"] == "", "campaign_clean"] = "General Fund"
    df["donated_on_dt"] = pd.to_datetime(df["donated_on"], errors="coerce")
    df["month"] = df["donated_on_dt"].dt.to_period("M").astype(str).fillna("Unknown")

    # Preview Dataset
    with st.expander("Preview Uploaded Donation Records", expanded=False):
        st.dataframe(df[REQUIRED_COLUMNS], use_container_width=True)

    # Compute Analytics strictly with Pandas
    total_count = len(df)
    total_amount = float(df["amount"].sum())
    avg_gift = float(df["amount"].mean()) if total_count > 0 else 0.0
    repeat_count = int((df["first_time"].astype(str).str.strip().str.lower() == "no").sum())
    repeat_rate = (repeat_count / total_count * 100) if total_count > 0 else 0.0

    campaign_totals = df.groupby("campaign_clean")["amount"].sum().sort_values(ascending=False)
    monthly_totals = df.groupby("month")["amount"].sum().sort_index()

    st.subheader("Fundraising Analytics (Computed via Pandas)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Donations", f"{total_count}")
    c2.metric("Total Raised", f"INR {total_amount:,.0f}")
    c3.metric("Average Gift Size", f"INR {avg_gift:,.0f}")
    c4.metric("Repeat Donor Rate", f"{repeat_rate:.1f}%")

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.markdown("**Donations by Campaign (INR)**")
        st.bar_chart(campaign_totals)
    with chart_col2:
        st.markdown("**Monthly Donation Trend (INR)**")
        st.line_chart(monthly_totals)

    st.divider()

    # Section 2: AI Thank-You Letter Generator
    st.subheader("Personalized Thank-You Letter Generator")
    st.info("Template Placeholders Supported: `[DONOR_ID]`, `[AMOUNT]`, `[CAMPAIGN]` (Inserted safely via Python)")

    col_sel, col_prev = st.columns([1, 2])
    with col_sel:
        selected_id = st.selectbox("Select Donation ID", df["donation_id"].tolist())
        row = df[df["donation_id"] == selected_id].iloc[0]
        st.write(f"**Masked Donor ID:** {row['donor_ref']}")
        st.write(f"**Campaign:** {row['campaign_clean']}")
        st.write(f"**Amount:** INR {row['amount']:,.2f}")
        st.write(f"**Donor Type:** {row['donor_type']}")
        st.write(f"**First-Time Donor:** {row['first_time']}")

        gen_btn = st.button("Generate Thank-You Letter", type="primary", use_container_width=True)

    with col_prev:
        if gen_btn:
            if not client:
                st.error("Cannot call Groq API: Please configure GROQ_API_KEY.")
            else:
                with st.spinner("Generating safe, personalized letter..."):
                    letter, err = generate_thank_you_letter(
                        client=client,
                        donor_ref=row["donor_ref"],
                        campaign_clean=row["campaign_clean"],
                        amount=row["amount"],
                        donor_type=row["donor_type"],
                        first_time=row["first_time"],
                    )
                if err:
                    st.error(err)
                else:
                    st.session_state["current_letter"] = letter
                    st.session_state["current_id"] = selected_id

        if "current_letter" in st.session_state:
            st.text_area(
                f"Letter Preview ({st.session_state.get('current_id', '')})",
                value=st.session_state["current_letter"],
                height=220,
            )
            st.download_button(
                label="Download Letter (.txt)",
                data=st.session_state["current_letter"],
                file_name=f"thank_you_{st.session_state.get('current_id', 'donor')}.txt",
                mime="text/plain",
            )

    # Bulk Download Section
    with st.expander("Bulk Generate & Download Letters (ZIP)"):
        bulk_limit = st.slider("Number of records to generate (top N rows)", min_value=1, max_value=min(15, len(df)), value=3)
        if st.button("Generate Bulk Letters ZIP"):
            if not client:
                st.error("Cannot call Groq API: Please configure GROQ_API_KEY.")
            else:
                zip_buffer = io.BytesIO()
                success_count = 0
                progress = st.progress(0)
                subset = df.head(bulk_limit)
                with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                    for idx, (_, r) in enumerate(subset.iterrows()):
                        ltr, err = generate_thank_you_letter(
                            client=client,
                            donor_ref=r["donor_ref"],
                            campaign_clean=r["campaign_clean"],
                            amount=r["amount"],
                            donor_type=r["donor_type"],
                            first_time=r["first_time"],
                        )
                        if ltr:
                            zf.writestr(f"{r['donation_id']}_{r['donor_ref']}.txt", ltr)
                            success_count += 1
                        progress.progress((idx + 1) / bulk_limit)

                if success_count > 0:
                    st.success(f"Generated {success_count} verified letters!")
                    st.download_button(
                        label="Download Bulk Letters (.zip)",
                        data=zip_buffer.getvalue(),
                        file_name="ngo_thank_you_letters.zip",
                        mime="application/zip",
                    )
                else:
                    st.error("Failed to generate bulk letters. Check API key or rate limits.")

    st.divider()

    # Section 3: Monthly Fundraising Summary for the Board
    st.subheader("Monthly Fundraising Summary for the Board")
    if st.button("Generate Board Summary"):
        if not client:
            st.error("Cannot call Groq API: Please configure GROQ_API_KEY.")
        else:
            stats = {
                "total_count": total_count,
                "total_amount": total_amount,
                "avg_gift": avg_gift,
                "repeat_rate": repeat_rate,
                "top_campaign": campaign_totals.index[0] if not campaign_totals.empty else "N/A",
                "top_campaign_amount": float(campaign_totals.iloc[0]) if not campaign_totals.empty else 0.0,
                "top_month": monthly_totals.idxmax() if not monthly_totals.empty else "N/A",
                "top_month_amount": float(monthly_totals.max()) if not monthly_totals.empty else 0.0,
            }
            with st.spinner("Drafting board summary from Pandas metrics..."):
                board_text, b_err = generate_board_summary(client, stats)
            if b_err:
                st.error(b_err)
            else:
                st.markdown(board_text)

    st.divider()
    st.caption(
        "Responsible AI Notice: Only masked donor IDs are sent to the LLM. All amounts and campaign names are injected "
        "deterministically via Python, and outputs are scanned to block unverified numbers or overstated impact claims."
    )
