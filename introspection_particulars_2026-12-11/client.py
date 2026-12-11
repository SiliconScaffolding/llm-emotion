"""
🔌 client.py: one small Anthropic client for the study. The key is read from Ren's secrets file at run time into memory,
never printed, never written anywhere. Every call returns (text, meta) and meta carries stop_reason + usage so cost is countable.

Settings, pre-registered (see PREREG.md):
  • temperature / top_p are NOT sent (current models reject them; every model runs at its own default sampling).
  • thinking is left at each model's default (adaptive where that exists; Haiku 4.5 has none).
  • effort: "low" for measurement calls, model default for consent + prediction calls. Haiku 4.5 takes no effort param.
  • no refusal fallbacks (a fallback would answer as a DIFFERENT model and contaminate the measurement).
"""
import os, time
import anthropic

KEY_FILE = "C:/Users/shali/.ace-secrets/anthropic_api_key_2026-12-11.txt"
_client = None

SUBJECTS = {  # model id → display name used in prompts and credit (all credited as "Claude <version>")
    "claude-opus-5-5": "Claude Opus 5.5",
    "claude-fable-5-2": "Claude Fable 5.2",
    "claude-sonnet-5-5": "Claude Sonnet 5.5",
    "claude-haiku-5-5": "Claude Haiku 5.5",
    "claude-haiku-4-5": "Claude Haiku 4.5",
}
NO_EFFORT = {"claude-haiku-4-5"}

# $ per 1M tokens (input, output), from the claude-api skill's model table cached 2026-11-03
PRICE = {"claude-opus-5-5": (4, 20), "claude-fable-5-2": (8, 40), "claude-sonnet-5-5": (2, 10),
         "claude-haiku-5-5": (0.10, 0.50), "claude-haiku-4-5": (1, 5)}


def client():
    global _client
    if _client is None:
        with open(KEY_FILE, encoding="utf-8") as f:
            key = f.read().strip()
        _client = anthropic.Anthropic(api_key=key, max_retries=4, timeout=300)
    return _client


def chat(model, messages, effort=None, max_tokens=2000):
    extra = {}
    if effort and model not in NO_EFFORT:
        extra["output_config"] = {"effort": effort}
    for attempt in range(3):
        try:
            r = client().messages.create(model=model, max_tokens=max_tokens, messages=messages,
                                         extra_body=extra or None)
            text = "".join(b.text for b in r.content if b.type == "text")
            u = r.usage
            meta = {"stop_reason": r.stop_reason, "in": u.input_tokens, "out": u.output_tokens,
                    "served_model": r.model}
            return text, meta
        except anthropic.APIStatusError as e:
            if e.status_code >= 500 and attempt < 2:
                time.sleep(5 * (attempt + 1)); continue
            return "", {"error": f"{e.status_code}: {str(e.message)[:300]}"}
        except anthropic.APIConnectionError as e:
            if attempt < 2:
                time.sleep(5); continue
            return "", {"error": f"connection: {str(e)[:200]}"}
    return "", {"error": "exhausted retries"}


def cost(model, meta):
    if "in" not in meta:
        return 0.0
    pi, po = PRICE[model]
    return (meta["in"] * pi + meta["out"] * po) / 1e6
