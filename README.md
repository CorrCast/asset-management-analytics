# Asset management analytics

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
