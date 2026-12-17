import json

from urllib.request import urlopen
from urllib.error import URLError


def check_ollama(
    base_url="http://localhost:11434",
    required_models=(
        "qwen2.5-coder:3b",
        "qwen2.5-coder:7b"
    ),
    timeout=5
):
    try:
        with urlopen(
            f"{base_url}/api/tags",
            timeout=timeout
        ) as response:
            data = json.load(response)

    except (URLError, OSError) as error:
        raise RuntimeError(
            "Ollama is unavailable. "
            "Make sure the Ollama server is running."
        ) from error

    except (ValueError, UnicodeError) as error:
        raise RuntimeError(
            "Ollama returned an invalid response."
        ) from error

    if (
        not isinstance(data, dict)
        or not isinstance(data.get("models"), list)
    ):
        raise RuntimeError(
            "Ollama returned an invalid model list."
        )

    installed_models = {
        model["name"]
        for model in data["models"]
        if isinstance(model, dict)
        and isinstance(model.get("name"), str)
    }

    missing_models = [
        model
        for model in required_models
        if model not in installed_models
    ]

    if missing_models:
        raise RuntimeError(
            "Missing Ollama models: "
            + ", ".join(missing_models)
        )

    return {
        "status": "AVAILABLE",
        "required_models": list(required_models),
        "installed_models": sorted(installed_models)
    }