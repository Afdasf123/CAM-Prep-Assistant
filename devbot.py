# ==============================================================================
# DEV BOT - v0.3 (Secure)
#
# This version no longer stores the API key directly in the code.
# It now reads the key from a separate 'config.json' file, which is
# excluded from version control by the '.gitignore' file for security.
# ==============================================================================

import os
import sys
import openai 
import ast
import json # Import the json library

# --- CONFIGURATION ---
# The API key is now loaded from a separate, secure file.
API_KEY = None 

PROMPT_FILE = "prompt.txt"
CURRENT_CODE_FILE = "main_app.py"
NEW_CODE_FILE = "main_app_new.py"

# --- HELPER FUNCTION ---
def load_api_key():
    """Loads the API key from the config.json file."""
    global API_KEY
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
            API_KEY = config.get("OPENAI_API_KEY")
        if not API_KEY or "sk-xxxx" in API_KEY:
            print("ERROR: Could not find API key in config.json, or it is still a placeholder.")
            return False
        return True
    except FileNotFoundError:
        print("ERROR: 'config.json' file not found. Please create it and add your API key.")
        return False
    except json.JSONDecodeError:
        print("ERROR: Could not read 'config.json'. Please ensure it is a valid JSON file.")
        return False

# --- MAIN SCRIPT LOGIC ---
def run_dev_bot():
    print("--- DevBot v0.3 (Secure) Activated ---")
    
    # Load the key before doing anything else
    if not load_api_key():
        # Pause to allow user to see the error in the console
        os.system("pause")
        return

    # 1. Set up the API client
    try:
        client = openai.OpenAI(api_key=API_KEY)
    except Exception as e:
        print(f"ERROR: Could not initialize OpenAI client. {e}"); os.system("pause"); return

    # 2. Read the user's prompt
    try:
        with open(PROMPT_FILE, 'r', encoding='utf-8') as f: user_prompt = f.read().strip()
        if not user_prompt: print("ERROR: prompt.txt is empty."); os.system("pause"); return
        print(f"Read user prompt: '{user_prompt}'")
    except FileNotFoundError:
        print(f"ERROR: Could not find {PROMPT_FILE}"); os.system("pause"); return

    # 3. Read the current application code
    try:
        with open(CURRENT_CODE_FILE, 'r', encoding='utf-8') as f: current_code = f.read()
        print(f"Read {len(current_code)} characters from {CURRENT_CODE_FILE}")
    except FileNotFoundError:
        print(f"ERROR: Could not find {CURRENT_CODE_FILE}"); os.system("pause"); return

    # 4. Construct the prompt for the AI
    system_message = """You are an expert Python developer specializing in PyQt6 and Trimesh. Your task is to modify the user's application code based on their request.
You MUST follow these rules:
1.  You will be given the user's entire current 'main_app.py' file.
2.  You MUST return the ENTIRE, complete 'main_app.py' file with the requested modifications. Do not use placeholders or comments like "...(rest of the code)...".
3.  Ensure the returned code is clean, well-commented, and free of syntax errors.
4.  Do not include any text, conversation, or explanations outside of the Python code block. The output must be ONLY the raw Python code for the file."""
    
    combined_prompt = f"Here is my request:\n---\n{user_prompt}\n---\n\nHere is my current 'main_app.py' code that you must modify:\n---\n```python\n{current_code}\n```"
    
    # 5. Send the request to the OpenAI API
    print("Sending request to OpenAI API... (This may take a moment)")
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "system", "content": system_message}, {"role": "user", "content": combined_prompt}],
            model="gpt-3.5-turbo", 
        )
        new_code = chat_completion.choices[0].message.content.strip()
        if new_code.startswith("```python"): new_code = new_code[9:]
        if new_code.endswith("```"): new_code = new_code[:-3]
        print("Received response from API.")
    except Exception as e:
        print(f"ERROR: Failed to communicate with OpenAI API. {e}"); os.system("pause"); return

    # 6. Validate the received code for syntax errors
    try:
        ast.parse(new_code)
        print("Syntax validation successful.")
    except SyntaxError as e:
        print(f"FATAL ERROR: The AI returned code with a syntax error!"); print(f"Error details: {e}"); os.system("pause"); return
        
    # 7. Save the new, validated code
    try:
        with open(NEW_CODE_FILE, "w", encoding="utf-8") as f: f.write(new_code)
        print(f"SUCCESS! New code saved to '{NEW_CODE_FILE}'.")
        print("Please review the changes, then close the main app and rename the file.")
    except Exception as e:
        print(f"ERROR: Could not save the new code file. {e}")

if __name__ == '__main__':
    run_dev_bot()
