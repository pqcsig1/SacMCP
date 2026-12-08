"""Protocol catalog loading, search, and selection scoring.

Data lives in data/protocols.json and data/security_guidance.json. All functions
are pure reads over those files so tools and resources stay stateless.
"""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROTOCOLS_FILE = DATA_DIR / "protocols.json"
GUIDANCE_FILE = DATA_DIR / "security_guidance.json"

# Keyword groups used to infer protocol intent from free-text use cases.
KIND_KEYWORDS: dict[str, list[str]] = {
    "commerce": [
        "checkout",
        "cart",
        "commerce",
        "order",
        "catalog",
        "refund",
        "discount",
        "fulfillment",
        "shopping",
        "purchase",
        "buy",
    ],
    "payment": [
        "payment",
        "monetize",
        "monetization",
        "charge",
        "settle",
        "settlement",
        "micropayment",
        "usdc",
        "stablecoin",
        "paid",
        "inference",
        "gateway",
        "gateways",
    ],
    "trust": ["trust", "risk", "fraud", "reputation", "signal"],
    "agentic": ["tool", "tools", "integration", "context", "assistant"],
    "communication": ["agent-to-agent", "interoperability", "orchestration", "a2a", "delegation"],
}

SPONSOR_TOKENS = ("openai", "stripe", "meta", "google", "forter", "coinbase", "vendor-neutral")

# Short function words match almost every protocol summary and only add noise to overlap scoring.
STOPWORDS = frozenset(
    {"for", "with", "and", "the", "my", "our", "your", "into", "over", "per", "via", "that", "this", "using", "use"}
)


@lru_cache(maxsize=2)
def _load_json(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_protocols() -> list[dict[str, Any]]:
    """Return every protocol in the catalog."""
    return _load_json(PROTOCOLS_FILE)["protocols"]


def load_guidance() -> dict[str, Any]:
    """Return the security guidance document."""
    return _load_json(GUIDANCE_FILE)


def get_protocol(protocol_id: str) -> dict[str, Any] | None:
    """Return one protocol by id, or None if the id is unknown."""
    pid = protocol_id.strip().lower()
    return next((p for p in load_protocols() if p["id"] == pid), None)


def get_protocol_summary(protocol: dict[str, Any]) -> dict[str, Any]:
    """Return a compact, agent-facing view of a protocol."""
    return {
        "id": protocol["id"],
        "name": protocol["name"],
        "abbreviation": protocol["abbreviation"],
        "kind": protocol["kind"],
        "summary": protocol["summary"],
        "surface": protocol["surface"],
        "discovery": protocol["discovery"],
        "payment_auth": protocol["payment_auth"],
        "signed_requests": protocol["signed_requests"],
        "best_for": protocol["best_for"],
        "integration_complexity": protocol["integration_complexity"],
        "spec_repo": protocol["spec_repo"],
    }


def _tokens(text: str) -> set[str]:
    return {t for t in text.lower().replace("/", " ").replace("-", " ").split() if len(t) > 2 and t not in STOPWORDS}


def _searchable_text(protocol: dict[str, Any]) -> str:
    parts = [
        protocol["name"],
        protocol["summary"],
        *protocol["surface"],
        *protocol["best_for"],
        protocol["discovery"],
        protocol["payment_auth"],
        protocol["signed_requests"],
    ]
    return " ".join(parts).lower()


def search_protocols(query: str) -> list[dict[str, Any]]:
    """Rank protocols against a free-text query by weighted keyword overlap."""
    if not query.strip():
        return [
            {"protocol": get_protocol_summary(p), "score": 0, "reasons": ["no query: full catalog"]}
            for p in load_protocols()
        ]
    query_tokens = _tokens(query)
    query_lower = query.lower()
    results = []
    for protocol in load_protocols():
        text = _searchable_text(protocol)
        reasons = [f"matched '{token}'" for token in sorted(query_tokens) if token in text]
        score = len(reasons)
        if protocol["abbreviation"].lower() in query_lower:
            score += 3
            reasons.append(f"explicit mention of {protocol['abbreviation']}")
        if score:
            results.append({"protocol": get_protocol_summary(protocol), "score": score, "reasons": reasons})
    results.sort(key=lambda r: r["score"], reverse=True)
    return results


def score_protocols(use_case: str, requirements: str = "") -> list[dict[str, Any]]:
    """Score protocols for a use case: the five-second decision aid.

    Combines intent inferred from keywords, use-case overlap with protocol fields,
    and hard requirement signals (signing, discovery style, payment rails, ecosystem).
    """
    text = f"{use_case} {requirements}".lower()
    req = requirements.lower()
    intent_kinds = {kind for kind, keywords in KIND_KEYWORDS.items() if any(k in text for k in keywords)}
    signing_required = any(s in req for s in ("signed", "signature", "jws", "rfc 9421", "integrity"))

    scored = []
    for protocol in load_protocols():
        score = 0
        reasons: list[str] = []
        if protocol["kind"] in intent_kinds:
            score += 3
            reasons.append(f"kind match: {protocol['kind']}")
        body = _searchable_text(protocol)
        overlap = sorted(t for t in _tokens(use_case) if t in body)
        if overlap:
            score += min(len(overlap), 5)
            reasons.append("use-case overlap: " + ", ".join(overlap))
        if signing_required:
            signed = protocol["signed_requests"].lower()
            if signed.startswith(("yes", "signed")) or "rfc 9421" in signed or "jws" in signed:
                score += 2
                reasons.append(f"signed requests: {protocol['signed_requests']}")
            elif signed.startswith("optional"):
                score += 1
                reasons.append("signed requests: optional")
        if (
            any(s in req for s in ("well-known", "discover", "discovery"))
            and "well-known" in protocol["discovery"].lower()
        ):
            score += 2
            reasons.append(f"standardized discovery: {protocol['discovery']}")
        if any(s in req for s in ("rail", "external", "any rail")) and "external" in protocol["payment_auth"].lower():
            score += 2
            reasons.append("external payment rail")
        if (
            any(s in req for s in ("on-chain", "onchain", "crypto", "usdc", "stablecoin"))
            and "on-chain" in protocol["payment_auth"].lower()
        ):
            score += 2
            reasons.append("on-chain settlement")
        sponsor_match = next((t for t in SPONSOR_TOKENS if t in req and t in protocol["sponsor"].lower()), None)
        if sponsor_match:
            score += 2
            reasons.append(f"ecosystem match: {sponsor_match}")
        scored.append({"protocol": get_protocol_summary(protocol), "score": score, "reasons": reasons})
    scored.sort(key=lambda r: r["score"], reverse=True)
    return scored
