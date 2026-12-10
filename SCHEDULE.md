# When a transfer today constrains tomorrow

On a synthetic ₱500 opening balance, B offers the better rate in the first 30 days, then A leads for the next 30. Although ₱200 can be moved on day one, the solver returns an optimal schedule that moves only **₱100 to B**, then **₱100 back to A**, the maximum return transfer. A dated ₱50 external deposit arrives in A before the second move. After two ₱0.20 fees, the model earns **₱6.3397**. The optimum is not unique: moving any amount from ₱100 through ₱200 on day one, then returning ₱100, earns exactly the same total. The first and second intervals have equal length and opposite rate spreads, so the extra amount earns in the first interval exactly what it gives up in the second. The tie rule selects the largest ending A balance. Account names A/B and rates in this experiment are fictional.

| Decision date | Earning interval | A / B annual net rates | Maximum transfer | External cash flow into A |
|---|---|---|---:|---:|
| 2026-01-01 | up to but not including Jan 31 | 1% / 12% | ₱200 | ₱0 |
| 2026-01-31 | up to but not including Mar 2 | 12% / 1% | ₱100 | +₱50 |

### Cash and timing conventions

Only scheduled decision dates permit one optional transfer. External cash flows enter **A first** on each date; a withdrawal must already be covered there. A move conserves principal, with integer-centavo balances and a fee billed to a separate expense ledger for each **nonzero** move. Interest is simple on 365 days, swept separately, and never compounded. Net gain is accumulated interest less fees. The rates, future deposits and move caps are known perfectly; this is a finite planning example, not a real transfer service.

For each decision date and possible post-transfer A balance the dynamic program stores the best net gain and the number of moves; B follows from principal conservation. Forward and backward sliding maxima select the best predecessor within the cap. The no-move state is separate so it pays no fee. Ties favor fewer moves, then larger ending A, and larger predecessor A when necessary. The resulting schedule includes a conservation witness for each date. Runtime is O(dP) and path reconstruction uses O(dP) memory for d dates and maximum P centavos. The reference implementation explicitly limits the grid to **₱2,000 and 24 dates**, for an auditable small-case experiment rather than production-size banking.

### Reproduce

`python transfer_schedule.py` prints the dated ledger. Run `python -m unittest discover -s tests -p "test_*.py" -v` for 100 independent tiny path enumerations, fee handling, one-period reduction, infeasibility and exact conservation. With no fee or transfer constraint and a single earning interval, the solution reduces to funding the higher flat rate. The historical five-bank calculator below still uses the original fixed snapshot, not this synthetic schedule.
