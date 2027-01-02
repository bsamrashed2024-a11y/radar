from datetime import datetime, timedelta, timezone
from decimal import Decimal

from radar.analytics.owner_school import CORE_FAMILIES, SchoolFamilyEvidence, evaluate_owner_school
from radar.analytics.scoring import FamilyScoreEvidence, ResearchScoringProfile, score_research_evidence
from radar.analytics.strategies import StrategyConditionEvidence, evaluate_strategy, get_strategy
from radar.ai.context import EvidenceEnvelope, EvidenceState
from radar.alerts.candidates import AlertCandidate, AlertState, evaluate_alert
from radar.backtesting.splits import TemporalRecord, WalkForwardWindow, split_walk_forward
from radar.meme.listings import ListingObservation, listings_as_of
from radar.onchain.observations import DataState, EventType, FinalityState, OnchainObservation
from radar.scanner.opportunities import ScanTarget, scan_opportunities

AS_OF = datetime(2026, 1, 1, 1, 0, tzinfo=timezone.utc)


def test_integrated_units_09_11_12_14_18_19_20_22_23_preserve_evidence_boundaries():
    block_time = AS_OF-timedelta(minutes=2)
    onchain = OnchainObservation(
        chain_id="1", block_height=100, block_hash="0x"+"a"*64,
        transaction_hash="0x"+"b"*64, transaction_index=1, event_index=2,
        asset_id="eip155:1/erc20:0xtoken", token_standard="ERC20",
        token_decimals=6, raw_amount=1234567, sender_address="0xsender",
        recipient_address="0xrecipient", event_type=EventType.TRANSFER,
        block_time=block_time, first_seen_at=block_time+timedelta(seconds=1),
        received_at=block_time+timedelta(seconds=2), ingested_at=block_time+timedelta(seconds=3),
        evaluated_at=block_time+timedelta(seconds=4), source_id="rpc-fixture",
        adapter_version="fixture-1", source_reference="fixture:block/100/tx/2",
        payload_sha256="c"*64, finality=FinalityState.PROVISIONAL,
        data_state=DataState.TEST_FIXTURE, origin="TEST_FIXTURE",
        completeness="PARTIAL", freshness="FRESH",
        limitations=("fixture_only", "no_wallet_identity_or_trade_intent_inference"),
    )

    family_rows = [
        SchoolFamilyEvidence(
            family_id=family, market_id="ETH-USDT", timeframe="5m", status="READY",
            evidence_ids=(f"evidence:{family}",), source_ids=(f"source:{family}",),
            correlation_group=f"group:{family}", observed_at=AS_OF-timedelta(seconds=10),
            max_age_seconds=300, finding="deterministic family fixture",
        )
        for family in sorted(CORE_FAMILIES)
    ]
    family_rows.append(SchoolFamilyEvidence(
        family_id="onchain_whales", market_id="ETH-USDT", timeframe="5m",
        status="UNVERIFIED", evidence_ids=(onchain.observation_id,),
        source_ids=(onchain.source_id,), correlation_group="onchain-fixture",
        observed_at=onchain.evaluated_at, max_age_seconds=300,
        finding="transfer fixture; whale classification and intent not inferred",
    ))
    school = evaluate_owner_school(
        family_rows, market_id="ETH-USDT", timeframe="5m", as_of=AS_OF
    )
    assert school.status == "PARTIAL"
    assert "onchain_whales" in school.unavailable_families

    strategy = get_strategy("trend.following")
    condition_rows = []
    for condition_id in (
        *strategy.entry_condition_ids,
        *strategy.invalidation_condition_ids,
        *strategy.exit_condition_ids,
    ):
        state = "SATISFIED" if condition_id in strategy.entry_condition_ids else "NOT_SATISFIED"
        condition_rows.append(StrategyConditionEvidence(
            condition_id, state, (f"evidence:{condition_id}",),
            (f"source:{condition_id}",), AS_OF-timedelta(seconds=5),
            "fixture-only condition", 60,
        ))
    strategy_result = evaluate_strategy(
        strategy.strategy_id, school, condition_rows, as_of=AS_OF
    )
    assert strategy_result.state == "BLOCKED_INPUT"

    scan = scan_opportunities(
        [ScanTarget("ETH-USDT", strategy.strategy_id, school, tuple(condition_rows))],
        as_of=AS_OF,
    )
    assert scan.eligible_count == 0
    assert scan.evaluations[0].state == "BLOCKED_INPUT"

    research_profile = ResearchScoringProfile(
        "research-only-v1", "1.0.0", "fixture-profile",
        (("price_trend", Decimal("0.6")), ("momentum", Decimal("0.4"))),
    )
    score = score_research_evidence(
        research_profile,
        [
            FamilyScoreEvidence("price_trend", Decimal("80"), "READY", AS_OF, 60,
                ("score:trend",), ("source:trend",), (), "ETH-USDT", "5m"),
            FamilyScoreEvidence("momentum", Decimal("60"), "READY", AS_OF, 60,
                ("score:momentum",), ("source:momentum",), (), "ETH-USDT", "5m"),
        ],
        market_id="ETH-USDT", timeframe="5m", as_of=AS_OF,
    )
    assert score.score == Decimal("72.00")
    assert score.status == "SCORED_RESEARCH_ONLY"
    assert score.confidence_status == "UNCALIBRATED"
    assert score.probability is None

    envelope = EvidenceEnvelope(
        evidence_id=onchain.observation_id, unit_id="09", instrument_id="ETH-USDT",
        source_id=onchain.source_id, source_ts=onchain.block_time,
        received_at=onchain.received_at, evaluated_at=onchain.evaluated_at,
        origin="TEST_FIXTURE", data_state=EvidenceState.TEST_FIXTURE,
        capability_status="ADAPTER_REQUIRED", freshness="FRESH", completeness="PARTIAL",
        unit="token", formula_version="decimal-base-units-v1",
        finding="fixture transfer only; no trade intent inferred",
        limitations=onchain.limitations,
    )
    context = envelope.as_context(as_of=AS_OF)
    assert context["data_state"] == "TEST_FIXTURE"
    assert context["may_grant_tool_authority"] is False

    alert = AlertCandidate(
        alert_type="ONCHAIN_TRANSFER", instrument_id="ETH-USDT",
        rule_id="unit09.transfer", rule_version="1.0.0",
        evidence_ids=(onchain.observation_id,), source_ids=(onchain.source_id,),
        event_window_id="eth-mainnet:100", observed_at=onchain.block_time,
        received_at=onchain.received_at, created_at=AS_OF,
        expires_at=AS_OF+timedelta(minutes=5), origin="TEST_FIXTURE",
        data_state="TEST_FIXTURE", capability_status="ADAPTER_REQUIRED",
        freshness="FRESH", completeness="PARTIAL", units_verified=True,
        limitations=onchain.limitations,
    )
    decision = evaluate_alert(alert)
    assert decision.state is AlertState.SUPPRESSED

    listing_time = AS_OF-timedelta(minutes=1)
    listing = ListingObservation(
        "listing-fixture", "binance", "MEME-USDT", "eip155:1/erc20:0xmeme",
        "cex:usdt", "MEME", "USDT", "ACTIVE", "listing-fixture-source",
        "fixture:listing", listing_time-timedelta(seconds=2), listing_time,
        listing_time+timedelta(seconds=1), listing_time+timedelta(seconds=2),
        listing_time+timedelta(seconds=3), None, "TEST_FIXTURE", "TEST_FIXTURE",
        "ADAPTER_REQUIRED", "PARTIAL", "d"*64, ("fixture_only",),
    )
    listing_snapshot = listings_as_of([listing], as_of=AS_OF)
    assert len(listing_snapshot.observations) == 1
    assert listing_snapshot.observations[0].data_state == "TEST_FIXTURE"

    window = WalkForwardWindow(
        "wf-integrated", AS_OF-timedelta(days=30), AS_OF-timedelta(days=20),
        AS_OF-timedelta(days=19), AS_OF-timedelta(days=10),
        AS_OF-timedelta(days=9), AS_OF, 86400,
    )
    late_record = TemporalRecord(
        "late", "ETH-USDT", AS_OF-timedelta(days=25), AS_OF-timedelta(days=15),
        ("late-evidence",), ("late-source",),
    )
    split = split_walk_forward([late_record], window)
    assert split.excluded_record_ids == ("late",)
    assert split.exclusion_reasons == (("late", "not_available_by_partition_end"),)

    assert onchain.origin == "TEST_FIXTURE"
    assert onchain.as_dict()["usd_value"] is None
    assert onchain.as_dict()["wallet_identity_inferred"] is False
    assert onchain.as_dict()["buy_sell_intent_inferred"] is False
