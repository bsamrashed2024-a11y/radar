"""Cross-unit contract tests for the integrated 09/11/22/23 evidence path.

These tests deliberately prove that fixture on-chain data remains non-live,
keeps its provenance through the owner school and AI context, and cannot
produce an eligible alert.
"""
from datetime import datetime, timedelta, timezone

from radar.analytics.owner_school import (
    CORE_FAMILIES, SchoolFamilyEvidence, evaluate_owner_school,
)
from radar.ai.context import EvidenceEnvelope, EvidenceState
from radar.alerts.candidates import AlertCandidate, AlertState, evaluate_alert
from radar.onchain.observations import (
    DataState, EventType, FinalityState, OnchainObservation,
)

AS_OF = datetime(2026, 1, 1, 0, 1, tzinfo=timezone.utc)
BLOCK_TIME = AS_OF - timedelta(seconds=50)


def onchain_fixture():
    return OnchainObservation(
        chain_id="1",
        block_height=100,
        block_hash="0x" + "a" * 64,
        transaction_hash="0x" + "b" * 64,
        transaction_index=1,
        event_index=2,
        asset_id="eip155:1/erc20:0xtoken",
        token_standard="ERC20",
        token_decimals=6,
        raw_amount=1234567,
        sender_address="0xsender",
        recipient_address="0xrecipient",
        event_type=EventType.TRANSFER,
        block_time=BLOCK_TIME,
        first_seen_at=BLOCK_TIME + timedelta(seconds=1),
        received_at=BLOCK_TIME + timedelta(seconds=2),
        ingested_at=BLOCK_TIME + timedelta(seconds=3),
        evaluated_at=BLOCK_TIME + timedelta(seconds=4),
        source_id="public-rpc-fixture",
        adapter_version="fixture-1",
        source_reference="fixture:block/100/tx/2",
        payload_sha256="c" * 64,
        finality=FinalityState.PROVISIONAL,
        data_state=DataState.TEST_FIXTURE,
        origin="TEST_FIXTURE",
        completeness="PARTIAL",
        freshness="FRESH",
        limitations=("fixture_only", "no_wallet_identity_or_trade_intent_inference"),
    )


def test_onchain_evidence_stays_partial_through_school_ai_and_alert_gates():
    observation = onchain_fixture()
    payload = observation.as_dict()

    family_evidence = [
        SchoolFamilyEvidence(
            family_id=family_id,
            market_id="ETH-USDT",
            timeframe="5m",
            status="READY",
            evidence_ids=(f"evidence:{family_id}",),
            source_ids=(f"source:{family_id}",),
            correlation_group=f"independent:{family_id}",
            observed_at=AS_OF - timedelta(seconds=10),
            max_age_seconds=3600,
            finding="fixture-backed deterministic family result",
        )
        for family_id in sorted(CORE_FAMILIES)
    ]
    family_evidence.append(
        SchoolFamilyEvidence(
            family_id="onchain_whales",
            market_id="ETH-USDT",
            timeframe="5m",
            status="UNVERIFIED",
            evidence_ids=(observation.observation_id,),
            source_ids=(observation.source_id,),
            correlation_group="onchain-provider-fixture",
            observed_at=observation.evaluated_at,
            max_age_seconds=3600,
            finding="unverified transfer fixture; intent not inferred",
        )
    )
    school = evaluate_owner_school(
        family_evidence, market_id="ETH-USDT", timeframe="5m", as_of=AS_OF
    )
    assert school.status == "PARTIAL"
    assert observation.observation_id in school.evidence_ids
    assert "onchain_whales" in school.unavailable_families

    envelope = EvidenceEnvelope(
        evidence_id=observation.observation_id,
        unit_id="09",
        instrument_id="ETH-USDT",
        source_id=observation.source_id,
        source_ts=observation.block_time,
        received_at=observation.received_at,
        evaluated_at=observation.evaluated_at,
        origin=observation.origin,
        data_state=EvidenceState.TEST_FIXTURE,
        capability_status="ADAPTER_REQUIRED",
        freshness="FRESH",
        completeness="PARTIAL",
        unit="token",
        formula_version="decimal-base-units-v1",
        finding="ERC-20 transfer observed in a test fixture; no trade intent inferred",
        limitations=observation.limitations,
    )
    context = envelope.as_context(as_of=AS_OF)
    assert context["data_state"] == "TEST_FIXTURE"
    assert context["origin"] == "TEST_FIXTURE"
    assert context["may_grant_tool_authority"] is False
    assert context["limitations"] == list(observation.limitations)

    candidate = AlertCandidate(
        alert_type="ONCHAIN_TRANSFER",
        instrument_id="ETH-USDT",
        rule_id="unit09.large_transfer",
        rule_version="1.0.0",
        evidence_ids=(observation.observation_id,),
        source_ids=(observation.source_id,),
        event_window_id="eth-mainnet:100",
        observed_at=observation.block_time,
        received_at=observation.received_at,
        created_at=AS_OF,
        expires_at=AS_OF + timedelta(minutes=5),
        origin=observation.origin,
        data_state=observation.data_state.value,
        capability_status="ADAPTER_REQUIRED",
        freshness=observation.freshness,
        completeness=observation.completeness,
        units_verified=True,
        limitations=observation.limitations,
    )
    decision = evaluate_alert(candidate)
    assert decision.state is AlertState.SUPPRESSED
    assert "origin_not_verified_live_or_delayed" in decision.reasons
    assert "data_state_not_eligible" in decision.reasons
    assert "source_capability_not_supported" in decision.reasons
    assert payload["wallet_identity_inferred"] is False
    assert payload["buy_sell_intent_inferred"] is False
    assert payload["usd_value"] is None
