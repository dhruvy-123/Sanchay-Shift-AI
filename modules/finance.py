"""Transparent financial-literacy calculations for the Sanchay Shift demo.

These functions illustrate arithmetic only. They do not assess suitability or
recommend any financial product.
"""
from __future__ import annotations

from typing import Any


def calculate_readiness(profile: dict[str, Any]) -> dict[str, Any]:
    """Return a simple educational financial-foundation check.

    The labels are prompts for learning, not an investment-readiness score.
    """
    income = max(0.0, float(profile.get("monthly_income", 0) or 0))
    expenses = max(0.0, float(profile.get("monthly_expenses", 0) or 0))
    emergency_savings = max(0.0, float(profile.get("emergency_savings", 0) or 0))
    surplus = income - expenses
    months_covered = emergency_savings / expenses if expenses > 0 else None

    if income <= 0 or expenses <= 0:
        status = "Add your monthly figures"
        next_step = "Enter approximate monthly income and expenses to see an educational overview."
    elif surplus <= 0:
        status = "Review monthly cash flow"
        next_step = "Start by understanding where money comes in and goes out. Avoid rushing into an investment decision."
    elif months_covered is not None and months_covered < 3:
        status = "Learn about emergency savings"
        next_step = "Explore why accessible emergency savings can matter before taking market risk. The three-month marker is an educational prompt, not a universal rule."
    else:
        status = "Continue learning"
        next_step = "You can explore goals, time horizons, risk and different investment types before deciding what is appropriate."

    return {
        "monthly_surplus": surplus,
        "emergency_months": months_covered,
        "status": status,
        "next_step": next_step,
        "has_positive_surplus": surplus > 0,
    }


def sip_future_value(monthly_amount: float, annual_return_pct: float, years: int) -> float:
    """Estimate SIP future value with end-of-month contributions.

    Assumes a constant annual rate divided by 12 and monthly compounding.
    This is an illustration, not a forecast. Taxes, fees and inflation are excluded.
    """
    monthly_amount = float(monthly_amount)
    annual_return_pct = float(annual_return_pct)
    years = int(years)

    if monthly_amount < 0:
        raise ValueError("Monthly amount cannot be negative.")
    if annual_return_pct < 0:
        raise ValueError("Annual rate cannot be negative for this demo calculator.")
    if years < 1:
        raise ValueError("Years must be at least 1.")

    months = years * 12
    monthly_rate = annual_return_pct / 100 / 12
    if monthly_rate == 0:
        return monthly_amount * months
    return monthly_amount * (((1 + monthly_rate) ** months - 1) / monthly_rate)


def sip_yearly_schedule(monthly_amount: float, annual_return_pct: float, years: int) -> list[dict[str, float | int]]:
    """Create year-end illustrative values for charting."""
    schedule: list[dict[str, float | int]] = []
    for year in range(1, int(years) + 1):
        invested = float(monthly_amount) * 12 * year
        value = sip_future_value(monthly_amount, annual_return_pct, year)
        schedule.append({"Year": year, "Amount invested": invested, "Illustrative value": value})
    return schedule
