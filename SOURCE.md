# Source correction and data card | Official archive edition

The original mirror edition was too broad in saying the historical narratives could no longer be checked. The live API stopped providing them, but CFPB retains a separate [FOIA narratives archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/). The mirror run is preserved as a historical comparator. This edition trains directly on the official export.

## Provenance
- Publisher — US Consumer Financial Protection Bureau, Consumer Complaint Database. The FOIA index identifies previously published complaints and lists [Export 4, November 2022 through August 2023](https://files.consumerfinance.gov/f/documents/CCDB_Export_4_November_2022_through_August_2023.zip). Index last modified September 14, 2026.
- Observed ZIP size 115,518,181 bytes. SHA-256 547e8bdb07961861d4bacabff74fd2dd7358c04d225b492b286c37920cb39921 is calculated locally, not a publisher signature. One member, CCDB_Export_4_November_2022_through_August_2023.csv, 728,813,229 uncompressed bytes, 16 columns. Streamed to EOF with ZIP CRC verification. 987,495 data rows.
- Receipt dates from 2023-01-01 inclusive through 2023-07-01 exclusive give 598,827 rows. Requiring a nonempty narrative and product gives 234,717. The model receives narrative features only. Date controls temporal allocation and product supplies the label. No August taxonomy change falls in this window.
- CFPB's [database use statement](https://www.consumerfinance.gov/data-research/consumer-complaints/) permits anyone to use and analyze published data and build on it. The archive listing does not state a separate license. No endorsement implied. The [publication change](https://www.consumerfinance.gov/about-us/newsroom/the-cfpb-to-cease-discretionary-publication-of-complaint-narratives-and-visualizations/) concerns the live database.

## Comparison source
[BEE-spoke-data snapshot](https://huggingface.co/datasets/BEE-spoke-data/consumer-finance-complaints/tree/088cc7308d4afc2a880f2329d08e2f7a09188ec6), CC0 1.0 according to the mirror, shard 0 of 7 only. mirror.sh and mirror_fetch.py pin the original URL and SHA-256. mirror.json contains frozen aggregate results. compare.py verifies its ordered cleaned-split digest and computes overlap without reading identifiers as keys.

Eligible rows are compared as multisets of exact date, product and text tuples. For each retained split, matching uses normalized text and product within the same period. A match is content agreement, not evidence of identical individuals or record IDs. Differences can arise from archive versions, shard coverage, formatting, or different earliest duplicates. No attempt is made to identify consumers.

## Handling
Run in a private directory. The ZIP contains additional metadata and dates. The reader streams the CSV and only retains the three fields needed inside the date window. Keep .cache private, discard downloaded copies after analysis, and avoid displaying text, identifiers or learned vocabulary. Neither masks nor this cleaner guarantee de-identification. Only aggregate outputs ship. Narratives are unverified, consent-selected accounts. The results cannot establish incidence, compliance, reviewer performance or fairness across demographic groups.

## Observed overlap

| Matching unit | Both | Only in mirror | Only in official |
|---|---:|---:|---:|
| Eligible exact tuples | 47,274 | 5 | 187,443 |
| Cleaned train pairs | 24,859 | 24 | 71,538 |
| Cleaned May pairs | 5,090 | 107 | 19,265 |
| Cleaned June pairs | 5,077 | 166 | 17,686 |

Five eligible mirror tuples had no exact official match. The reason is unresolved. The two runs independently keep the earliest occurrence of each cleaned text across the window. A text first observed in June in one source can already have appeared in April in the larger source. This is one mechanism by which more cleaned June pairs can differ than eligible raw tuples. The comparison does not assume that all differences come from this mechanism.
