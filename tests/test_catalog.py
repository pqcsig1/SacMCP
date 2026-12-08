"""Tests for catalog search and the five-second decision aid."""

from src.app.catalog import load_protocols, score_protocols, search_protocols


def test_empty_query_returns_full_catalog():
    results = search_protocols("")
    assert len(results) == len(load_protocols())


def test_search_ranks_checkout_query_toward_acp():
    results = search_protocols("checkout with delegated payments")
    assert results[0]["protocol"]["id"] == "acp"


def test_abbreviation_mention_boosts_exact_protocol():
    results = search_protocols("AP2 mandates")
    assert results[0]["protocol"]["id"] == "ap2"


def test_monetize_use_case_picks_x402():
    ranked = score_protocols("monetize an MCP endpoint with USDC")
    assert ranked[0]["protocol"]["id"] == "x402"


def test_signing_requirement_favors_strong_signers():
    ranked = score_protocols("signed API payments", requirements="signed requests required")
    scores = {r["protocol"]["id"]: r["score"] for r in ranked}
    assert scores["ap2"] > scores["acp"]
    assert scores["ucp"] > scores["acp"]


def test_stopwords_do_not_create_false_ties():
    # Regression: "with" once gifted AP2 a phantom overlap point and tied x402.
    ranked = score_protocols("pay for API calls with stablecoins")
    assert ranked[0]["protocol"]["id"] == "x402"


def test_inference_and_gateway_queries_match_payment_protocols():
    # Paying for inference and API gateways is a cross-protocol machine-payment use case.
    ranked = score_protocols("inference & gateways")
    top_ids = {r["protocol"]["id"] for r in ranked[:3]}
    assert {"x402", "mpp"} & top_ids


def test_session_payments_pick_mpp():
    ranked = score_protocols("session-based payments for high-volume agents")
    assert ranked[0]["protocol"]["id"] == "mpp"


def test_agent_to_agent_delegation_picks_a2a():
    ranked = score_protocols("agent-to-agent task delegation across frameworks")
    assert ranked[0]["protocol"]["id"] == "a2a"


def test_zero_signal_use_case_is_flagged_not_fake_recommended():
    # Regression: a score-0 "top pick" with empty reasons once posed as guidance.
    ranked = score_protocols("browser and compute")
    assert ranked[0]["score"] == 0
    assert ranked[0]["reasons"] == []

    from src.tools.select_protocol import select_protocol

    result = select_protocol("browser and compute")
    assert result["confidence"] == "none"
    assert "catalog order" in result["note"]
