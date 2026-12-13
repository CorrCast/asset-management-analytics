# Asset management analytics

## Mortgage and private credit research reporting

**How do you turn daily market observations into a recurring research deck?** This project consolidates market feeds in Excel, aggregates observations into comparable series and exports finished charts directly into PowerPoint for review alongside analyst commentary.

| Stage | Implementation in the research workflow |
| --- | --- |
| Collect | Bring market observations into two feed sheets and standardize the dates. |
| Consolidate | Align observations by date in a central analysis panel. Separate worksheets cover business development companies, mortgage REITs and mortgage-backed securities. |
| Analyze | Aggregate series, compare indicators and use regression calculations to study relationships across markets. |
| Chart | Maintain 39 Excel chart objects. The example export batch contains 33 numbered charts, each in PNG and EMF formats. |
| Present | The 54-slide report combines charts with commentary on funding costs, interest rate volatility, liquidity and housing risk. |

### Reproduce the chart-to-slide process

[Open the Python demonstration](research_reporting.py) · Python 3.10+

The public example uses fictional rates and a simplified calculation. The original Excel models, market feeds and research slides remain private.

```bash
python -m pip install "matplotlib>=3.6" "python-pptx>=1.0"
python research_reporting.py
```

Open **synthetic_spreads.pptx** in the working directory. The script matches 119 daily observations, subtracts the benchmark rate from the mortgage rate on each matched date, and plots six monthly averages. It passes the chart directly to PowerPoint in memory.

| Monthly average spread | Jan | Feb | Mar | Apr | May | Jun |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Basis points | 181.2 | 171.8 | 181.8 | 193.5 | 183.8 | 206.2 |
| Matched days | 20 | 20 | 19 | 19 | 22 | 19 |

**Why match dates first?** When one feed skips a day, subtracting independent monthly averages can mix different trading days. The demo excludes unmatched dates and reports how many observations support each bar.

## 5× Dow strategy in Excel

[Download the workbook builder](dow_mtd.py) · Python 3.10+ · Excel formulas and charts

**When does the model take exposure?** Each day it adds DIA’s close-to-close percentage change to a running monthly sum. A positive sum at yesterday’s close turns on 5× exposure for today. Otherwise the modeled return is zero. The balance compounds daily, while the signal uses simple addition.

The first trading day of a month still uses the prior month’s final signal. That day’s return starts the new sum. The initial partial month starts flat.

| Historical workbook snapshot | Result |
| --- | ---: |
| DIA closes, 14 Nov 2018 through 30 Oct 2026 | 2,000 |
| Days with exposure | 1,258 of 1,999 |
| Starting balance | $5,000.00 |
| Ending balance | $37,790.20 |
| Maximum peak-to-trough drawdown | **−64.68%** |

These are hypothetical gross results from the original price snapshot. The model assumes execution at the same close used to determine the next position. It excludes financing, fees, slippage, margin calls and cash interest. A 20% decline on an exposed day would wipe out the modeled balance. The historical result depends on the sample and close series.

### Build the Excel workbook

```bash
python -m pip install openpyxl XlsxWriter
python dow_mtd.py
```

Open **dow_synthetic.xlsx** for the fictional example. To use local data, run `python dow_mtd.py prices.xlsx` with a header row, Excel dates in column A and positive closing prices in B, oldest first on the active sheet. The output is **dow_local.xlsx**. Running again replaces the corresponding output. The original market data is excluded.

Columns C–G reproduce the daily return, leveraged return, monthly sum, strategy return and balance. The builder adds a running peak and drawdown in H–I plus two charts. Recalculated balances matched all 2,000 source balances to the cent.

## Distribution and pricing

Three decisions for a private credit distribution team. All firms, costs and outcomes are fictional. Each example uses the same small [Python script](distribution.py) so you can change an assumption and reproduce the results.

| Decision | Finding | Next action |
| --- | --- | --- |
| Who gets the first call? | Firm A scores 80, ahead of B at 50 | Respond to A’s information request |
| Which event deserves another test? | Roundtables cost 33% less per qualified opportunity | Repeat with comparable audiences |
| When does a fee discount pay for itself? | A 10 bp cut requires 20% more assets | Ask for a $60M commitment |

## 01 · Who gets the first call?

A sales team has time for one follow-up. The largest potential ticket belongs to a firm that has opted out. That record must drop out before scoring.

| Firm | CRM stage | Marketing activity in 30 days | External mandate | Decision |
| --- | --- | --- | --- | --- |
| A | Meeting | Webinar and information request | Fits · $5M | **80** |
| B | Diligence | None recorded | Fits · $12M | **50** |
| C | Diligence | Webinar and information request | Fits · $20M | Exclude · opted out |
| D | Inquiry | Information request | Outside strategy | Exclude |
| E | Meeting | None recorded | Unknown | Review manually |

Join the three sources on firm ID. Inquiry, meeting and diligence receive 10, 30 and 50 points respectively. A webinar adds 20 and an information request adds 30, each counted once. Ticket size breaks ties.

**What changes the decision?** Remove A’s request and the scores tie at 50. B moves ahead on ticket size. The score measures follow-up priority. It cannot tell us whether A has an 80% chance of investing.

**Testing an AI alternative.** Freeze inputs at each ranking date. Train a model on earlier cohorts to predict a new qualified meeting within 30 days. Compare meetings per 20 calls against this rule and a stage-only baseline on later cohorts. Randomize outreach within eligible groups in a pilot to check whether the model improves results beyond historical sales preferences. Keep opt-outs outside the model.

## 02 · Which event deserves another test?

Count each firm once by first source over 90 days. A qualified opportunity requires a confirmed mandate fit and an agreed diligence step.

| Channel | Spend | Leads | Meetings | Qualified | Cost per lead | Cost per qualified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Webinar | $6,000 | 180 | 18 | 4 | $33.33 | $1,500 |
| Roundtable | $9,000 | 45 | 15 | 9 | $200 | **$1,000** |

The webinar delivers four times as many leads. The roundtable generates more than twice as many qualified opportunities. At six qualified opportunities the roundtable would tie the webinar on cost efficiency.

Before expanding the budget, compare audience seniority, staff time and eventual funded assets. A curated guest list could explain the difference.

## 03 · What is a fee concession worth?

A $50M mandate at 75 basis points generates $375,000 in annual fees. Variable servicing costs of 15 bp leave **$300,000 in annual contribution**. A client asks for 65 bp on the entire balance.

| Annual fee | Net margin | Assets needed to preserve contribution |
| ---: | ---: | ---: |
| 75 bp | 60 bp | $50.00M |
| 70 bp | 55 bp | $54.55M |
| 65 bp | 50 bp | **$60.00M** |
| 60 bp | 45 bp | $66.67M |

Required assets = current assets × current net margin ÷ proposed net margin.

At unchanged assets, the discount costs $50,000 per year. At $60M, the lower fee preserves contribution if the assets remain for a full year. This assumes flat servicing rates and unchanged fixed costs. A marginal fee tier would require a different calculation.

## Run the examples

Download [distribution.py](distribution.py) and run the following with Python 3.9 or later. No packages or credentials are required.

```bash
python distribution.py
```

The script includes checks for exclusions, zero conversions and fee break-even. To reproduce the ranking reversal, remove "request" from A’s signals and update the expected ranking in the assertion to put B first.
