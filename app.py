from __future__ import annotations

import os
from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from modules.ai_coach import answer_question
from modules.finance import calculate_readiness, sip_future_value, sip_yearly_schedule
from modules.safety import contains_sensitive_information, redacted_user_message

load_dotenv()

st.set_page_config(page_title="Sanchay Shift | AI Baba", page_icon="🌱", layout="wide")

# --- Visual identity ---------------------------------------------------------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

      /* Keep the main page in light mode even if the browser/Streamlit theme is dark. */
      :root { color-scheme: light; }
      html, body, .stApp,
      [data-testid="stAppViewContainer"],
      [data-testid="stMain"],
      section[data-testid="stMain"] {
        background: #F5F8F6 !important;
        color: #18332B !important;
        font-family: 'DM Sans', sans-serif !important;
      }

      /* Explicit foreground colour prevents white-on-white invisible text. */
      [data-testid="stMain"] h1,
      [data-testid="stMain"] h2,
      [data-testid="stMain"] h3,
      [data-testid="stMain"] h4,
      [data-testid="stMain"] p,
      [data-testid="stMain"] li,
      [data-testid="stMain"] label,
      [data-testid="stMain"] [data-testid="stMarkdownContainer"],
      [data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
      [data-testid="stMain"] [data-testid="stMarkdownContainer"] span,
      [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
      [data-testid="stMain"] [data-testid="stCaptionContainer"],
      [data-testid="stMain"] [data-testid="stCaptionContainer"] p {
        color: #18332B !important;
      }

      /* Hero text uses explicit high-priority colours so headings remain visible. */
      [data-testid="stMain"] .hero,
      [data-testid="stMain"] [data-testid="stMarkdownContainer"] .hero {
        background: linear-gradient(115deg,#102B2A 0%,#174A41 60%,#26735C 100%) !important;
        color: #FFFFFF !important;
      }
      [data-testid="stMain"] .hero h1,
      [data-testid="stMain"] .hero h1 * {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
      }
      [data-testid="stMain"] .hero p,
      [data-testid="stMain"] .hero p * {
        color: #D8EEE6 !important;
        -webkit-text-fill-color: #D8EEE6 !important;
        opacity: 1 !important;
        visibility: visible !important;
      }
      [data-testid="stMain"] .hero .brand-chip {
        color: #145D49 !important;
        -webkit-text-fill-color: #145D49 !important;
      }
      [data-testid="stMain"] .brand-chip { color: #145D49 !important; }
      [data-testid="stMain"] .info-card h3 { color: #163C34 !important; }
      [data-testid="stMain"] .info-card p { color: #5B6E67 !important; }
      [data-testid="stMain"] .section-kicker { color: #28725C !important; }
      [data-testid="stMain"] .small-note { color: #60736D !important; }

      [data-testid="stSidebar"] { background: #102B2A !important; }
      [data-testid="stSidebar"] * { color: #F4FAF8 !important; }

      .brand-chip { display:inline-block; background:#DDF4E9; color:#145D49; padding:5px 11px; border-radius:999px; font-size:12px; font-weight:800; letter-spacing:.4px; }
      .hero { background: linear-gradient(115deg,#102B2A 0%,#174A41 60%,#26735C 100%); padding:30px 32px; border-radius:22px; color:white; margin-bottom:18px; }
      .hero h1 { color:white; font-family:'Manrope',sans-serif; font-size:38px; line-height:1.1; margin:10px 0 7px 0; }
      .hero p { color:#D8EEE6; font-size:16px; margin-bottom:0; }
      .section-kicker { color:#28725C; text-transform:uppercase; letter-spacing:1.1px; font-size:11px; font-weight:800; }
      .info-card { background:white; border:1px solid #E2EBE6; border-radius:16px; padding:18px; min-height:120px; }
      .info-card h3 { margin:3px 0 7px 0; color:#163C34; font-size:17px; }
      .info-card p { color:#5B6E67; margin:0; font-size:14px; }
      .small-note { color:#60736D; font-size:12px; }

      /* Readable metric cards, including their labels and large values. */
      [data-testid="stMain"] div[data-testid="stMetric"] {
        background: #FFFFFF !important;
        padding: 14px 16px !important;
        border: 1px solid #E4ECE7 !important;
        border-radius: 14px !important;
      }
      [data-testid="stMain"] [data-testid="stMetricLabel"],
      [data-testid="stMain"] [data-testid="stMetricLabel"] *,
      [data-testid="stMain"] [data-testid="stMetricValue"],
      [data-testid="stMain"] [data-testid="stMetricValue"] *,
      [data-testid="stMain"] [data-testid="stMetricDelta"],
      [data-testid="stMain"] [data-testid="stMetricDelta"] * {
        color: #163C34 !important;
      }

      /* Input controls stay readable in light mode. */
      [data-testid="stMain"] input,
      [data-testid="stMain"] textarea,
      [data-testid="stMain"] [data-baseweb="select"] *,
      [data-testid="stMain"] [data-baseweb="input"] * {
        color: #18332B !important;
      }
      [data-testid="stMain"] input,
      [data-testid="stMain"] textarea,
      [data-testid="stMain"] [data-baseweb="select"] > div {
        background: #FFFFFF !important;
      }

      .stButton > button { border-radius:10px; font-weight:700; }
      div[data-testid="stForm"] { background:white; border:1px solid #E4ECE7; border-radius:16px; padding:16px; }
    </style>
    """,
    unsafe_allow_html=True,
)


if "profile" not in st.session_state:
    st.session_state.profile = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "completed_topics" not in st.session_state:
    st.session_state.completed_topics = []

PAGES = ["Home", "My profile", "AI learning coach", "SIP simulator", "My progress"]

with st.sidebar:
    st.markdown("<div style='font-size:13px;font-weight:800;letter-spacing:1.4px;color:#A9D8C9'>AI BABA PRESENTS</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-family:Manrope;font-size:27px;font-weight:800;color:white;margin-top:2px'>Sanchay Shift</div>", unsafe_allow_html=True)
    st.caption("From saving habits to informed investing.")
    st.divider()
    page = st.radio("Navigate", PAGES, label_visibility="collapsed")
    st.divider()
    st.caption("A financial-literacy prototype")
    st.caption("Demo data only · No transactions")


def hero(kicker: str, title: str, subtitle: str) -> None:
    # Inline !important colours protect this heading from Streamlit/browser theme overrides.
    safe_kicker = escape(kicker)
    safe_title = escape(title)
    safe_subtitle = escape(subtitle)
    hero_html = f"""
    <div class="hero" style="background:linear-gradient(115deg,#102B2A 0%,#174A41 60%,#26735C 100%) !important;
                padding:30px 32px;border-radius:22px;margin-bottom:18px;color:#FFFFFF !important;">
      <span class="brand-chip" style="display:inline-block;background:#DDF4E9;color:#145D49 !important;
                   -webkit-text-fill-color:#145D49 !important;padding:5px 11px;border-radius:999px;
                   font-size:12px;font-weight:800;letter-spacing:.4px;">{safe_kicker}</span>
      <h1 style="color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;opacity:1 !important;
                 visibility:visible !important;font-family:'Manrope',sans-serif;font-size:38px;
                 line-height:1.1;margin:10px 0 7px 0;font-weight:800;">{safe_title}</h1>
      <p style="color:#D8EEE6 !important;-webkit-text-fill-color:#D8EEE6 !important;opacity:1 !important;
                visibility:visible !important;font-size:16px;margin-bottom:0;">{safe_subtitle}</p>
    </div>
    """
    st.markdown(hero_html, unsafe_allow_html=True)


def money(value: float) -> str:
    return f"₹{value:,.0f}"


def load_demo_profile() -> None:
    # Fictional demo persona: Rahul, 27. These values are illustrative only.
    st.session_state.profile = {
        "customer_name": "Rahul",
        "age": 27,
        "monthly_income": 30000,
        "monthly_expenses": 27000,
        "monthly_savings": 3000,
        "emergency_savings": 60000,
        "saving_method": "Fixed deposits (FDs)",
        "goal": "Build long-term wealth",
        "time_horizon": "5 years or more",
        "experience": "New to investing",
        "comfort": "I feel nervous about losses",
        "main_barrier": "I do not understand investment products",
        "language": "English",
    }


if page == "Home":
    hero("INVESTMENT & WEALTH", "Small steps. Clearer money decisions.", "An AI-powered learning companion that helps first-time investors understand before they invest.")
    if st.session_state.profile:
        st.success("A demo profile is loaded. Explore the other sections using the menu on the left.")
    else:
        st.info("Start with a fictional demo profile to explore the full prototype, or create your own sample profile.")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("<div class='info-card'><div class='section-kicker'>01 · DISCOVER</div><h3>Understand the person</h3><p>Explore goals, savings habits, time horizon and learning barriers.</p></div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='info-card'><div class='section-kicker'>02 · EXPLAIN</div><h3>Learn in simple words</h3><p>Ask questions about SIPs, mutual funds, risk, gold and compounding.</p></div>", unsafe_allow_html=True)
    with c3:
        st.markdown("<div class='info-card'><div class='section-kicker'>03 · EXPERIENCE</div><h3>Explore scenarios</h3><p>Try hypothetical monthly investment calculations without promises or product picks.</p></div>", unsafe_allow_html=True)
    st.write("")
    left, right = st.columns([1.25, 1])
    with left:
        st.subheader("Your first step")
        st.write("Sanchay Shift helps users who understand saving but feel uncertain about market-linked investing.")
        if st.button("Load fictional demo profile", type="primary", use_container_width=True):
            load_demo_profile()
            st.rerun()
        st.caption("Demo persona: a fictional salaried user. No real customer or bank data is used.")
    with right:
        st.subheader("How the experience flows")
        st.markdown("**Discover** → **Explain** → **Experience** → **Prepare** → **Explore**")
        st.markdown("<div class='small-note'>The prototype provides education and illustrations. It does not provide personalised investment advice or execute transactions.</div>", unsafe_allow_html=True)

elif page == "My profile":
    hero("STEP 1 · DISCOVER", "Let's understand your starting point", "Use approximate figures only. Never enter bank details, account numbers, PAN, Aadhaar, passwords, OTPs or UPI PINs.")
    demo = st.session_state.profile or {}

    if demo:
        st.subheader(f"{demo.get('customer_name', 'Your')}’s profile overview")
        top1, top2, top3, top4 = st.columns(4)
        top1.metric("Age", f"{demo.get('age', '—')} years")
        top2.metric("Monthly income", money(demo.get("monthly_income", 0)))
        top3.metric("Monthly savings", money(demo.get("monthly_savings", 0)))
        top4.metric("Emergency savings", money(demo.get("emergency_savings", 0)))
        info1, info2, info3 = st.columns(3)
        info1.info(f"**Current saving method**\n\n{demo.get('saving_method', 'Not provided')}")
        info2.info(f"**Financial goal**\n\n{demo.get('goal', 'Not provided')}")
        info3.info(f"**Time horizon**\n\n{demo.get('time_horizon', 'Not provided')}")
        st.caption("Fictional demo information. Figures are illustrative and are not linked to a real bank account.")

    with st.form("profile_form"):
        a, b = st.columns(2)
        with a:
            customer_name = st.text_input("Name (fictional or display name)", value=str(demo.get("customer_name", "Rahul")))
            age = st.number_input("Age", min_value=18, max_value=100, value=int(demo.get("age", 27)), step=1)
            monthly_income = st.number_input("Approx. monthly take-home income (₹)", min_value=0, max_value=10000000, value=int(demo.get("monthly_income", 30000)), step=1000)
            monthly_expenses = st.number_input("Approx. monthly essential expenses (₹)", min_value=0, max_value=10000000, value=int(demo.get("monthly_expenses", 20000)), step=1000)
            monthly_savings = st.number_input("Approx. amount saved each month (₹)", min_value=0, max_value=10000000, value=int(demo.get("monthly_savings", max(0, int(demo.get("monthly_income", 30000)) - int(demo.get("monthly_expenses", 20000))))), step=500)
            emergency_savings = st.number_input("Accessible emergency savings (₹)", min_value=0, max_value=100000000, value=int(demo.get("emergency_savings", 30000)), step=1000)
            saving_methods = ["Fixed deposits (FDs)", "Gold", "Savings account", "Recurring deposits (RDs)", "Cash / informal savings", "A mix of these", "Other / prefer not to say"]
            saved_method = demo.get("saving_method", "Fixed deposits (FDs)")
            saving_method = st.selectbox("How do you currently save?", saving_methods, index=saving_methods.index(saved_method) if saved_method in saving_methods else 0)
            goals = ["Build long-term wealth", "Buy a home", "Education", "Retirement", "A goal within 3 years", "Understand investing first"]
            saved_goal = demo.get("goal", goals[0])
            goal = st.selectbox("What are you learning towards?", goals, index=goals.index(saved_goal) if saved_goal in goals else 0)
        with b:
            horizons = ["Within 1 year", "1–3 years", "3–5 years", "5 years or more", "Not sure yet"]
            saved_horizon = demo.get("time_horizon", "5 years or more")
            time_horizon = st.selectbox("When might you need this money?", horizons, index=horizons.index(saved_horizon) if saved_horizon in horizons else 3)
            experiences = ["New to investing", "I understand the basics", "I have invested before"]
            saved_experience = demo.get("experience", experiences[0])
            experience = st.selectbox("Your investing experience", experiences, index=experiences.index(saved_experience) if saved_experience in experiences else 0)
            comforts = ["I feel nervous about losses", "I can accept some ups and downs", "I understand that values can fluctuate"]
            saved_comfort = demo.get("comfort", comforts[0])
            comfort = st.selectbox("How do you feel about investment losses?", comforts, index=comforts.index(saved_comfort) if saved_comfort in comforts else 0)
            barriers = ["I do not understand investment products", "I fear losing money", "I do not know how much risk means", "I find financial language confusing", "I am unsure about my goals"]
            saved_barrier = demo.get("main_barrier", barriers[0])
            main_barrier = st.selectbox("What stops you from getting started?", barriers, index=barriers.index(saved_barrier) if saved_barrier in barriers else 0)
            languages = ["English", "Hindi", "Marathi"]
            saved_language = demo.get("language", "English")
            language = st.selectbox("Preferred explanation language", languages, index=languages.index(saved_language) if saved_language in languages else 0)
        submitted = st.form_submit_button("Save my learning profile", type="primary", use_container_width=True)

    if submitted:
        st.session_state.profile = {
            "customer_name": customer_name.strip() or "Demo user",
            "age": age,
            "monthly_income": monthly_income,
            "monthly_expenses": monthly_expenses,
            "monthly_savings": monthly_savings,
            "emergency_savings": emergency_savings,
            "saving_method": saving_method,
            "goal": goal,
            "time_horizon": time_horizon,
            "experience": experience,
            "comfort": comfort,
            "main_barrier": main_barrier,
            "language": language,
        }
        st.success("Your sample learning profile has been saved for this session.")
        st.rerun()

    if st.session_state.profile:
        current_profile = st.session_state.profile
        report = calculate_readiness(current_profile)
        st.subheader("Your learning snapshot")
        m1, m2, m3 = st.columns(3)
        m1.metric("Monthly difference", money(report["monthly_surplus"]))
        m2.metric("Emergency savings cover", "Not available" if report["emergency_months"] is None else f"{report['emergency_months']:.1f} months")
        m3.metric("Next learning step", report["status"])
        st.info(report["next_step"])
        st.caption("This is a basic educational snapshot, not a financial health score, risk profile or investment recommendation.")

elif page == "AI learning coach":
    hero("STEP 2 · EXPLAIN", "Ask. Understand. Learn.", "A retrieval-grounded learning assistant for everyday investment concepts.")
    api_ready = bool(os.getenv("OPENAI_API_KEY", "").strip())
    st.caption("AI mode: Configured model detected · An actual response is verified only after a successful request" if api_ready else "AI mode: Knowledge demo · Add an API key to enable generated AI explanations")
    st.markdown("**Try asking:** What is an SIP? · Why do mutual fund values change? · What is diversification? · How does compounding work?")
    st.warning(
        "Financial education only. Sanchay Shift is a hackathon demonstration prototype, not a SEBI-registered Investment Adviser. "
        "It does not recommend specific securities, funds or portfolio allocations, and it does not execute transactions."
    )
    with st.expander("How Sanchay Shift checks its learning references"):
        st.markdown(
            "Answers are grounded in a small curated library of investor-education material from SEBI, AMFI and RBI. "
            "Reference links are checked against an allowlist of official regulator/industry domains before they are used. "
            "This is a prototype-level source check, not a guarantee that every page is exhaustive or that its content never changes. "
            "Open the source itself to confirm current product terms, rules and disclosures."
        )

    profile_for_coach = st.session_state.profile
    use_profile_context = False
    if profile_for_coach:
        with st.expander("Personalise explanations using my learning profile", expanded=True):
            st.caption(
                "Optional. When enabled, Sanchay Shift shares only your saving method, learning goal, "
                "time horizon, experience level, main learning barrier and comfort with market fluctuations "
                "with the configured AI provider. Your name, age, income and exact balances are not sent. "
                "Without a live AI key, the same selected context is used locally."
            )
            use_profile_context = st.checkbox(
                "Use my saved learning profile to personalise replies",
                value=False,
                key="use_profile_context",
            )
    else:
        st.info("Load the fictional demo profile or save a learning profile to enable optional personalised explanations.")

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("mode"):
                st.caption(f"Response mode: {message['mode']}")
            if message.get("sources"):
                with st.expander("Verified learning references"):
                    for source in message["sources"]:
                        st.markdown(f"- [{source['title']}]({source['url']}) — {source['name']}")
                        source_meta = source.get("source_type", "Financial education source")
                        domain = source.get("domain", "approved source domain")
                        checked_on = source.get("checked_on", "")
                        suffix = f" · reference checked {checked_on}" if checked_on else ""
                        st.caption(f"{source_meta} · {domain}{suffix}")
    with st.form("coach_form", clear_on_submit=True):
        question = st.text_area("Your question", placeholder="Example: Explain SIP in simple words and tell me whether it guarantees returns.", height=90)
        language = "English"
        st.caption("The current prototype provides coach responses in English.")
        ask = st.form_submit_button("Ask Sanchay Shift", type="primary")
    if ask:
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            # Exclude any prior message that appears to contain sensitive credentials/IDs.
            previous_history = [
                item for item in st.session_state.chat_history[-6:]
                if not contains_sensitive_information(str(item.get("content", "")))
            ]
            # Never retain or display the original message if common sensitive data is detected.
            st.session_state.chat_history.append({
                "role": "user",
                "content": redacted_user_message(question.strip()),
            })
            selected_profile_context = profile_for_coach if (profile_for_coach and use_profile_context) else None
            result = answer_question(
                question,
                language,
                profile=selected_profile_context,
                conversation_history=previous_history,
            )
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": result["answer"],
                "sources": result["sources"],
                "mode": result["mode"],
            })
            st.rerun()
    if st.button("Clear conversation"):
        st.session_state.chat_history = []
        st.rerun()
    st.caption("Recent conversation context is session-only (up to six messages). Sensitive-number patterns are checked locally before a message is passed to the AI provider. This is a helpful guardrail, not a guarantee—do not enter confidential data. Use Clear conversation to reset the session context.")

elif page == "SIP simulator":
    hero("STEP 3 · EXPERIENCE", "See how assumptions change a scenario", "Experiment with a monthly contribution and a hypothetical annual rate. This is not a return forecast.")
    a, b = st.columns([0.9, 1.1])
    with a:
        monthly_amount = st.slider("Monthly contribution to explore (₹)", min_value=500, max_value=25000, value=3000, step=500)
        annual_rate = st.slider("Hypothetical annual rate (%)", min_value=0.0, max_value=15.0, value=10.0, step=0.5)
        years = st.slider("Time period (years)", min_value=1, max_value=30, value=10, step=1)
        st.caption("These are user-selected assumptions, not an expected or promised rate of return.")
    total_invested = monthly_amount * 12 * years
    projected_value = sip_future_value(monthly_amount, annual_rate, years)
    estimated_difference = projected_value - total_invested
    with b:
        st.subheader("Illustrative outcome")
        k1, k2 = st.columns(2)
        k1.metric("Total contributions", money(total_invested))
        k2.metric("Illustrative value", money(projected_value))
        st.metric("Illustrative difference", money(estimated_difference))
        st.caption("Assumes month-end contributions and a constant monthly-compounded rate. Excludes taxes, fees and inflation.")
    schedule = pd.DataFrame(sip_yearly_schedule(monthly_amount, annual_rate, years))
    chart = px.line(schedule, x="Year", y=["Amount invested", "Illustrative value"], markers=True, title="Contributions vs hypothetical value")
    chart.update_layout(legend_title_text="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_title="Value (₹)")
    st.plotly_chart(chart, use_container_width=True)
    with st.expander("Compare different assumptions"):
        rows = []
        for rate in [4, 8, 12]:
            val = sip_future_value(monthly_amount, rate, years)
            rows.append({"Hypothetical annual rate": f"{rate}%", "Total contributions": money(total_invested), "Illustrative value": money(val), "Difference": money(val - total_invested)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.warning("Actual market-linked returns vary and can be negative. This calculator is for learning arithmetic only and must not be treated as a forecast or product comparison.")

elif page == "My progress":
    hero("STEP 4 · PREPARE", "Build understanding one topic at a time", "Track the concepts you have explored. Progress is stored only in this browser session.")
    topics = [
        "What is a mutual fund?",
        "What is an SIP?",
        "Risk, return and volatility",
        "Why diversification matters",
        "How compounding works",
    ]
    st.subheader("My learning checklist")
    for topic in topics:
        checked = topic in st.session_state.completed_topics
        new_value = st.checkbox(topic, value=checked, key=f"progress_{topic}")
        if new_value and topic not in st.session_state.completed_topics:
            st.session_state.completed_topics.append(topic)
        elif not new_value and topic in st.session_state.completed_topics:
            st.session_state.completed_topics.remove(topic)
    completed = len(st.session_state.completed_topics)
    st.progress(completed / len(topics))
    st.metric("Topics explored", f"{completed} / {len(topics)}")
    if st.session_state.profile:
        report = calculate_readiness(st.session_state.profile)
        st.subheader("Your current learning focus")
        st.write(f"**Goal:** {st.session_state.profile['goal']}")
        st.write(f"**Main barrier:** {st.session_state.profile['main_barrier']}")
        st.info(report["next_step"])
    else:
        st.info("Create a sample profile to personalise the learning focus.")

st.divider()
st.markdown(
    "<div class='small-note'>Sanchay Shift · AI Baba · Hackathon demonstration prototype. Educational information only; not investment advice. No financial transactions are performed. Demo profile and progress remain in session memory and are not saved to a database.</div>",
    unsafe_allow_html=True,
)
