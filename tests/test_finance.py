from modules.finance import calculate_readiness, sip_future_value


def test_sip_zero_rate_equals_contributions():
    assert sip_future_value(1000, 0, 2) == 24000


def test_sip_positive_rate_is_above_contributions():
    assert sip_future_value(1000, 8, 2) > 24000


def test_readiness_cashflow_status():
    report = calculate_readiness({"monthly_income": 20000, "monthly_expenses": 22000, "emergency_savings": 10000})
    assert report["status"] == "Review monthly cash flow"
    assert report["monthly_surplus"] == -2000
