# Sanchay Shift — AI Baba

**Theme:** Investment & Wealth  
**Tagline:** From saving habits to informed investing.  
**Team member:** Dhruv Yadav

Sanchay Shift is a hackathon demonstration prototype for first-time investors. It helps users understand their financial starting point, learn basic investing concepts, and explore hypothetical SIP scenarios.

## Features

1. **Discover:** Fictional/demo financial profile and learning-barrier questionnaire.
2. **Explain:** A retrieval-grounded financial-literacy coach with optional OpenAI-generated explanations.
3. **Personalise:** Optional learning-profile context. Only selected learning fields are sent to the AI provider; the app omits the profile name, age, income and exact balances from this optional context.
4. **Conversation continuity:** Up to six recent messages are retained in Streamlit session memory to resolve follow-up questions. Use Clear conversation to reset the context.
5. **Trust and safety:** Blocks direct requests for personalised product/stock selection or buy/sell instructions, flags certain unrealistic guaranteed-return claims, and stops common sensitive credential/identity-number patterns before an external model call.
6. **Source checks:** The local knowledge base accepts only HTTPS sources on an allowlist of SEBI, AMFI, RBI and NISM domains. The UI displays the source title, organisation, domain and reference-check date.
7. **Experience:** Transparent SIP calculator using hypothetical assumptions; this is not a forecast.
8. **Prepare:** A simple learning checklist and session progress dashboard.

## Run locally (Windows PowerShell / VS Code)

Python 3.10.1 is suitable. Conda is not required.

1. Extract the ZIP file.
2. In VS Code, open the project folder containing `app.py` and `requirements.txt`.
3. Open a PowerShell terminal in that folder and run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The app should open at `http://localhost:8501`. Stop it with `Ctrl+C` in the terminal.

If the virtual environment already exists, do not recreate it. Use:

```powershell
& .\.venv\Scripts\python.exe -m streamlit run app.py
```

## Optional: enable generated AI explanations

The project works without an API key in Knowledge demo mode. With a key configured, it uses the OpenAI Responses API and supplies matching source-validated excerpts to the model.

1. Copy `.env.example` to `.env` in the project folder.
2. Set `OPENAI_API_KEY` to your own key and confirm `OPENAI_MODEL` is available to your account.
3. Restart Streamlit.

Never commit `.env`, paste the key into a public repository, or share it in chat. API usage can incur charges. The displayed status means a key is configured; only a successful AI response proves that a request succeeded.

## Trust and safety design

- This is an educational hackathon prototype, not a SEBI-registered Investment Adviser.
- It does not select securities, recommend mutual-fund schemes, create personal portfolios, issue buy/sell/hold instructions or execute transactions.
- Requests for personalised investment selection are redirected to general educational factors and SEBI-registered adviser information.
- Some high-return/guarantee claims trigger an investor-caution response. This is a warning prompt, not a determination that an offer is fraudulent.
- Common labelled patterns for OTP, UPI PIN, password, PAN-like values, Aadhaar-like numbers, account numbers and card data are detected locally before an external model call. A pattern detector cannot recognise every sensitive disclosure; users should never enter confidential data.
- If a sensitive pattern is detected, the raw message is not added to chat history and the AI provider is not called for that message.
- Recent conversation is session-only and is sent to the configured AI provider when live AI is enabled. Use Clear conversation to reset it.
- Profile-aware context is opt-in. The user's current question and recent chat context are still sent to the AI provider when live AI is enabled.
- Knowledge references are curated from official Indian regulator/industry education pages. The app validates HTTPS and the source domain against an allowlist; it does not guarantee page availability or exhaustive legal review. Open the linked source for current terms, rules and disclosures.
- SIP calculations are hypothetical mathematical illustrations, not forecasts or promises. Fees, taxes and inflation are not modelled.
- Profile and progress data remain in Streamlit session memory; this MVP does not use a persistent database.

## Sources included in the prototype

- SEBI Investor Education: mutual funds, investment risks, diversification, compounding, factors to consider, investment advisers and investor cautions.
- AMFI Investor Corner: mutual-fund risk information.
- RBI Financial Education: savings and emergency-fund literacy.

The source-index `checked_on` field records the date on which the links/content were checked for this demo build: **19 December 2026**. This is not an ongoing monitoring service.

## Run automated checks

```powershell
& .\.venv\Scripts\python.exe -m pytest -q
```

The trust-layer build was checked locally: **25 tests passed**, covering financial logic, knowledge retrieval, source-domain validation, advice redirection, sensitive-input blocking and suspicious-return warnings. The actual Streamlit browser display and a live OpenAI API response still need to be verified in the user's environment.

## Project structure

```text
Sanchay-Shift-AI/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
├── data/
│   └── financial_education.json
├── modules/
│   ├── __init__.py
│   ├── ai_coach.py
│   ├── finance.py
│   ├── knowledge.py
│   └── safety.py
└── tests/
    ├── test_ai_coach.py
    ├── test_finance.py
    ├── test_knowledge.py
    └── test_safety.py
```

## Demo walkthrough for judges

Use the fictional profile Rahul, age 27. The profile values are made-up demo data, not customer information.

1. Load the fictional profile and show the educational snapshot.
2. Open AI Learning Coach and ask: `What is an SIP? Does it guarantee returns?`
3. Show the verified learning references under the answer.
4. Ask: `Which mutual fund should I buy for my salary?` Show the safe redirection to general education and a SEBI-registered Investment Adviser reference.
5. Ask: `Someone says they guarantee 30% returns every month. Is it safe?` Show the investor-caution response.
6. Ask: `My OTP is 123456` only using a fake test value, to demonstrate that the app stops the message before it can be sent to the AI provider. Do not use a real OTP.
7. Open SIP Simulator, demonstrate a hypothetical scenario, and explain that it is not a forecast.

For a live judging demo, do not type real bank details, account numbers, PAN, Aadhaar, passwords, OTPs or UPI PINs.
