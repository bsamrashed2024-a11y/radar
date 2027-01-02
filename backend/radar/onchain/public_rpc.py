"""Keyless, read-only Ethereum ERC-20 Transfer adapter for Unit 09.

Scope is intentionally narrow: Ethereum mainnet, explicitly configured token
contracts, bounded eth_getLogs ranges, and point-in-time observations only.
The shared PublicNode endpoint is free but rate-limited; this adapter never
silently retries, scans archive history, or treats provider failure as zero.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from radar.onchain.observations import (
    DataState, EventType, FinalityState, OnchainObservation,
)

_TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
_ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")
_HEX = re.compile(r"^0x[0-9a-fA-F]+$")


class EvmRpcError(RuntimeError):
    """A provider, transport, or RPC response failed closed."""


@dataclass(frozen=True, slots=True)
class EvmRpcConfig:
    endpoint: str = "https://ethereum-rpc.publicnode.com"
    chain_id: int = 1
    max_block_span: int = 100
    confirmations: int = 12
    timeout_seconds: float = 10.0

    def __post_init__(self) -> None:
        if self.chain_id != 1:
            raise ValueError("this_adapter_is_scoped_to_ethereum_mainnet")
        if not 1 <= self.max_block_span <= 1000:
            raise ValueError("max_block_span_out_of_bounds")
        if not 1 <= self.confirmations <= 10000:
            raise ValueError("confirmations_out_of_bounds")
        if not 1 <= self.timeout_seconds <= 30:
            raise ValueError("timeout_seconds_out_of_bounds")
        if self.endpoint.rstrip("/") != "https://ethereum-rpc.publicnode.com":
            raise ValueError("only_reviewed_publicnode_ethereum_endpoint_supported")


class EthereumErc20TransferAdapter:
    """Fetch configured ERC-20 Transfer logs without wallet/entity inference."""

    adapter_version = "0.1.0"

    def __init__(
        self,
        *,
        tokens: dict[str, int],
        config: EvmRpcConfig = EvmRpcConfig(),
        transport: Callable[[str, list[object]], object] | None = None,
        clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    ) -> None:
        normalized: dict[str, int] = {}
        for address, decimals in tokens.items():
            if not isinstance(address, str) or not _ADDRESS.fullmatch(address):
                raise ValueError("token_contract_address_invalid")
            if isinstance(decimals, bool) or not isinstance(decimals, int) or not 0 <= decimals <= 36:
                raise ValueError("token_decimals_invalid")
            normalized[address.lower()] = decimals
        if not normalized:
            raise ValueError("explicit_token_allowlist_required")
        self.tokens = normalized
        self.config = config
        self.transport = transport or self._http_transport
        self.clock = clock
        self._request_id = 0

    def _http_transport(self, method: str, params: list[object]) -> object:
        self._request_id += 1
        body = json.dumps({
            "jsonrpc": "2.0", "id": self._request_id,
            "method": method, "params": params,
        }).encode()
        request = Request(self.config.endpoint, data=body, headers={
            "Content-Type": "application/json", "Accept": "application/json",
        }, method="POST")
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                if response.status != 200:
                    raise EvmRpcError(f"http_status_{response.status}")
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise EvmRpcError(f"http_status_{exc.code}") from exc
        except (URLError, TimeoutError, OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise EvmRpcError(f"rpc_transport_or_json_error:{type(exc).__name__}") from exc
        if not isinstance(payload, dict) or payload.get("jsonrpc") != "2.0":
            raise EvmRpcError("rpc_envelope_invalid")
        if payload.get("error") is not None:
            error = payload["error"]
            code = error.get("code") if isinstance(error, dict) else "unknown"
            raise EvmRpcError(f"rpc_error:{code}")
        if "result" not in payload:
            raise EvmRpcError("rpc_result_missing")
        return payload["result"]

    def _rpc(self, method: str, params: list[object]) -> object:
        try:
            return self.transport(method, params)
        except EvmRpcError:
            raise
        except Exception as exc:
            raise EvmRpcError(f"rpc_transport_error:{type(exc).__name__}") from exc

    @staticmethod
    def _quantity(value: object, field: str) -> int:
        if not isinstance(value, str) or not _HEX.fullmatch(value):
            raise EvmRpcError(f"{field}_invalid")
        return int(value, 16)

    @staticmethod
    def _topic_address(value: object, field: str) -> str:
        if not isinstance(value, str) or not re.fullmatch(r"0x0{24}[0-9a-fA-F]{40}", value):
            raise EvmRpcError(f"{field}_topic_invalid")
        return "0x" + value[-40:].lower()

    def fetch_transfers(self, *, from_block: int, to_block: int) -> list[OnchainObservation]:
        """Return a bounded, allowlisted transfer batch; never infer missing rows."""
        for name, value in (("from_block", from_block), ("to_block", to_block)):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name}_invalid")
        if to_block < from_block:
            raise ValueError("block_range_reversed")
        if to_block - from_block + 1 > self.config.max_block_span:
            raise ValueError("block_range_exceeds_configured_limit")

        chain = self._quantity(self._rpc("eth_chainId", []), "chain_id")
        if chain != self.config.chain_id:
            raise EvmRpcError("provider_chain_id_mismatch")
        latest = self._quantity(self._rpc("eth_blockNumber", []), "latest_block")
        if to_block > latest:
            raise ValueError("requested_range_above_provider_head")

        logs = self._rpc("eth_getLogs", [{
            "fromBlock": hex(from_block), "toBlock": hex(to_block),
            "address": sorted(self.tokens),
            "topics": [_TRANSFER_TOPIC],
        }])
        if not isinstance(logs, list):
            raise EvmRpcError("eth_getLogs_result_not_list")
        if len(logs) > 10000:
            raise EvmRpcError("eth_getLogs_result_exceeds_safety_limit")

        parsed: list[dict[str, object]] = []
        block_numbers: set[int] = set()
        for log in logs:
            if not isinstance(log, dict):
                raise EvmRpcError("transfer_log_invalid")
            if log.get("removed") is True:
                raise EvmRpcError("provider_returned_removed_reorg_log")
            if log.get("removed") not in (None, False):
                raise EvmRpcError("transfer_log_removed_flag_invalid")
            address = log.get("address")
            topics = log.get("topics")
            if not isinstance(address, str) or address.lower() not in self.tokens:
                raise EvmRpcError("provider_returned_unrequested_contract")
            if (not isinstance(topics, list) or len(topics) != 3
                    or not isinstance(topics[0], str) or topics[0].lower() != _TRANSFER_TOPIC):
                raise EvmRpcError("erc20_transfer_topics_invalid")
            block = self._quantity(log.get("blockNumber"), "block_number")
            if not from_block <= block <= to_block:
                raise EvmRpcError("provider_returned_log_outside_requested_range")
            tx_index = self._quantity(log.get("transactionIndex"), "transaction_index")
            event_index = self._quantity(log.get("logIndex"), "log_index")
            raw = self._quantity(log.get("data"), "transfer_amount")
            tx_hash = log.get("transactionHash")
            block_hash = log.get("blockHash")
            if not isinstance(tx_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", tx_hash):
                raise EvmRpcError("transaction_hash_invalid")
            if not isinstance(block_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", block_hash):
                raise EvmRpcError("block_hash_invalid")
            parsed.append({
                "log": log, "address": address.lower(), "block": block,
                "tx_index": tx_index, "event_index": event_index, "raw": raw,
                "tx_hash": tx_hash.lower(), "block_hash": block_hash.lower(),
                "sender": self._topic_address(topics[1], "sender"),
                "recipient": self._topic_address(topics[2], "recipient"),
            })
            block_numbers.add(block)

        block_times: dict[int, datetime] = {}
        for height in sorted(block_numbers):
            block = self._rpc("eth_getBlockByNumber", [hex(height), False])
            if not isinstance(block, dict) or block.get("hash") is None:
                raise EvmRpcError("block_metadata_missing")
            if self._quantity(block.get("number"), "block_metadata_number") != height:
                raise EvmRpcError("block_metadata_number_mismatch")
            block_hash = block.get("hash")
            if not isinstance(block_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", block_hash):
                raise EvmRpcError("block_metadata_hash_invalid")
            if block_hash.lower() not in {p["block_hash"] for p in parsed if p["block"] == height}:
                raise EvmRpcError("log_block_hash_mismatch")
            timestamp = self._quantity(block.get("timestamp"), "block_timestamp")
            block_times[height] = datetime.fromtimestamp(timestamp, tz=timezone.utc)

        now = self.clock()
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("clock_must_return_timezone_aware_datetime")
        now = now.astimezone(timezone.utc)
        observations: list[OnchainObservation] = []
        for item in parsed:
            block_time = block_times[item["block"]]
            if block_time > now:
                raise EvmRpcError("provider_block_time_in_future")
            finality = (
                FinalityState.CONFIRMED
                if latest - item["block"] >= self.config.confirmations
                else FinalityState.PROVISIONAL
            )
            address = item["address"]
            raw_log = item["log"]
            payload = json.dumps(raw_log, sort_keys=True, separators=(",", ":"))
            observations.append(OnchainObservation(
                chain_id="1", block_height=item["block"], block_hash=item["block_hash"],
                transaction_hash=item["tx_hash"], transaction_index=item["tx_index"],
                event_index=item["event_index"], asset_id=f"eip155:1/erc20:{address}",
                token_standard="ERC20", token_decimals=self.tokens[address],
                raw_amount=item["raw"], sender_address=item["sender"],
                recipient_address=item["recipient"], event_type=EventType.TRANSFER,
                block_time=block_time, first_seen_at=now, received_at=now,
                ingested_at=now, evaluated_at=now, source_id="publicnode.ethereum.mainnet",
                adapter_version=self.adapter_version,
                source_reference=f"{self.config.endpoint}#block={item['block']}&tx={item['tx_hash']}&log={item['event_index']}",
                payload_sha256=sha256(payload.encode()).hexdigest(),
                finality=finality, data_state=DataState.LIVE, origin="LIVE",
                completeness="COMPLETE", freshness="FRESH",
                limitations=("single_shared_public_rpc_source", "rate_limited_best_effort",
                             "configured_erc20_contracts_only", "no_wallet_identity_or_trade_intent_inference"),
            ))
        return observations
