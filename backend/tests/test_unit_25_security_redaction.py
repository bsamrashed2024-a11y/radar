from radar.security.redaction import redact_payload, redact_text


def test_redacts_key_value_bearer_and_query_credentials():
    text = (
        "api_key=demo-secret access_token: abc.def.ghi "
        "Authorization: Bearer eyJhbGciOiJub25lIn0.signature "
        "https://example.test/path?" + "token" + "=" + "private-value" + "&view=compact"
    )
    result = redact_text(text)
    assert "demo-secret" not in result
    assert "abc.def.ghi" not in result
    assert "eyJhbGciOiJub25lIn0.signature" not in result
    assert "private-value" not in result
    assert "view=compact" in result
    assert result.count("[REDACTED]") >= 4


def test_redacts_nested_payload_by_sensitive_key_without_mutating_input():
    original = {
        "source": "public",
        "apiKey": "synthetic-secret",
        "headers": {"Authorization": "Bearer synthetic-token"},
        "nested": [{"password": "synthetic-password", "message": "token=synthetic-query"}],
    }
    result = redact_payload(original)
    assert result["apiKey"] == "[REDACTED]"
    assert result["headers"]["Authorization"] == "[REDACTED]"
    assert result["nested"][0]["password"] == "[REDACTED]"
    assert "synthetic-query" not in result["nested"][0]["message"]
    assert original["apiKey"] == "synthetic-secret"


def test_redacts_pem_private_key_block_and_bounds_recursion():
    pem = "prefix -----BEGIN RSA PRIVATE KEY-----\nsynthetic-private-material\n-----END RSA PRIVATE KEY----- suffix"
    assert "synthetic-private-material" not in redact_text(pem)
    nested = "leaf"
    for _ in range(12):
        nested = {"child": nested}
    result = redact_payload(nested)
    current = result
    for _ in range(9):
        current = current["child"]
    assert current == "[TRUNCATED_DEPTH]"
