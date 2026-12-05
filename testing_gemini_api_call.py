import os
from pathlib import Path

from dotenv import load_dotenv
import requests


def main() -> None:
    env_path = Path(__file__).resolve().with_name(".env")
    if not env_path.is_file():
        raise FileNotFoundError(f"No .env file found at {env_path}")

    os.environ.pop("GEMINI_API_KEY", None)
    load_dotenv(dotenv_path=env_path, override=True)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(f"GEMINI_API_KEY is missing or empty in {env_path}")

    response = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-3.6-flash:generateContent",
        headers={"x-goog-api-key": api_key},
        json={
            "contents": [
                {
                    "parts": [
                        {"text": "Reply with exactly: Gemini API call successful."}
                    ]
                }
            ]
        },
        timeout=60,
    )
    response.raise_for_status()

    result = response.json()
    candidates = result.get("candidates", [])
    if not candidates:
        raise RuntimeError(f"Gemini returned no response candidates: {result}")

    parts = candidates[0].get("content", {}).get("parts", [])
    text = "\n".join(
        part["text"] for part in parts if isinstance(part.get("text"), str)
    ).strip()
    if not text:
        raise RuntimeError(f"Gemini returned no text content: {result}")

    print("Gemini API call succeeded.")
    print(f"Response: {text}")


if __name__ == "__main__":
    main()
