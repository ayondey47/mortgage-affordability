"""mortgagekit — dependency-free mortgage affordability analysis.

Works backward from income and DTI limits to the affordable monthly payment,
loan amount, and home price, and reports the DTI ratios for a proposed payment.
"""
from .affordability import (
    monthly_payment,
    loan_from_payment,
    max_payment_from_dti,
    affordability,
    dti_ratios,
)

__all__ = [
    "monthly_payment",
    "loan_from_payment",
    "max_payment_from_dti",
    "affordability",
    "dti_ratios",
]
