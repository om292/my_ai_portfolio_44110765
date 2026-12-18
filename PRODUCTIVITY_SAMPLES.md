# Generative AI Productivity Samples

These are portfolio-ready demonstrations of using AI to create and refine common work outputs. They are examples, not claims that an email was sent or a presentation was delivered.

## 1. Document summary

**Source topic:** AI-41 NGO Donation Insight & Thank-You Writer project.

**Executive summary**

The AI-41 application helps NGO teams inspect donation records and prepare donor communications. Pandas performs the numerical analysis, including donation totals, campaign comparisons, monthly trends, average gift size, and repeat-donor rate. The language model drafts thank-you letters and board summaries, while Python injects verified donation details and checks generated text for unverified numbers. Donor references are masked before they are sent to the model. This division of work keeps calculations deterministic and limits unsupported impact claims.

**Key points**
- Data validation and numerical calculations remain in Python.
- AI is used for language generation, not as the source of financial facts.
- Donor identifiers are masked to reduce exposure of personal information.
- Generated content must be reviewed before being sent externally.

## 2. Professional email draft

**Subject:** Donation Data Review — Monthly Summary

Dear Team,

Please find the monthly donation analysis prepared from the latest validated donation records. The summary highlights overall contributions, campaign performance, and monthly trends.

The numerical results are calculated directly from the dataset. AI-generated wording is used only to help present the findings clearly; please verify the figures and review the donor communication drafts before sharing them externally.

Please let me know if you would like any additional breakdown by campaign or donor type.

Regards,  
NGO Operations Team

## 3. Slide presentation outline

**Title:** Using Generative AI Responsibly in NGO Donation Reporting

1. **The operational challenge**
   - Manual donation analysis takes time.
   - Donor thank-you messages need a consistent, personal tone.
2. **The AI-41 solution**
   - Upload and validate a donation CSV.
   - Calculate fundraising metrics with Pandas.
   - Draft thank-you letters and board summaries with an LLM.
3. **How the workflow works**
   - Validate data.
   - Calculate trusted metrics.
   - Send masked context to the AI model.
   - Check the response and insert verified values in Python.
4. **Responsible AI safeguards**
   - Mask donor references.
   - Do not invent impact figures.
   - Keep financial calculations outside the language model.
   - Review output before external use.
5. **Limitations and next steps**
   - AI output depends on model availability and response quality.
   - Test with malformed files and different model responses.
   - Add documented human review and operational monitoring.
