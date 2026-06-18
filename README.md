# Mortgage Affordability

[![tests](https://github.com/ayondey47/mortgage-affordability/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/mortgage-affordability/actions/workflows/tests.yml)

A dependency-free mortgage **affordability** calculator. It works backward from
your income and the standard **debt-to-income (DTI)** limits to the housing
payment, loan amount, and home price you qualify for — and tells you which ratio
is the binding constraint.

- **Front-end (28%)**: housing payment ÷ gross monthly income
- **Back-end (36%)**: (housing + other debts) ÷ gross monthly income

(Complements a payment/amortization calculator, which goes the other
direction — this one starts from income.)

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/mortgage-affordability.git
cd mortgage-affordability
```

## Usage

```bash
python cli.py --income 8000 --debts 500 --rate 0.065 --years 30 \
              --down 50000 --escrow 400
```

```
Max housing payment (PITI): 2,240.00/mo
  of which P&I:             1,840.00/mo
Max loan amount:            291,107.91
Max home price:             341,107.91
Binding ratio:              front-end
Resulting DTI: front 28.0%, back 34.2%
```

`--income` is **monthly** gross; `--escrow` is monthly taxes + insurance + HOA;
`--front`/`--back` override the default 0.28 / 0.36 limits.

## Library use

```python
from mortgagekit import affordability, max_payment_from_dti, dti_ratios

a = affordability(gross_monthly_income=8000, monthly_debts=500,
                  annual_rate=0.065, years=30, down_payment=50_000,
                  monthly_escrow=400)
a.max_loan, a.max_home_price, a.binding_ratio

max_payment_from_dti(10_000, monthly_debts=1500)   # 2100 (back-end binds)
dti_ratios(2000, 500, 8000)                        # {'front_end': 0.25, 'back_end': 0.3125}
```

The affordable payment is whichever DTI limit binds; escrow is carved out of the
budget before the principal+interest loan amount is computed.

## Tests

```bash
python -m pytest
```

13 tests cover the known P&I payment (1199.10) and its loan inverse, front-end
vs. back-end binding, the never-negative floor, loan/price computation, escrow
reducing the loan, the DTI ratios, and that the binding ratio equals its limit
at max affordability.

## License

MIT — see [LICENSE](LICENSE).
