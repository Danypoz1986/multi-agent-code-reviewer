import io
import json
import pytest

from urllib.error import URLError
from src.health_check import check_ollama


def mock_response(data):
    return io.BytesIO(
        json.dumps(data).encode("utf-8")
    )


def test_ollama_available(monkeypatch):
    def mock_urlopen(*args, **kwargs):
        return mock_response({
            "models": [
                {"name": "qwen2.5-coder:3b"},
                {"name": "qwen2.5-coder:7b"}
            ]
        })

    monkeypatch.setattr(
        "src.health_check.urlopen",
        mock_urlopen
    )

    result = check_ollama()

    assert result["status"] == "AVAILABLE"
    assert len(result["installed_models"]) == 2


def test_missing_model(monkeypatch):
    def mock_urlopen(*args, **kwargs):
        return mock_response({
            "models": [
                {"name": "qwen2.5-coder:3b"}
            ]
        })

    monkeypatch.setattr(
        "src.health_check.urlopen",
        mock_urlopen
    )

    with pytest.raises(
        RuntimeError,
        match="Missing Ollama models: qwen2.5-coder:7b"
    ):
        check_ollama()


def test_ollama_unavailable(monkeypatch):
    def mock_urlopen(*args, **kwargs):
        raise URLError("Connection refused")

    monkeypatch.setattr(
        "src.health_check.urlopen",
        mock_urlopen
    )

    with pytest.raises(
        RuntimeError,
        match="Ollama is unavailable"
    ):
        check_ollama()


def test_invalid_json(monkeypatch):
    def mock_urlopen(*args, **kwargs):
        return io.BytesIO(b"Invalid JSON")

    monkeypatch.setattr(
        "src.health_check.urlopen",
        mock_urlopen
    )

    with pytest.raises(
        RuntimeError,
        match="Ollama returned an invalid response"
    ):
        check_ollama()


def test_invalid_model_list(monkeypatch):
    def mock_urlopen(*args, **kwargs):
        return mock_response({
            "models": "invalid"
        })

    monkeypatch.setattr(
        "src.health_check.urlopen",
        mock_urlopen
    )

    with pytest.raises(
        RuntimeError,
        match="Ollama returned an invalid model list"
    ):
        check_ollama()