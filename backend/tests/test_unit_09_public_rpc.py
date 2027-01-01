from datetime import datetime, timezone

import pytest

from radar.onchain.observations import DataState, FinalityState
from radar.onchain.public_rpc import EvmRpcConfig, EvmRpcError, EthereumErc20TransferAdapter

TOKEN = "0x" + "1" * 40
SENDER = "0x" + "2" * 40
RECIPIENT = "0x" + "3" * 40
TX = "0x" + "a" * 64
BLOCK_HASH = "0x" + "b" * 64
TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
def topic_address(address):
    return "0x" + "0" * 24 + address[2:]

LOG = {
    "address": TOKEN, "topics": [TOPIC, topic_address(SENDER), topic_address(RECIPIENT)],
    "data": hex(123456789), "blockNumber": hex(100), "transactionIndex": hex(2),
    "logIndex": hex(3), "transactionHash": TX, "blockHash": BLOCK_HASH,
}
BLOCK = {"number": hex(100), "hash": BLOCK_HASH, "timestamp": hex(1767225600)}


class FakeRpc:
    def __init__(self, *, chain="0x1", logs=None, block=BLOCK):
        self.chain, self.logs, self.block = chain, [LOG] if logs is None else logs, block
        self.calls = []
    def __call__(self, method, params):
        self.calls.append((method, params))
        if method == "eth_chainId": return self.chain
        if method == "eth_blockNumber": return "0x100"
        if method == "eth_getLogs": return self.logs
        if method == "eth_getBlockByNumber": return self.block
        raise AssertionError(method)


def adapter(fake, **kwargs):
    return EthereumErc20TransferAdapter(
        tokens={TOKEN: 6}, transport=fake,
        clock=lambda: datetime(2027, 1, 1, tzinfo=timezone.utc), **kwargs,
    )


def test_fetches_allowlisted_transfer_and_preserves_exact_amount():
    fake = FakeRpc()
    rows = adapter(fake).fetch_transfers(from_block=100, to_block=100)
    assert len(rows) == 1
    row = rows[0]
    assert row.raw_amount == 123456789
    assert str(row.normalized_amount) == "123.456789"
    assert row.chain_id == "1"
    assert row.finality == FinalityState.CONFIRMED
    assert row.data_state == DataState.LIVE
    assert row.origin == "LIVE"
    assert row.sender_address == SENDER
    assert row.recipient_address == RECIPIENT
    assert row.as_dict()["usd_value"] is None
    assert [c[0] for c in fake.calls] == [
        "eth_chainId", "eth_blockNumber", "eth_getLogs", "eth_getBlockByNumber"
    ]


def test_recent_block_is_provisional_not_finalized():
    fake = FakeRpc()
    fake.__call__ = lambda method, params: "0x1"
    def transport(method, params):
        if method == "eth_chainId": return "0x1"
        if method == "eth_blockNumber": return "0x65"
        if method == "eth_getLogs": return [LOG]
        if method == "eth_getBlockByNumber": return BLOCK
        raise AssertionError(method)
    rows = EthereumErc20TransferAdapter(
        tokens={TOKEN: 6}, transport=transport,
        clock=lambda: datetime(2027, 1, 1, tzinfo=timezone.utc),
    ).fetch_transfers(from_block=100, to_block=100)
    assert rows[0].finality == FinalityState.PROVISIONAL


@pytest.mark.parametrize("start,end", [(-1, 1), (2, 1), (0, 101)])
def test_invalid_or_oversized_ranges_fail_before_provider_scan(start, end):
    fake = FakeRpc()
    instance = adapter(fake)
    with pytest.raises(ValueError):
        instance.fetch_transfers(from_block=start, to_block=end)
    assert fake.calls == []


def test_provider_chain_mismatch_fails_closed():
    fake = FakeRpc(chain="0x38")
    with pytest.raises(EvmRpcError, match="provider_chain_id_mismatch"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)


def test_unrequested_contract_fails_closed():
    log = dict(LOG, address="0x" + "9" * 40)
    fake = FakeRpc(logs=[log])
    with pytest.raises(EvmRpcError, match="provider_returned_unrequested_contract"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)


def test_block_hash_mismatch_fails_closed():
    fake = FakeRpc(block={"number": hex(100), "hash": "0x" + "c" * 64, "timestamp": hex(1767225600)})
    with pytest.raises(EvmRpcError, match="log_block_hash_mismatch"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)


def test_empty_result_is_explicit_empty_batch_not_synthetic_zero_flow():
    fake = FakeRpc(logs=[])
    rows = adapter(fake).fetch_transfers(from_block=100, to_block=100)
    assert rows == []
    assert any(call[0] == "eth_getLogs" for call in fake.calls)


def test_endpoint_and_token_allowlist_are_validated():
    with pytest.raises(ValueError, match="only_reviewed_publicnode_ethereum_endpoint_supported"):
        EvmRpcConfig(endpoint="https://example.invalid")
    with pytest.raises(ValueError, match="explicit_token_allowlist_required"):
        EthereumErc20TransferAdapter(tokens={}, transport=FakeRpc())


def test_provider_log_outside_requested_range_fails_closed():
    fake = FakeRpc()
    outside = dict(LOG, blockNumber=hex(101))
    fake.logs = [outside]
    with pytest.raises(EvmRpcError, match="provider_returned_log_outside_requested_range"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)


def test_malformed_transfer_topic_fails_closed():
    fake = FakeRpc()
    fake.logs = [dict(LOG, topics=[None, topic_address(SENDER), topic_address(RECIPIENT)])]
    with pytest.raises(EvmRpcError, match="erc20_transfer_topics_invalid"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)


def test_removed_reorg_log_is_never_ingested_as_live_transfer():
    fake = FakeRpc(logs=[dict(LOG, removed=True)])
    with pytest.raises(EvmRpcError, match="provider_returned_removed_reorg_log"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)


def test_block_metadata_height_must_match_requested_log_height():
    fake = FakeRpc(block={"number": hex(99), "hash": BLOCK_HASH, "timestamp": hex(1767225600)})
    with pytest.raises(EvmRpcError, match="block_metadata_number_mismatch"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)


def test_rpc_result_size_limit_fails_closed():
    fake = FakeRpc(logs=[LOG] * 10001)
    with pytest.raises(EvmRpcError, match="eth_getLogs_result_exceeds_safety_limit"):
        adapter(fake).fetch_transfers(from_block=100, to_block=100)
