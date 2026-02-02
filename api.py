from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import csv
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

def load_generator():
    def generate_text(prompt, max_length=300, temperature=0.7):
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "gemma3:4b",
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_length,
                        "temperature": temperature,
                        "top_p": 0.9,
                    }
                },
                timeout=120
            )
            response.raise_for_status()
            result = response.json()
            return result["response"]
        except Exception as e:
            return f"Error: {str(e)}"
    return generate_text

generator = load_generator()

@app.route('/test', methods=['GET'])
def test():
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "gemma3:4b",
                "prompt": "Say hello",
                "stream": False,
                "options": {"num_predict": 10}
            },
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        return jsonify({"status": "Ollama is working", "response": result["response"]})
    except Exception as e:
        return jsonify({"status": "Error", "error": str(e)}), 500

@app.route('/generate', methods=['POST'])
def generate():
    print("Received request")
    data = request.json
    print(f"Data: {data}")
    user_input = data.get('input', '')
    max_length = data.get('max_length', 300) # Default to 300 for speed
    
    if not user_input:
        return jsonify({'error': 'No input provided'}), 400

    # Optimized prompt for speed and structure
    # Optimized prompt for speed and structure
    prompt_template = f"Task: Write a detailed AI prompt for: '{user_input}'. Structure: Context, Instructions, Examples. Keep it professional. Do NOT include any headers, version numbers, or meta-text. Return ONLY the prompt content."
    
    print(f"Calling Ollama with prompt length: {len(prompt_template)}")
    try:
        generated = generator(prompt_template, max_length=int(max_length))
        print(f"Generated response length: {len(generated)}")
        
        # Cleanup response if it echoes the prompt (simple check)
        if prompt_template in generated:
            generated = generated.replace(prompt_template, '').strip()
            
        if len(generated) < 10:
             generated = "Error: Generated response was too short."
             
        return jsonify({'result': generated})
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': f"Error generating prompt: {str(e)}"}), 500

@app.route('/save', methods=['POST'])
def save_prompt():
    data = request.json
    prompt = data.get('prompt', '')
    if not prompt:
        return jsonify({'error': 'No prompt provided'}), 400

    filename = 'saved_prompts.csv'
    file_exists = os.path.isfile(filename)
    with open(filename, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['timestamp', 'prompt']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({'timestamp': datetime.now().isoformat(), 'prompt': prompt})
    return jsonify({'message': 'Prompt saved successfully'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)