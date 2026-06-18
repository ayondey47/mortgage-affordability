import pytest

from mortgagekit import (
    monthly_payment, loan_from_payment, max_payment_from_dti,
    affordability, dti_ratios,
)


def test_monthly_payment_known():
    # $200k, 6% (0.5%/mo), 30y => ~1199.10.
    assert monthly_payment(200000, 0.06, 30) == pytest.approx(1199.10, abs=0.01)


def test_monthly_payment_zero_rate():
    # $120k, 0%, 10y => 120000/120 = 1000.
    assert monthly_payment(120000, 0.0, 10) == pytest.approx(1000.0)


def test_payment_loan_inverse():
    pmt = monthly_payment(250000, 0.065, 30)
    assert loan_from_payment(pmt, 0.065, 30) == pytest.approx(250000, abs=0.01)


def test_loan_from_payment_zero_rate():
    assert loan_from_payment(1000, 0.0, 10) == pytest.approx(120000)


def test_max_payment_front_end_binds():
    # Income 10000, no debts: front 0.28*10000=2800, back 0.36*10000=3600.
    # Front binds (smaller).
    assert max_payment_from_dti(10000, 0) == pytest.approx(2800)


def test_max_payment_back_end_binds():
    # Income 10000, debts 1500: back = 3600-1500 = 2100 < front 2800.
    assert max_payment_from_dti(10000, 1500) == pytest.approx(2100)


def test_max_payment_never_negative():
    # Debts exceed back-end allowance.
    assert max_payment_from_dti(5000, 5000) == 0.0


def test_affordability_binding_ratio():
    a = affordability(10000, 0, 0.06, 30)
    assert a.binding_ratio == "front-end"
    a2 = affordability(10000, 1500, 0.06, 30)
    assert a2.binding_ratio == "back-end"


def test_affordability_loan_and_price():
    a = affordability(10000, 0, 0.06, 30, down_payment=50000)
    # Housing budget 2800 (front), all P&I (no escrow).
    expected_loan = loan_from_payment(2800, 0.06, 30)
    assert a.max_loan == pytest.approx(expected_loan)
    assert a.max_home_price == pytest.approx(expected_loan + 50000)


def test_escrow_reduces_loan():
    no_escrow = affordability(10000, 0, 0.06, 30)
    with_escrow = affordability(10000, 0, 0.06, 30, monthly_escrow=400)
    assert with_escrow.max_pi_payment == pytest.approx(no_escrow.max_pi_payment - 400)
    assert with_escrow.max_loan < no_escrow.max_loan


def test_dti_ratios():
    r = dti_ratios(2000, 500, 8000)
    assert r["front_end"] == pytest.approx(0.25)
    assert r["back_end"] == pytest.approx(2500 / 8000)


def test_resulting_dti_matches_limit():
    # At max affordability the binding ratio should equal its limit.
    a = affordability(10000, 0, 0.06, 30)
    r = dti_ratios(a.max_housing_payment, 0, 10000)
    assert r["front_end"] == pytest.approx(0.28)


def test_validation():
    with pytest.raises(ValueError):
        monthly_payment(200000, 0.06, 0)
    with pytest.raises(ValueError):
        max_payment_from_dti(0, 100)
    with pytest.raises(ValueError):
        dti_ratios(2000, 500, 0)
