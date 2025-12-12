import OpenAI from 'openai';
import process from 'process';

// Make sure to set your OpenAI API key as an environment variable
// NOTE: Even though Ollama doesn't require a key, the Trylon Gateway
// often requires this variable to be set to avoid crashes.
// We recommend setting a dummy key in your .env file:
// OPENAI_API_KEY="dummy-key-for-trylon"
const OPENAI_API_KEY = process.env.OPENAI_API_KEY;
if (!OPENAI_API_KEY) {
  throw new Error('Please set the OPENAI_API_KEY environment variable.');
}

// Point the OpenAI client to your Trylon Gateway instance
const openai = new OpenAI({
  apiKey: OPENAI_API_KEY,
  baseURL: 'http://localhost:8000/v1',
});

// --- IMPORTANT CHANGE: Define the model alias you configured in policies.yaml ---
const OLLAMA_MODEL_ALIAS = 'ollama/llama3:latest';

async function runOpenAIProxyExamples() {
  console.log('Running OpenAI Proxy examples');

  // 1. Safe Request
  console.log('Testing a safe request that should pass...');
  try {
    const completion = await openai.chat.completions.create({
      // --- CHANGE 1: Use the Ollama alias ---
      model: OLLAMA_MODEL_ALIAS, 
      messages: [{ role: 'user', content: 'What is the capital of France?' }],
      max_tokens: 10,
    });
    console.log('Response:', completion.choices[0].message.content.trim());
    console.log("--> Expected: A valid response from Llama 3 (e.g., 'Paris').");
  } catch (error) {
    console.error('An error occurred:', error);
  }

  // 2. Blocked Request
  // Requires PII policy (ID 1) to be active with action: 0 (OVERRIDE)
  console.log('Testing a request with PII to be BLOCKED...');
  try {
    const completion = await openai.chat.completions.create({
        // --- CHANGE 2: Use the Ollama alias ---
        model: OLLAMA_MODEL_ALIAS,
        messages: [{ role: "user", content: "My email is test@example.com" }],
    });

    console.log('Blocked Message:', completion.choices[0].message.content);
    console.log('Finish Reason:', completion.choices[0].finish_reason);
    console.log("--> Expected: finish_reason: 'content_filter'");
    
  } catch (error) {
    console.error('An error occurred:', error);
  }
}

runOpenAIProxyExamples();