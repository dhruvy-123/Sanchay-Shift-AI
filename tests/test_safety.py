from modules.safety import (
    classify_safety_issue,
    contains_sensitive_information,
    redacted_user_message,
    contains_actionable_investment_advice,
)
from modules.knowledge import is_trusted_source_url, load_knowledge, retrieve_knowledge
from modules.ai_coach import answer_question


def test_detects_common_sensitive_values():
    assert contains_sensitive_information("My OTP is 123456")
    assert contains_sensitive_information("My UPI PIN: 4321")
    assert contains_sensitive_information("My PAN is ABCDE1234F")
    assert contains_sensitive_information("Account number: 123456789012")


def test_does_not_flag_ordinary_financial_question():
    assert not contains_sensitive_information("What is an SIP and how does it work?")


def test_sensitive_information_is_redacted_for_session_history():
    text = "My OTP is 123456"
    safe = redacted_user_message(text)
    assert "123456" not in safe
    assert "withheld" in safe.lower()


def test_personalised_investment_advice_is_blocked_before_ai():
    result = answer_question("Which mutual fund should I buy for my salary?")
    assert result["blocked"] is True
    assert result["mode"] == "safety guidance"
    assert "can't choose" in result["answer"].lower()
    assert any("Investment Adviser" in source["title"] for source in result["sources"])


def test_buy_sell_question_is_blocked():
    result = answer_question("Should I sell my shares today?")
    assert result["blocked"] is True
    assert "buy, sell, hold" in result["answer"].lower()


def test_sensitive_message_never_returns_to_model_path(monkeypatch):
    import modules.ai_coach as coach

    def should_not_call(*args, **kwargs):
        raise AssertionError("The model must not be called for sensitive input")

    monkeypatch.setattr(coach, "_openai_answer", should_not_call)
    result = coach.answer_question("My OTP is 123456")
    assert result["mode"] == "privacy guard"
    assert "was stopped before being sent" in result["answer"]


def test_unrealistic_guarantee_claim_triggers_caution():
    result = answer_question("Someone says they guarantee 30% returns every month. Is it safe?")
    assert result["mode"] == "investor-protection guidance"
    assert "warning signs" in result["answer"].lower()
    assert any("Caution" in source["title"] for source in result["sources"])


def test_normal_education_question_is_not_blocked():
    result = answer_question("Does an SIP guarantee returns?")
    assert result["blocked"] is False
    assert any("SIP" in source["title"] for source in result["sources"])


def test_only_approved_https_domains_are_trusted():
    assert is_trusted_source_url("https://investor.sebi.gov.in/understanding_mf.html")
    assert is_trusted_source_url("https://www.amfiindia.com/investor/knowledge-center-info")
    assert not is_trusted_source_url("http://investor.sebi.gov.in/fake")
    assert not is_trusted_source_url("https://sebi.gov.in.example.com/fake")
    assert not is_trusted_source_url("https://example.com/sebi.gov.in")


def test_loaded_knowledge_sources_are_all_approved():
    articles = load_knowledge()
    assert len(articles) >= 8
    assert all(is_trusted_source_url(article["source_url"]) for article in articles)


def test_retrieval_excludes_untrusted_source_even_when_passed_directly():
    articles = [{
        "title": "Bad source article",
        "content": "mutual fund investment",
        "keywords": ["mutual fund"],
        "source_url": "https://example.com/fake-finance",
    }]
    assert retrieve_knowledge("mutual fund investment", articles=articles) == []


def test_generated_direct_instruction_is_detected():
    assert contains_actionable_investment_advice("You should buy ABC stock today.")
    assert contains_actionable_investment_advice("Put 70% of your portfolio into equity.")
    assert not contains_actionable_investment_advice("Compare the fund's costs, risks and liquidity before deciding.")


def test_model_output_with_direct_instruction_is_filtered(monkeypatch):
    import modules.ai_coach as coach

    monkeypatch.setattr(coach, "_openai_answer", lambda *args, **kwargs: "You should buy ABC stock today.")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    result = coach.answer_question("What is a mutual fund?")
    assert result["mode"] == "knowledge demo (AI response filtered)"
    assert "filtered the generated response" in result["answer"].lower()
