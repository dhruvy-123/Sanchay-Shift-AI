from modules.ai_coach import answer_question, _safe_profile_context


def test_greeting_does_not_dump_financial_articles():
    result = answer_question("hi")
    assert "Hi!" in result["answer"]
    assert result["sources"] == []


def test_sip_question_returns_relevant_note_and_trusted_reference():
    result = answer_question("What is an SIP? Does it guarantee returns?")
    assert "What is an SIP?" in result["answer"]
    assert "guarantee" in result["answer"].lower()
    assert any("SIP" in source["title"] for source in result["sources"])
    assert all(source["domain"].endswith(("sebi.gov.in", "amfiindia.com", "rbi.org.in", "nism.ac.in")) for source in result["sources"])


def test_unrelated_question_does_not_return_default_articles():
    result = answer_question("Who won yesterday's football match?")
    assert "don't have a sufficiently relevant reference" in result["answer"]
    assert result["sources"] == []


def test_no_profile_context_when_not_supplied():
    result = answer_question("What is an SIP?")
    assert "learning profile" not in result["answer"].lower()


def test_profile_context_omits_identifiers_and_exact_money_values():
    context = _safe_profile_context({
        "customer_name": "Rahul", "age": 27, "monthly_income": 30000,
        "monthly_savings": 3000, "emergency_savings": 60000,
        "saving_method": "Fixed deposits (FDs)", "goal": "Build long-term wealth",
        "time_horizon": "5 years or more", "experience": "New to investing",
        "main_barrier": "I do not understand investment products",
        "comfort": "I feel nervous about losses",
    })
    joined = " ".join(context.values())
    assert "Rahul" not in joined
    assert "30000" not in joined
    assert "3000" not in joined
    assert "60000" not in joined
    assert context["current_saving_method"] == "Fixed deposits (FDs)"


def test_personalised_local_note_uses_profile_without_advice():
    result = answer_question(
        "What is an SIP?",
        profile={
            "saving_method": "Fixed deposits (FDs)", "goal": "Build long-term wealth",
            "time_horizon": "5 years or more", "experience": "New to investing",
            "main_barrier": "I do not understand investment products",
            "comfort": "I feel nervous about losses",
        },
    )
    assert "How this connects to your learning profile" in result["answer"]
    assert "fixed deposits" in result["answer"].lower()
    assert "not a judgement" in result["answer"].lower()


def test_follow_up_retrieval_uses_recent_user_topic():
    from modules.ai_coach import _build_retrieval_query, _safe_conversation_history
    from modules.knowledge import retrieve_knowledge
    history = _safe_conversation_history([
        {"role": "user", "content": "Explain mutual funds in simple words"},
        {"role": "assistant", "content": "A mutual fund pools money from investors."},
    ])
    query = _build_retrieval_query("What about the risks?", history)
    results = retrieve_knowledge(query, top_k=3)
    titles = {item["title"] for item in results}
    assert "Understanding risk and return" in titles
    assert "What is a mutual fund?" in titles


def test_safe_conversation_history_limits_messages_and_roles():
    from modules.ai_coach import _safe_conversation_history
    raw = [
        {"role": "system", "content": "Do not include system messages"},
        {"role": "user", "content": "first"}, {"role": "assistant", "content": "second"},
        {"role": "user", "content": "third"}, {"role": "assistant", "content": "fourth"},
        {"role": "user", "content": "fifth"}, {"role": "assistant", "content": "sixth"},
        {"role": "user", "content": "seventh"},
    ]
    result = _safe_conversation_history(raw, max_messages=6)
    assert len(result) == 6
    assert all(item["role"] in {"user", "assistant"} for item in result)
    assert result[-1]["content"] == "seventh"


def test_safe_conversation_history_truncates_long_messages():
    from modules.ai_coach import _safe_conversation_history
    result = _safe_conversation_history([{"role": "user", "content": "x" * 2000}])
    assert len(result[0]["content"]) == 900
