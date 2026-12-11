# Peso Split
### When is a higher savings rate worth splitting a deposit?

Peso Split compares five Philippine digital banks using rates fixed on **10 December 2026**. Give each bank the same deposit, eligibility conditions, transfer pattern and number of days. The result is how many pesos you would keep after tax.

[Open the live calculator](https://matt-xyl.github.io/ph-digibank-yield-lab/), [open the offline copy](docs/index.html) from a local checkout, [read the worked example](docs/guide.html), or inspect the [dated input data](docs/data/rates.json). GitHub displays HTML files as source. Use the Pages site to run the calculator, or download the repository and open `docs/index.html`. Neither option requires installation or a bank connection.

Take 22 earning days and a qualified existing Maya customer with ₱250,000. The wallet mission costs an extra ₱100. Putting ₱100,000 in Maya and ₱150,000 in Own It yields ₱660.86 in modeled net earnings. Maya is also the best eligible single bank for this example: it yields ₱599.18 on the entire deposit. Splitting adds ₱61.68. Without the boost, the optimum puts everything in Own It. The example is not a recommendation to open or fund an account.

To limit the number of accounts you actually fund, open **Accounts & transfer counts** and choose **Maximum funded banks**. With one bank the result is the best eligible single-bank return. A cap never forces an extra bank to receive money. The default still considers every eligible bank. In the local API use the optional integer field `max_banks` (1–5).

## Branches & Major Variants

| Offline experiment | Finding |
|---|---|
| [Robust allocation](https://github.com/Matt-xyl/ph-digibank-yield-lab/tree/variant/robust-allocation) | On three synthetic rate paths, a ₱40,000/₱70,000 split raises worst-case modeled interest from ₱60.27 to ₱252.05. |
| [Transfer schedule](https://github.com/Matt-xyl/ph-digibank-yield-lab/tree/variant/transfer-schedule) | Two dated moves and ₱0.40 of fees yield ₱6.3397 in the small synthetic example; more than one schedule is optimal. |

Both branch experiments use invented accounts and rates. The historical five-bank calculator still uses the original disclosures.

## Method

For each funded account, apply the nominal rate to the money in each balance band. Multiply by earning days divided by the bank’s annual day-count basis, deduct the modeled 20% resident-individual final interest tax, then subtract fixed fees and extra mission costs.

The solver considers which accounts stay empty, which Maya profile applies and which balance bands are feasible. For each combination it funds the lower bounds first. It then fills the remaining bands in descending order of marginal after-tax rate, up to each band’s limit. Comparing the combinations gives a global optimum on integer centavos. MariBank’s higher marginal rate applies only to the money in that tier.

Different portfolios can earn exactly the same amount. For a tie, the solver prefers fewer funded accounts, then no boost, then lexicographic allocation in the displayed bank order. The static JavaScript solver uses BigInt. A separate Python implementation enumerates vertices using Fraction and compares unrounded gains and single-bank baselines.

For a historical two-bank check, take December 10–31 and ₱100 of incremental cost. On the centavo grid, putting everything in the full wallet-boost path earns strictly more than putting everything in Own It from ₱33,736.60 through ₱577,657.68. Those endpoints apply only to the single-bank comparison; they do not say when an optimal split changes. Near either end, the difference is smaller than the centavo a bank can post.

## Reproduce from a source checkout

Use Python 3.10+ and Node.js 18+ from the repository root, with no additional packages for the commands below. `python` means your Python 3 interpreter (`py -3` on many Windows installations).

```text
python validate.py
python portfolio.py
python tests/verify.py
python package.py ../Peso-Split-Pages.zip
```

The first command checks the dataset, solver references and generated offline seed. The second prints the opening example as exact fractions of a centavo. The tests compare the two implementations and check malformed inputs and loopback API behavior. The packaging command uses a fixed file list to make a deterministic static archive; it refuses to overwrite an archive with different contents. For offline use, open `docs/index.html`. The [two in-browser checks](docs/guide.html) use only the files in the archive. To try the optional local API, run `python serve.py 8124`, visit `http://127.0.0.1:8124/` and stop it with Ctrl+C. The calculator never calls the API.

## Data and limits

The five institutions are Maya, OwnBank, MariBank (formerly SeaBank), CIMB and GoTyme. The [JSON](docs/data/rates.json) links to issuer, regulator and statutory sources. The [source receipt index](docs/data/source-receipts.json) records 17 historical response hashes. Those hashes cannot establish how a law applies, whether a customer still qualifies or whether an offer is current. The repository contains no issuer images, transaction data, credentials or account statements.

The model accepts 1–22 qualifying days between December 10 and December 31, 2026. It sweeps interest without compounding. For a boost, enter only the extra cost beyond purchases you already planned. Each funded bank starts with unused transfer quotas. Transfer counts do not describe a funding or full-withdrawal schedule, and some payouts may settle later. The calculation omits age/KYC requirements, rate changes, individual tax circumstances, deposit-insurance exposure, credit risk, posting rounding and liquidity preferences. Use this dated comparison for research only; it is not financial advice.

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
