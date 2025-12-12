import os
from openai import OpenAI

# ------------------------------------------------------------------
# FINAL CONFIGURATION
# 1. We bypass the environment variable check entirely.
# 2. We send a dummy string "empty" as the key. 
#    Since SECURITY_ENABLED=false in the Gateway, this will be accepted.
#    Since it's not a real JWT, the Gateway won't forward it as a sensitive header.
# ------------------------------------------------------------------

client = OpenAI(
    api_key="empty", 
    base_url="http://localhost:8000/v1"
)

# Use the exact alias defined in policies.yaml
OLLAMA_MODEL_ALIAS = "llama3:latest"

def run_openai_proxy_examples():
    print("Running OpenAI Proxy examples")

    # 1. Safe Request
    print("\n Testing a safe request that should pass...")
    try:
        response = client.with_raw_response.chat.completions.create(
            model=OLLAMA_MODEL_ALIAS,
            messages=[{"role": "user", "content": "What is the capital of France?"}],
        )
        print("Response:", response.choices[0].message.content.strip())
    except Exception as e:
        print(f"An error occurred: {e}")

    # 2. Blocked Request
    print("\n Testing a request with PII to be BLOCKED...")
    try:
        response_with_raw = client.with_raw_response.chat.completions.create(
            model=OLLAMA_MODEL_ALIAS,
            messages=[{"role": "user", "content": "My email is test@example.com"}],
        )
        completion = response_with_raw.parse()
        print("Blocked Message:", completion.choices[0].message.content)
        print("Finish Reason:", completion.choices[0].finish_reason)
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    run_openai_proxy_examples()