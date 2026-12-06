"""Booly Open Labs — Apify Store Pay-Per-Event Public Intelligence Actor (Official US Gov + OSV.dev + 50-State Auto OTD)."""
from __future__ import annotations

import asyncio
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

STATE_DOC_CAPS: dict[str, tuple[float | None, float]] = {
    "OH": (250.0, 5.75), "CA": (85.0, 7.25), "NY": (175.0, 4.0), "TX": (225.0, 6.25),
    "PA": (464.0, 6.0), "MI": (260.0, 6.0), "IL": (358.03, 6.25), "IN": (245.0, 7.0),
    "MN": (275.0, 6.875), "WA": (200.0, 6.8), "OR": (250.0, 0.5), "MD": (800.0, 6.0),
    "FL": (None, 6.0), "GA": (None, 6.6), "NC": (None, 3.0), "VA": (None, 4.15),
}

AI_OSV_PACKAGES = ["langchain", "torch", "vllm", "litellm", "gradio", "mlflow", "transformers", "ray"]


def _http_json(url: str, *, method: str = "GET", body: dict[str, Any] | None = None, timeout: float = 15.0) -> Any:
    hdrs = {"User-Agent": "booly-apify-actor/1.0", "Accept": "application/json"}
    data = json.dumps(body).encode("utf-8") if body is not None else None
    if data is not None:
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def fetch_cpsc_recalls(max_items: int = 25) -> list[dict[str, Any]]:
    """Fetch official US CPSC product recalls from saferproducts.gov REST API."""
    url = "https://www.saferproducts.gov/RestWebServices/Recall?format=json&RecallDateStart=2025-01-01"
    raw = _http_json(url)
    out: list[dict[str, Any]] = []
    for item in (raw if isinstance(raw, list) else [])[:max_items]:
        rems = item.get("Remedies") or []
        rem_txt = "; ".join(str(r.get("Name") or "") for r in rems if isinstance(r, dict))
        out.append({
            "feed": "cpsc_recalls",
            "recall_number": item.get("RecallNumber"),
            "title": item.get("Title"),
            "recall_date": str(item.get("RecallDate") or "")[:10],
            "remedy": rem_txt or "See CPSC notice",
            "full_refund_likely": "refund" in rem_txt.lower(),
            "url": item.get("URL") or "https://www.cpsc.gov/Recalls",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        })
    return out


