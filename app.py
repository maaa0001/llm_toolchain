import requests

# --- CONFIGURATION ---
# Replace these with your actual IP addresses and model names
COMPUTER_A_URL = "http://10.136.133.109:11434/api/generate"
COMPUTER_A_MODEL = "deepseek-r:8b" 

COMPUTER_B_URL = "http://10.136.140.75:11434/api/generate"
COMPUTER_B_MODEL = "gemma3:1b"

def generate_response(url, model, prompt):
    """Sends a prompt to a specific Ollama instance and returns the text."""
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False # We wait for the full response instead of streaming word-by-word
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status() # Check for network errors
        return response.json()['response']
    except requests.exceptions.RequestException as e:
        return f"Error connecting to {url}: {e}"

# --- THE ORCHESTRATOR ---
print("Starting the LLM Conversation...\n")
print("-" * 40)

# The starting prompt for Computer A
current_prompt = "In one short paragraph, argue why artificial intelligence is dangerous."
turns = 3 # How many back-and-forth messages they will send

for i in range(turns):
    # --- Turn: Computer A ---
    print(f"Computer A ({COMPUTER_A_MODEL}) is thinking...")
    response_a = generate_response(COMPUTER_A_URL, COMPUTER_A_MODEL, current_prompt)
    print(f"\n[Computer A]:\n{response_a}\n")
    print("-" * 40)
    
    # Format the prompt so Computer B knows it needs to reply to A
    current_prompt = f"Read this argument and write a short, one-paragraph counter-argument:\n\n{response_a}"
    
    # --- Turn: Computer B ---
    print(f"Computer B ({COMPUTER_B_MODEL}) is thinking...")
    response_b = generate_response(COMPUTER_B_URL, COMPUTER_B_MODEL, current_prompt)
    print(f"\n[Computer B]:\n{response_b}\n")
    print("-" * 40)
    
    # Format the prompt so Computer A knows it needs to reply to B for the next loop
    current_prompt = f"Read this argument and write a short, one-paragraph counter-argument:\n\n{response_b}"

print("Conversation finished!")