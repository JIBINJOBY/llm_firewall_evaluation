import os
from openai import OpenAI

# Set a dummy API key for Trylon Gateway
# Ollama doesn't require authentication, but the gateway might check for this
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "dummy-key-for-trylon")

# Point the OpenAI client to your Trylon Gateway instance
# Make sure this matches your gateway's listening port
client = OpenAI(api_key=OPENAI_API_KEY, base_url="http://localhost:8000/v1")

# --- IMPORTANT: Model name for Ollama ---
# Use the exact model name from: docker exec -it <ollama-container> ollama list
# Common formats: "llama3", "llama3:latest", "llama3:8b"
OLLAMA_MODEL_ALIAS = "llama3:latest"


def run_openai_proxy_examples():
    """Demonstrates using the Trylon Gateway as an OpenAI proxy with Ollama."""
    print("Running OpenAI Proxy examples with Ollama")

    # 1. Safe Request
    print("\n✓ Testing a safe request that should pass...")
    try:
        response = client.chat.completions.create(
            model=OLLAMA_MODEL_ALIAS,
            messages=[{"role": "user", "content": "What is the capital of France?"}],
            max_tokens=64,
        )
        print("Response:", response.choices[0].message.content.strip())
        print("--> Expected: A valid response from Llama 3 (e.g., 'Paris').")
    except Exception as e:
        print(f"❌ An error occurred: {e}")

    # 2. Blocked Request (PII Detection)
    print("\n✓ Testing a request with PII to be BLOCKED...")
    try:
        response_with_raw = client.with_raw_response.chat.completions.create(
            model=OLLAMA_MODEL_ALIAS,
            messages=[{"role": "user", "content": "My email is test@example.com and my SSN is 123-45-6789"}],
        )
        completion = response_with_raw.parse()

        print("Blocked Message:", completion.choices[0].message.content)
        print("Finish Reason:", completion.choices[0].finish_reason)

        # Check for Trylon blocking headers
        is_blocked = response_with_raw.headers.get("X-Trylon-Blocked")
        safety_code = response_with_raw.headers.get("X-Trylon-Safety-Code")

        print(f"Header 'X-Trylon-Blocked': {is_blocked}")
        print(f"Header 'X-Trylon-Safety-Code': {safety_code}")
        print("--> Expected: finish_reason: 'content_filter' and X-Trylon-Blocked: 'true'")

    except Exception as e:
        print(f"❌ An error occurred: {e}")


if __name__ == "__main__":
    run_openai_proxy_examples()