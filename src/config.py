from crewai import LLM


def get_llm(model="qwen2.5-coder:3b"):
    return LLM(
        model=f"ollama/{model}",
        base_url="http://localhost:11434",
        temperature=0.1,
        context_window_size=4096
    )
