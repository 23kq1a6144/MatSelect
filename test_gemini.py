"""Manual Gemini API diagnostic script. Run directly: python test_gemini.py"""

from google import genai
from config import get_secret


def main():
    key = get_secret("GEMINI_API_KEY")

    if not key:
        print("ERROR: GEMINI_API_KEY missing")
        raise SystemExit(1)

    try:
        model = get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite")
        print(f"Connecting to {model}...", flush=True)
        client = genai.Client(api_key=key, http_options={"timeout": 20000})
        print("Sending generation request...", flush=True)
        response = client.models.generate_content(
            model=model,
            contents="Reply with exactly: GEMINI WORKING",
        )
        print("\nSUCCESS!")
        print("Response:", response.text)
    except Exception as e:
        print("\nGEMINI ERROR")
        print("Type:", type(e).__name__)
        print("Details:", str(e).replace(key, "[REDACTED]"))
    finally:
        print("\nTest finished.", flush=True)


if __name__ == "__main__":
    main()
