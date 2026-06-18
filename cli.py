#!/usr/bin/env python3
"""Command-line interface for mortgagekit.

    python cli.py --income 8000 --debts 500 --rate 0.065 --years 30 \
        --down 50000 --escrow 400
"""
import argparse

from mortgagekit import affordability, dti_ratios, monthly_payment


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Mortgage affordability calculator.")
    parser.add_argument("--income", type=float, required=True, help="gross MONTHLY income")
    parser.add_argument("--debts", type=float, default=0.0, help="other monthly debt payments")
    parser.add_argument("--rate", type=float, required=True, help="annual rate, e.g. 0.065")
    parser.add_argument("--years", type=int, default=30)
    parser.add_argument("--down", type=float, default=0.0, help="down payment")
    parser.add_argument("--escrow", type=float, default=0.0,
                        help="monthly taxes + insurance + HOA")
    parser.add_argument("--front", type=float, default=0.28, help="front-end DTI limit")
    parser.add_argument("--back", type=float, default=0.36, help="back-end DTI limit")
    args = parser.parse_args(argv)

    a = affordability(args.income, args.debts, args.rate, args.years,
                      down_payment=args.down, monthly_escrow=args.escrow,
                      front_end=args.front, back_end=args.back)
    print(f"Max housing payment (PITI): {a.max_housing_payment:,.2f}/mo")
    print(f"  of which P&I:             {a.max_pi_payment:,.2f}/mo")
    print(f"Max loan amount:            {a.max_loan:,.2f}")
    print(f"Max home price:             {a.max_home_price:,.2f}")
    print(f"Binding ratio:              {a.binding_ratio}")

    ratios = dti_ratios(a.max_housing_payment, args.debts, args.income)
    print(f"Resulting DTI: front {ratios['front_end']*100:.1f}%, "
          f"back {ratios['back_end']*100:.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
