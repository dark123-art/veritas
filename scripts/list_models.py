import json
import urllib.request
from pathlib import Path

URL = "https://generativelanguage.googleapis.com/v1beta/openai/models"


def read_key() -> str:
    env = Path(__file__).resolve().parent.parent / ".env"
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("LLM_API_KEY="):
            return line.split("=", 1)[1].strip().strip("'\"")
    raise SystemExit("LLM_API_KEY not found in .env")


def main() -> None:
    req = urllib.request.Request(URL, headers={"Authorization": f"Bearer {read_key()}"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    for m in data.get("data", []):
        if "flash-lite" in m.get("id", ""):
            print(m["id"])


if __name__ == "__main__":
    main()
