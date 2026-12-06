# Booly Open Labs — Ready-to-Deploy Apify Store Pay-Per-Event Actor

Monetizable **Apify Store** Actor (`USD` credit-card Pay-Per-Event pricing) that extracts live official US public-records & developer intelligence straight into structured Apify Datasets:
1. **`cpsc_recalls`** — Official US CPSC (`saferproducts.gov`) full-refund product recalls
2. **`osv_ai_cves`** — Live Google `OSV.dev` AI/ML Python supply-chain vulnerabilities (`PyTorch`, `LangChain`, `vLLM`, `LiteLLM`, `Gradio`, `MLflow`, `Transformers`, `Ray`)
3. **`sam_gov_rfps`** — Active US Federal `SAM.gov` AI/software solicitations
4. **`gsa_surplus`** — Official US Federal GSA Auctions surplus lots (vehicles, computers, equipment, filterable by US state)
5. **`auto_otd_50state`** — Statutory car dealer doc-fee caps & fair Out-The-Door (OTD) benchmarks

## 60-Second Deployment to Apify Store (Earns USD via Credit Card)
1. Sign in to [Apify Console](https://console.apify.com/actors) → **Create new** → **Link Git Repository**.
2. Paste `https://github.com/boolybmc/booly-apify-actors` → Build.
3. Open **Publication → Monetization** → enable **Pay-Per-Event** (uses `.actor/pay_per_event.json`: `$0.005/start` + `$0.002/record`) → Publish to Apify Store!

## Companion x402 Base USDC & Hosted MCP Rails
- **Hosted Streamable HTTP MCP:** `https://booly-os-private-gateway.onrender.com/mcp`
- **RapidAPI OpenAPI 3.0.3 Import Spec:** `https://booly-os-private-gateway.onrender.com/rapidapi/openapi.json`
- **x402scan (14 Live Base USDC APIs):** https://www.x402scan.com/server/66d5ad95-c2b2-4f43-9909-16e5c446ce4f
