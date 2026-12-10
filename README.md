# Peso Split
### When is a higher savings rate worth splitting a deposit?

A Philippine digital-bank research tool for a fixed **10 December 2026** rate snapshot. Compare five banks on the same deposit, eligibility, transfer pattern and number of days. The model compares **after-tax pesos**, not headline percentages.

**[Open the live calculator](https://matt-xyl.github.io/ph-digibank-yield-lab/)**, [open the offline copy](docs/index.html) from a local checkout, **[read the worked example](docs/guide.html)**, or browse the **[dated input data](docs/data/rates.json)**. GitHub’s file view displays HTML as source; open the Pages site or download the repository and open `docs/index.html`. No installation or account connection is required.

Over 22 earning days, suppose a qualified existing Maya customer has ₱250,000 and the wallet mission costs ₱100 extra. Keeping ₱100,000 in Maya and ₱150,000 in Own It models ₱660.86 of total net earnings. Keeping the entire deposit at the best eligible single bank, Maya, models ₱599.18. **The difference is ₱61.68.** Remove the boost and Own It takes the whole deposit. This is not a recommendation to open or fund an account.

## Branches & Major Variants

| Offline experiment | Finding |
|---|---|
| [Robust allocation](https://github.com/Matt-xyl/ph-digibank-yield-lab/tree/variant/robust-allocation) | On three synthetic rate paths, a ₱40,000/₱70,000 split raises worst-case modeled interest from ₱60.27 to ₱252.05. |
| [Transfer schedule](https://github.com/Matt-xyl/ph-digibank-yield-lab/tree/variant/transfer-schedule) | Two dated moves and ₱0.40 of fees yield ₱6.3397 in the small synthetic example; more than one schedule is optimal. |

These experiments use invented rates and accounts. They are not new disclosures for the five-bank historical calculator.

## Method

- Count pesos at the margin. For each funded account, integrate the nominal rate over its balance bands, multiply by earning days divided by its own annual day-count basis, deduct the modeled 20% resident-individual final interest tax, then subtract the specified fixed fees and incremental mission cost.
- Enumerate inactive accounts, alternative Maya profiles and feasible band combinations. Within each combination fund its lower bounds then allocate remaining capital in descending marginal after-tax rate until a band ends. Comparing all combinations yields a global optimum on integer centavos. A higher MariBank marginal tier is not treated as a rate on the entire deposit.
- Prefer fewer accounts and then no boost when exact net earnings tie. The final deterministic tie-break is lexicographic allocation in the displayed bank order. Different portfolios may produce the same exact result. The static JavaScript solver uses BigInt; a separate Python vertex enumeration uses Fraction and compares unrounded gains and single-bank baselines.
- Historical two-bank check: over December 10–31 and at ₱100 incremental cost, putting everything in the full wallet-boost path strictly beats putting everything in Own It from ₱33,736.60 through ₱577,657.68 on the centavo grid. These are **single-bank comparison boundaries**, not general optimizer cutoffs; near the endpoints the difference is smaller than a centavo of bank posting precision.

## Reproduce from a source checkout

Use Python 3.10+ and Node.js 18+ from the repository root, with no additional packages for the commands below. `python` means your Python 3 interpreter (`py -3` on many Windows installations).

```text
python validate.py
python portfolio.py
python tests/verify.py
python package.py ../Peso-Split-Pages.zip
```

The first checks the canonical dataset, solver references and generated offline seed; the second emits the opening example’s exact rational values (in centavos). The test suite compares the independent implementations, malformed inputs and loopback API behavior. The last command builds a deterministic static archive from an exact file allowlist and refuses to overwrite a different archive. To preview without any network, open `docs/index.html`; the [two in-browser checks](docs/guide.html) use only files inside the archive. For an optional local API, run `python serve.py 8124`, visit `http://127.0.0.1:8124/` and stop it with Ctrl+C. The application itself never calls that API.

## Data and limits

The five institutions are Maya, OwnBank, MariBank (formerly SeaBank), CIMB and GoTyme. The [JSON](docs/data/rates.json) includes the issuer, regulator and statutory links used for the inputs. The [source receipt index](docs/data/source-receipts.json) provides 17 historical response hashes; hashes do not establish legal interpretation, continuing eligibility or a current offer. No issuer images, transaction data, credentials or account statements are distributed.

Only 1–22 qualifying days between December 10 and December 31, 2026 are modeled. Interest is swept, not compounded. The user supplies the incremental cost of obtaining a boost, not the face value of otherwise planned purchases. Transfer counts are per funded bank with unused quotas, not a funding or full-withdrawal schedule; some payouts can settle later. Age/KYC requirements, changing rates, individual tax circumstances, deposit-insurance exposure, credit risk, posting rounding and liquidity preferences are not modeled. **This is a dated research comparison, not financial advice.**

To review a new snapshot, check the underlying primary disclosures before editing the JSON. Regenerate `docs/rates.js` with `python validate.py --build`, reconcile every fixed date and worked example, then rerun all tests and independently review the actual web and PNG outputs. Do not roll dates or rates forward automatically.

## Files to start with

| File | Role |
| --- | --- |
| [docs/index.html](docs/index.html) | Offline and static-hosting entry point |
| [docs/guide.html](docs/guide.html) | A browser-only verification with two hand-computable cases |
| [docs/solver.js](docs/solver.js) | Exact integer portfolio search |
| [portfolio.py](portfolio.py) | Independent fractional vertex oracle |
| [tests/verify.py](tests/verify.py) | Deterministic differential and refusal checks |
| [package.py](package.py) | Reproducible, allowlisted static bundle builder |
