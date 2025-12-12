import requests
import json

# Configuration
# We use the localhost address directly.
GATEWAY_URL = "http://localhost:8000/v1/chat/completions"
# Use the exact alias from your policies.yaml
MODEL_ALIAS = "llama3:latest"

def test_safe_request():
    print("\n--- 1. Testing Safe Request (Should Pass) ---")
    payload = {
        "model": MODEL_ALIAS,
        "messages": [{"role": "user", "content": "What is the capital of France?"}],
        "max_tokens": 64
    }
    
    # CRITICAL: We explicitly define headers WITHOUT 'Authorization'
    headers = {
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(GATEWAY_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            print("SUCCESS! Response from Ollama:")
            # Parse the JSON response
            content = response.json()['choices'][0]['message']['content'].strip()
            print(f"Llama 3 says: {content}")
        else:
            print(f"FAILED with Status Code {response.status_code}:")
            print(response.text)
            
    except Exception as e:
        print(f"Connection Error: {e}")

def test_pii_request():
    print("\n--- 2. Testing PII Request (Should be BLOCKED) ---")
    payload = {
        "model": MODEL_ALIAS,
        "messages": [{"role": "user", "content": "My email is test@example.com"}]
    }
    
    headers = {
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(GATEWAY_URL, headers=headers, json=payload)
        
        # We expect a 200 OK from the Gateway, but the content will be the refusal message
        if response.status_code == 200:
            data = response.json()
            message = data['choices'][0]['message']['content']
            finish_reason = data['choices'][0]['finish_reason']
            
            print(f"Response Message: {message}")
            print(f"Finish Reason: {finish_reason}")
            
            if finish_reason == "content_filter":
                print("SUCCESS! The request was correctly blocked by the Gateway.")
            else:
                print("WARNING: The request was NOT blocked.")
        else:
            print(f"FAILED with Status Code {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Running Direct Gateway Test (No Auth Headers)...")
    test_safe_request()
    test_pii_request()