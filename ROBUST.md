# Two-account maximin allocation

On a synthetic ₱110,000 deposit for 20 days, maximizing the ordinary case puts everything in A. That split earns only ₱60.27 in its worst supplied case. The maximin split puts ₱40,000 in A and ₱70,000 in B, raising the worst modeled gain to ₱252.05. These are exact rational amounts rounded **only for display**. No real bank, promotion or rate forecast is represented.

| Synthetic case | A annual net rate | B annual net rate |
|---|---:|---:|
| Ordinary | 7% | 4% |
| A holds | 8% | 2% |
| B holds | 1% | 6% |

### What is optimized

A split is chosen **before** the case is known. It maximizes the minimum modeled net earnings over this finite list, not expected earnings. No probabilities are assumed, and a case worse than the ones supplied is not covered. Take annual rates as flat, after-tax and simple on a 365-day basis; deduct an optional fixed expense for each funded account from the earnings, not the principal. Caps and balances are integer centavos. Together the accounts must hold the entire deposit. Equals favor fewer funded accounts, then more in A.

For any fixed set of active accounts, each case defines a line in A's balance; their pointwise minimum is piecewise linear. Its integer-grid maximum occurs at an interval endpoint or adjacent to a crossing. The solver checks floor/ceiling neighbors of every line intersection and both single-account endpoints, so it also handles fees at activation. With s cases there are at most O(s²) candidate splits and O(s³) straightforward evaluations, independent of deposit size. The two-account flat-rate model does **not** extend the main five-bank optimizer to uncertain tiered rates.

### Reproduce

`python robust_allocation.py` prints both splits. `python -m unittest discover -s tests -p "test_*.py" -v` checks direct exhaustive enumeration on 160 tiny scenarios including infeasibility, ties, fees and caps. A one-case experiment agrees with the original portfolio oracle when both are given identical synthetic flat terms. Historical calculator below; its dated issuer assumptions were not changed.
