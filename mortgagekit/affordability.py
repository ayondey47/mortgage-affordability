"""Mortgage affordability from income and debt-to-income (DTI) limits.

Two standard ratios cap the loan:
  * **front-end** (housing) ratio: housing payment / gross monthly income
  * **back-end** (total debt) ratio: (housing + other debts) / gross income

The affordable payment is whichever limit binds. Housing payment here is
principal + interest plus optional monthly taxes/insurance/HOA. Rates are annual
decimals; the term is in years.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


def monthly_payment(loan: float, annual_rate: float, years: int) -> float:
    """Principal + interest payment for a fully-amortizing loan."""
    if loan < 0:
        raise ValueError("loan cannot be negative")
    if years <= 0:
        raise ValueError("years must be positive")
    n = years * 12
    r = annual_rate / 12.0
    if r == 0:
        return loan / n
    return loan * r / (1.0 - (1.0 + r) ** -n)


def loan_from_payment(payment: float, annual_rate: float, years: int) -> float:
    """Loan principal a given P&I *payment* can support (inverse of payment)."""
    if payment < 0:
        raise ValueError("payment cannot be negative")
    if years <= 0:
        raise ValueError("years must be positive")
    n = years * 12
    r = annual_rate / 12.0
    if r == 0:
        return payment * n
    return payment * (1.0 - (1.0 + r) ** -n) / r


def max_payment_from_dti(
    gross_monthly_income: float,
    monthly_debts: float,
    front_end: float = 0.28,
    back_end: float = 0.36,
) -> float:
    """Maximum housing payment allowed by the binding DTI ratio.

    Returns 0.0 if existing debts already exceed the back-end allowance.
    """
    if gross_monthly_income <= 0:
        raise ValueError("income must be positive")
    if monthly_debts < 0:
        raise ValueError("monthly_debts cannot be negative")
    front_cap = front_end * gross_monthly_income
    back_cap = back_end * gross_monthly_income - monthly_debts
    return max(0.0, min(front_cap, back_cap))


@dataclass(frozen=True)
class Affordability:
    max_housing_payment: float   # total housing budget (PITI)
    max_pi_payment: float        # the principal+interest portion
    max_loan: float
    max_home_price: float        # loan + down payment
    binding_ratio: str           # "front-end" or "back-end"


def affordability(
    gross_monthly_income: float,
    monthly_debts: float,
    annual_rate: float,
    years: int,
    *,
    down_payment: float = 0.0,
    monthly_escrow: float = 0.0,   # taxes + insurance + HOA per month
    front_end: float = 0.28,
    back_end: float = 0.36,
) -> Affordability:
    """Maximum loan and home price affordable under the DTI limits."""
    front_cap = front_end * gross_monthly_income
    back_cap = back_end * gross_monthly_income - monthly_debts
    housing_budget = max(0.0, min(front_cap, back_cap))
    binding = "front-end" if front_cap <= back_cap else "back-end"

    pi_budget = max(0.0, housing_budget - monthly_escrow)
    loan = loan_from_payment(pi_budget, annual_rate, years)
    return Affordability(
        max_housing_payment=housing_budget,
        max_pi_payment=pi_budget,
        max_loan=loan,
        max_home_price=loan + down_payment,
        binding_ratio=binding,
    )


def dti_ratios(
    housing_payment: float, monthly_debts: float, gross_monthly_income: float
) -> Dict[str, float]:
    """Front-end and back-end DTI ratios for a proposed housing payment."""
    if gross_monthly_income <= 0:
        raise ValueError("income must be positive")
    return {
        "front_end": housing_payment / gross_monthly_income,
        "back_end": (housing_payment + monthly_debts) / gross_monthly_income,
    }
