import base64

from app.services.storage_service import signed_image_url

FAKE_KEY = base64.b64encode(b"unit-test-key-not-real").decode()
CONNECTION = (
    "DefaultEndpointsProtocol=https;AccountName=teststore;"
    f"AccountKey={FAKE_KEY};EndpointSuffix=core.windows.net"
)
PLAIN = "https://teststore.blob.core.windows.net/nimbus-resources/resources/abc.png"


def test_signed_url_adds_fresh_sas(monkeypatch):
    monkeypatch.setenv("AZURE_STORAGE_CONNECTION_STRING", CONNECTION)
    monkeypatch.setenv("AZURE_STORAGE_CONTAINER", "nimbus-resources")

    signed = signed_image_url(PLAIN)

    assert signed.startswith(PLAIN + "?")
    assert "sig=" in signed and "sp=r" in signed


def test_signed_url_replaces_an_expired_token(monkeypatch):
    monkeypatch.setenv("AZURE_STORAGE_CONNECTION_STRING", CONNECTION)
    monkeypatch.setenv("AZURE_STORAGE_CONTAINER", "nimbus-resources")

    signed = signed_image_url(PLAIN + "?se=2020-01-01&sig=old")

    assert "sig=old" not in signed
    assert signed.count("?") == 1


def test_local_and_external_urls_are_unchanged(monkeypatch):
    monkeypatch.setenv("AZURE_STORAGE_CONNECTION_STRING", CONNECTION)

    assert signed_image_url("/static/uploads/a.png") == "/static/uploads/a.png"
    assert signed_image_url("https://example.com/a.png") == "https://example.com/a.png"
    assert signed_image_url(None) is None


def test_no_connection_string_returns_url(monkeypatch):
    monkeypatch.delenv("AZURE_STORAGE_CONNECTION_STRING", raising=False)

    assert signed_image_url(PLAIN) == PLAIN
