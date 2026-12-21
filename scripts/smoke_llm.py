"""One short live call through the LLM client (triage role). Prints reply, tokens, latency only."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from veritas.llm.client import LLMClient  # noqa: E402

t0 = time.perf_counter()
r = LLMClient(mode="live").complete(
    "triage", messages=[{"role": "user", "content": "Reply with the single word OK"}], max_tokens=64)
ms = (time.perf_counter() - t0) * 1000
print(f"reply: {r.text.strip()}")
print(f"input_tokens: {r.input_tokens}  output_tokens: {r.output_tokens}")
print(f"latency_ms: {ms:.0f}")
