# Reflection — Generative AI Portfolio

Working on this portfolio helped me understand that generative AI is most useful when it is given a clear task, relevant context, and explicit boundaries. A vague instruction often produces a generic answer. Adding the intended audience, output format, constraints, and examples makes the result easier to review and use.

The AI-41 NGO Donation Insight & Thank-You Writer also showed me why an application should not depend on an AI model for facts that can be calculated reliably in code. Pandas calculates the donation metrics, while the language model helps with wording. Python inserts the verified values into the final letter. Masking donor references and prohibiting invented impact figures are important safeguards.

I also learned that AI-generated code must be inspected rather than accepted automatically. During a code review, I identified a data-quality problem: invalid donation amounts were being converted to zero, which could make fundraising totals misleading. I changed the application to report invalid rows and stop the analysis until the data is corrected.

One limitation is that a successful application launch does not prove that every AI response is correct. The evaluator could open the app, but its stand-in AI response did not match the format expected by the test, so the AI reply was not confirmed. I should test the real configured model, inspect errors, and verify the output format before treating that part as complete.

Going forward, I want to improve my prompt evaluation by using repeatable test cases, keep a record of model limitations, and combine AI assistance with normal software testing and human review.
