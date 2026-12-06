# US Public Records, GSA Surplus, CPSC Recalls, SAM.gov RFPs & AI CVEs

Extract clean, structured JSON/CSV/Excel datasets from **5 official US public-records & developer intelligence feeds** with **zero external API keys required**.

## Supported Feeds (`mode`)

1. **`cpsc_recalls`** — Official US CPSC (`saferproducts.gov`) consumer product recalls, including remedy type (`Refund`, `Repair`, `Replace`) and `full_refund_likely` flags.
2. **`osv_ai_cves`** — Live Google `OSV.dev` supply-chain vulnerability advisories across core Python AI/ML packages (`torch`, `transformers`, `langchain`, `vllm`, `litellm`, `gradio`, `mlflow`, `ray`).
3. **`sam_gov_rfps`** — Active US Federal `SAM.gov` AI & software contract solicitations with solicitation numbers, response deadlines, and official notice links.
4. **`gsa_surplus`** — Live US Federal GSA Auctions surplus lots (vehicles, electronics, equipment) filterable by 2-letter US state (`stateFilter`).
5. **`auto_otd_50state`** — Statutory car dealer documentation-fee caps, state sales tax rates, fair Out-The-Door (OTD) prices, and estimated dealer junk-fee overcharges across US states.

## Input Example

```json
{
  "mode": "cpsc_recalls",
  "maxItems": 25,
  "stateFilter": "OH",
  "askingPriceUsd": 25000
}
```

## Output Example (Dataset Item)

```json
{
  "feed": "cpsc_recalls",
  "recall_number": "26-104",
  "title": "Portable Power Bank Recalled Due to Fire and Burn Hazards",
  "recall_date": "2026-11-18",
  "remedy": "Refund",
  "full_refund_likely": true,
  "url": "https://www.cpsc.gov/Recalls",
  "fetched_at": "2026-12-06T22:00:00+00:00"
}
```

## Why Use This Actor?
- **Official Public APIs Only:** Fast, reliable structured extraction directly from `saferproducts.gov`, `api.osv.dev`, `sam.gov`, `api.gsa.gov`, and verified statutory state tax/doc-fee tables.
- **AI-Agent & MCP Ready:** Full Apify Input Schema, Output Schema, and Dataset Schema with typed columns and direct clickable source URLs.
- **Pay-Per-Event Pricing:** Only pay for the exact structured records extracted into your Dataset.
