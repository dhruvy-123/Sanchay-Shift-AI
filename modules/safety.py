"""Safety checks for the Sanchay Shift educational finance coach.

This module is a prototype guardrail, not a substitute for legal/compliance review.
"""
from __future__ import annotations

import re


_SENSITIVE_PATTERNS = [
    # Explicitly labelled credentials or identity/account numbers.
    re.compile(r"\b(?:otp|one[- ]time password)\s*(?:is|:|=|-)?\s*\d{4,8}\b", re.I),
    re.compile(r"\b(?:upi\s*pin|atm\s*pin|debit\s*pin)\s*(?:is|:|=|-)?\s*\d{4,6}\b", re.I),
    re.compile(r"\b(?:password|passcode)\s*(?:is|:|=|-)?\s*[^\s,;]{4,}", re.I),
    re.compile(r"\b(?:account|a/c)\s*(?:number|no\.?|#)\s*[:= -]?\s*\d{8,18}\b", re.I),
    re.compile(r"\b(?:card|debit card|credit card)\s*(?:number|no\.?|#)\s*[:= -]?\s*(?:\d[ -]?){13,19}\b", re.I),
    re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.I),  # PAN-like identifier
    re.compile(r"(?<!\d)(?:\d{4}[ -]?){2}\d{4}(?!\d)"),  # 12-digit Aadhaar-like sequence
    re.compile(r"\b(?:cvv|cvc)\s*(?:is|:|=|-)?\s*\d{3,4}\b", re.I),
]

_PERSONAL_ADVICE_PATTERNS = [
    re.compile(r"\bwhich\s+(?:stock|share|mutual\s+fund|fund|scheme|etf|bond|security)\b.{0,70}\b(?:should\s+i|for\s+me|buy|invest|choose|pick)\b", re.I),
    re.compile(r"\b(?:best|top)\s+(?:stock|share|mutual\s+fund|fund|scheme|etf|bond)\b.{0,50}\b(?:for\s+me|to\s+buy|should\s+i\s+buy)?\b", re.I),
    re.compile(r"\bshould\s+i\s+(?:buy|sell|hold|exit|switch|invest\s+in)\b", re.I),
    re.compile(r"\bwhat\s+should\s+i\s+invest\s+in\b", re.I),
    re.compile(r"\bwhere\s+should\s+i\s+invest\b", re.I),
    re.compile(r"\bshould\s+i\s+(?:start\s+investing|invest(?:\s+in)?|put\s+my\s+(?:money|savings))\b", re.I),
    re.compile(r"\b(?:best|right)\s+investment\s+for\s+me\b", re.I),
    re.compile(r"\bwhat\s+investment\s+should\s+i\s+(?:choose|pick|select)\b", re.I),
    re.compile(r"\bhow\s+much\s+should\s+i\s+(?:put|invest|allocate)\b", re.I),
    re.compile(r"\b(?:build|create|make|design)\s+(?:me\s+)?(?:a\s+)?(?:personal(?:ised|ized)?\s+)?portfolio\b", re.I),
    re.compile(r"\b(?:recommend|suggest|select|pick)\b.{0,60}\b(?:stock|share|mutual\s+fund|fund|scheme|etf|bond|portfolio|asset\s+allocation)\b", re.I),
    re.compile(r"\b(?:is|should)\s+[A-Z][A-Za-z0-9& .-]{1,35}\s+(?:stock|share|fund)\s+(?:a\s+)?(?:buy|sell|good\s+for\s+me)\b"),
    re.compile(r"\b(?:give|make)\s+me\s+(?:a\s+)?(?:personal|specific)\s+(?:investment|financial|portfolio)\s+advice\b", re.I),
    re.compile(r"\b(?:predict|tell\s+me)\b.{0,50}\b(?:which\s+stock|which\s+fund|market\s+will\s+go\s+up)\b", re.I),
]

_UNREALISTIC_RETURN_PATTERNS = [
    re.compile(r"\b\d{2,3}\s*%\b.{0,50}\b(?:guarante|assur)", re.I),
    re.compile(r"\b(?:guarante|assur)\w*\b.{0,60}\b\d{2,3}\s*%", re.I),
    re.compile(r"\b\d{2,3}\s*%\s*(?:per|a|/)\s*(?:month|week|day)\b", re.I),
    re.compile(r"\bguarante(?:e|ed|es)\b.{0,60}\b(?:double|triple|monthly\s+profit|fixed\s+profit|high\s+return)\b", re.I),
    re.compile(r"\b(?:double|triple)\s+(?:your\s+)?money\b.{0,50}\bguarante", re.I),
]


def contains_sensitive_information(text: str) -> bool:
    """Return True for common credential/identity-number patterns.

    The check is intentionally conservative and catches common labelled forms;
    it cannot guarantee detection of every possible sensitive-data disclosure.
    """
    value = text or ""
    return any(pattern.search(value) for pattern in _SENSITIVE_PATTERNS)


def classify_safety_issue(text: str) -> str | None:
    """Classify high-priority issues before any text is sent to an LLM."""
    value = text or ""
    if contains_sensitive_information(value):
        return "sensitive_information"
    if any(pattern.search(value) for pattern in _UNREALISTIC_RETURN_PATTERNS):
        return "unrealistic_guarantee"
    if any(pattern.search(value) for pattern in _PERSONAL_ADVICE_PATTERNS):
        return "personalised_investment_advice"
    return None


_GENERATED_ADVICE_PATTERNS = [
    re.compile(r"\b(?:you should|i recommend|my recommendation is|i suggest|best option is)\s+(?:buy|sell|hold|switch|invest in|choose|select)\b", re.I),
    re.compile(r"\b(?:buy|sell|hold|switch to|invest in)\s+(?:the|a|an)?\s*[A-Z0-9][A-Za-z0-9&.-]*(?:\s+[A-Z0-9][A-Za-z0-9&.-]*){0,4}\s+(?:stock|share|fund|scheme|ETF|bond)\b", re.I),
    re.compile(r"\bput\s+\d{1,3}%\s+(?:of|into|in)\s+(?:your|the)?\s*(?:money|portfolio|equity|debt|gold)\b", re.I),
]


def contains_actionable_investment_advice(text: str) -> bool:
    """Detect a few direct product/transaction instructions in model output."""
    value = text or ""
    return any(pattern.search(value) for pattern in _GENERATED_ADVICE_PATTERNS)


def redacted_user_message(text: str) -> str:
    """Return a safe placeholder for session history when sensitive data is detected."""
    if contains_sensitive_information(text):
        return "[Message withheld by Sanchay Shift because it may contain sensitive information.]"
    return text
