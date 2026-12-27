# Smart Complaint Router | Official archive edition
Yojak Choubisa · AI-assisted study. OpenAI Codex generated code, ran the experiments and drafted the materials. No affiliation with CFPB.

**[Open the live report](https://yojakdev.github.io/smart-complaint-router/report.html)** or open `report.html` locally. The report works offline. Its score-cutoff explorer compares saved May validation and June held-out diagnostics without changing the locked policy. Scroll wide tables horizontally on phones. The one-page interview.html and HINGLISH.md explain how to defend the decisions.

## Source correction
Historical narratives remain available from the [official CFPB FOIA archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/) despite their removal from the live database. Export 4 is now the primary source in this separate edition. The previous mirror results remain frozen in mirror.json. See SOURCE.md for checksums, terms and overlap definitions.

## What the experiment asks
Can published text suggest a missing product or flag a mismatch? Recorded product is a proxy for a queue. It can reflect consumer choices and label noise. Predicting it does not prove correct assignment to a particular team.

Of 598,827 records received January–June 2023, 234,717 had text and a label. After removing texts under ten cleaned tokens and later normalized exact repeats, 143,515 remained. Nine product labels match the mirror taxonomy. Dates control the split. Only the narrative enters the classifier. The issue hierarchy, metadata and outcomes are excluded. The vocabulary, IDF, class weights and majority label are learned on January–April only.

| Measure | Mirror shard | Official export |
|---|---:|---:|
| Training / May / June | 24,883 / 5,197 / 5,243 | 96,397 / 24,355 / 22,763 |
| Majority macro F1 | .085872 | 0.080537 |
| Majority accuracy | 62.98% | 56.84% |
| TF-IDF + balanced logistic macro F1 | .704363 | 0.730147 |
| All-case accuracy | 83.06% | 82.60% |
| May-selected cutoff | .55 | 0.65 |
| June coverage | 83.62% | 79.44% |
| June automatic precision | 89.28% | 89.99% |
| Wrong automatic / review | 470 / 859 | 1,811 / 4,680 |

The policy maximizes May coverage with ≥100 accepted and ≥90% correct. It accepted 19,741 in May with 90.49% precision. June had 18,083 automatic suggestions, 16,272 correct. Their precision interval was 89.54%–90.41% (approximate 95% Wilson). At the old .55 cutoff the official model would cover 87.10% at 87.63% precision. This is a diagnostic, with no June retuning.

Macro F1 changed by +0.0258. Both the fitted model and evaluation sample changed. Only 5,077 cleaned June text/product pairs overlap. The difference cannot isolate the effect of more training examples. No claim of independent replication on a new time period is warranted.

The largest unrestricted confusion was Credit reporting, credit repair services, or other personal consumer reports → Debt collection (858). Automatic student-loan suggestions were correct 132 of 174 times (95% interval 68.99%–81.62%). Keep human triage. Test per-queue rules on fresh months and measure reviewer load before automation. Templates can recur, Wilson intervals assume independence, and no reviewer or demographic outcomes were observed.

## Reproduce
From this directory on Linux with Python 3.12, Bash and curl. Allow several GB RAM and network access on the first run. Only aggregates are bundled. Source files stay under .cache.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python router.py
    python compare.py
    python -m unittest -v

router.py downloads the official ZIP, checks it and rebuilds metrics.json and report.html. compare.py additionally downloads the pinned 121 MiB mirror shard, verifies both cleaned digests and regenerates comparison.json. It does not refit the original mirror classifier. To reproduce the mirror fit separately, run the original mirror package. analysis.ipynb reads aggregates by default in a Jupyter Python kernel with these packages. REFIT=True reruns the official pipeline.

Optional browser check with playwright==1.62.0 and Chromium installed via playwright install chromium --only-shell or ROUTER_CHROMIUM pointing to a compatible executable. Run python smoke.py. It executes notebook cells and checks the HTML at two widths plus one-page printing. The report's coverage by true product uses sent/total. The nested auto.coverage field instead measures incoming automatic queue size divided by all test cases.