def fetch_osv_ai_cves(max_items: int = 25) -> list[dict[str, Any]]:
    """Fetch live Google OSV.dev supply-chain vulnerabilities across major AI/ML PyPI packages."""
    queries = [{"package": {"name": p, "ecosystem": "PyPI"}} for p in AI_OSV_PACKAGES]
    data = _http_json("https://api.osv.dev/v1/querybatch", method="POST", body={"queries": queries})
    out: list[dict[str, Any]] = []
    for pkg, res in zip(AI_OSV_PACKAGES, data.get("results") or []):
        for v in (res.get("vulns") or [])[: max(1, max_items // len(AI_OSV_PACKAGES) + 2)]:
            vid = str(v.get("id") or "")
            out.append({
                "feed": "osv_ai_cves",
                "package": pkg,
                "advisory_id": vid,
                "modified": v.get("modified"),
                "url": f"https://osv.dev/vulnerability/{vid}",
                "fetched_at": datetime.now(timezone.utc).isoformat(),
            })
            if len(out) >= max_items:
                return out
    return out


def fetch_sam_gov_rfps(max_items: int = 25) -> list[dict[str, Any]]:
    """Fetch active US Federal SAM.gov AI/software solicitations via public search endpoint."""
    url = "https://sam.gov/api/prod/sgs/v1/search/?index=opp&page=0&sort=-modifiedDate&size=25&mode=search&is_active=true&q=artificial+intelligence+software"
    data = _http_json(url)
    hits = ((data.get("_embedded") or {}).get("results") or []) if isinstance(data, dict) else []
    out: list[dict[str, Any]] = []
    for h in hits[:max_items]:
        oid = str(h.get("_id") or "")
        out.append({
            "feed": "sam_gov_rfps",
            "notice_id": oid,
            "title": h.get("title"),
            "solicitation_number": h.get("solicitationNumber"),
            "response_date": h.get("responseDate"),
            "url": f"https://sam.gov/opp/{oid}/view" if oid else "https://sam.gov",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        })
    return out


def fetch_gsa_surplus(max_items: int = 25, state_filter: str = "") -> list[dict[str, Any]]:
    """Fetch live US Federal GSA Auctions surplus lots via official public JSON API."""
    url = "https://api.gsa.gov/assets/gsaauctions/v2/auctions?api_key=DEMO_KEY&format=JSON"
    data = _http_json(url)
    rows = data.get("Results") or [] if isinstance(data, dict) else []
    st = state_filter.strip().upper()[:2]
    out: list[dict[str, Any]] = []
    for r in rows:
        loc_st = str(r.get("propertyState") or "").strip().upper()
        if st and loc_st != st:
            continue
        out.append({
            "feed": "gsa_surplus",
            "lot_id": r.get("lotNo") or r.get("saleNo"),
            "title": r.get("itemName"),
            "state": loc_st,
            "city": r.get("propertyCity"),
            "high_bid_usd": float(r.get("highBidAmount") or 0.0),
            "close_date": r.get("aucEndDt"),
            "url": r.get("itemDescURL") or "https://gsaauctions.gov",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        })
        if len(out) >= max_items:
            break
    return out


def compute_auto_otd_records(state_filter: str = "OH", asking_price: float = 25000.0) -> list[dict[str, Any]]:
    """Compute statutory dealer doc-fee caps & fair Out-The-Door (OTD) benchmarks."""
    st = state_filter.strip().upper()[:2]
    targets = [(st, STATE_DOC_CAPS[st])] if st in STATE_DOC_CAPS else list(STATE_DOC_CAPS.items())
    out: list[dict[str, Any]] = []
    for code, (cap, tax) in targets:
        legal_doc = cap if cap is not None else 350.0
        quoted_otd = round((asking_price + 699.0 + 1295.0) * (1.0 + tax / 100.0) + 45.0, 2)
        fair_otd = round((asking_price + legal_doc) * (1.0 + tax / 100.0) + 45.0, 2)
        out.append({
            "feed": "auto_otd_50state",
            "state": code,
            "asking_price_usd": asking_price,
            "statutory_doc_cap_usd": cap,
            "base_tax_pct": tax,
            "fair_otd_usd": fair_otd,
            "junk_overcharge_vs_typical_usd": round(max(0.0, quoted_otd - fair_otd), 2),
            "calculator_url": "https://boolybmc.github.io/booly-geo-hub/states/",
        })
    return out


def run_extraction(actor_input: dict[str, Any]) -> list[dict[str, Any]]:
    mode = str(actor_input.get("mode") or "cpsc_recalls").strip()
    max_items = max(1, min(200, int(actor_input.get("maxItems") or 25)))
    raw_st = actor_input.get("stateFilter"); state = ("OH" if raw_st is None else str(raw_st)).strip()
    ask = float(actor_input.get("askingPriceUsd") or 25000.0)
    if mode == "cpsc_recalls":
        return fetch_cpsc_recalls(max_items=max_items)
    if mode == "osv_ai_cves":
        return fetch_osv_ai_cves(max_items=max_items)
    if mode == "sam_gov_rfps":
        return fetch_sam_gov_rfps(max_items=max_items)
    if mode == "gsa_surplus":
        return fetch_gsa_surplus(max_items=max_items, state_filter=state)
    if mode == "auto_otd_50state":
        return compute_auto_otd_records(state_filter=state, asking_price=ask)
    raise ValueError(f"Unsupported mode: {mode}")


async def main() -> None:
    try:
        from apify import Actor
    except ImportError:
        # Standalone local CLI fallback
        rows = run_extraction({"mode": os.environ.get("ACTOR_MODE", "auto_otd_50state")})
        print(json.dumps(rows[:5], indent=2))
        return

    async with Actor:
        inp = await Actor.get_input() or {}
        if hasattr(Actor, "charge"):
            try:
                await Actor.charge("actor-start")
            except Exception:
                pass
        rows = run_extraction(inp)
        for row in rows:
            await Actor.push_data(row)
            if hasattr(Actor, "charge"):
                try:
                    await Actor.charge("record-extracted")
                except Exception:
                    pass


if __name__ == "__main__":
    asyncio.run(main())
