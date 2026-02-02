import streamlit as st
import pandas as pd
import pickle
import hashlib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import streamlit.components.v1 as components
import requests

# -----------------------
# Load Data & Model
# -----------------------
def get_file_hash(filepath):
    with open(filepath, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

@st.cache_resource
def load_data(csv_hash, pkl_hash):
    # Load combined dataset
    df = pd.read_csv("combined_prompts.csv")

    # Remove duplicate prompts
    df = df.drop_duplicates(subset=['prompt'])

    # Load vectorizer
    with open("vectorizer.pkl", "rb") as f:
        vectorizer = pickle.load(f)

    return df, vectorizer

@st.cache_resource
def load_generator():
    def generate_text(prompt, max_length=300, num_return_sequences=1, temperature=0.7, do_sample=True):
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "gpt-oss:120b-cloud",
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_length,
                        "temperature": temperature,
                        "top_p": 0.9 if do_sample else 1.0,
                    }
                }
            )
            response.raise_for_status()
            result = response.json()
            return [{"generated_text": result["response"]}]
        except Exception as e:
            return [{"generated_text": f"Error: {str(e)}"}]
    return generate_text

# Compute hashes to invalidate cache on file changes
csv_hash = get_file_hash("combined_prompts.csv")
pkl_hash = get_file_hash("vectorizer.pkl")
df, vectorizer = load_data(csv_hash, pkl_hash)
prompts = df["prompt"].tolist()

# Load LLM generator
generator = load_generator()

# -----------------------
# Generation Function
# -----------------------
def generate_new_prompt(user_input):
    try:
        prompt_template = f"Create a highly detailed, comprehensive AI prompt based on the following user request. Make it as detailed and well-structured as a short essay, covering all relevant aspects, context, instructions, and examples. Ensure it's professional and actionable: {user_input}"
        result = generator(prompt_template, max_length=1500, num_return_sequences=1, temperature=0.8, do_sample=True)
        generated = result[0]['generated_text']
        # Clean up the output
        generated = generated.replace(prompt_template, '').strip()
        # If empty or too short, return as is
        if len(generated) < 50:
            return "Generated prompt was too short. Please try again with more details."
        return generated
    except Exception as e:
        return f"Error generating prompt: {str(e)}. Please try again."

# -----------------------
# Streamlit UI
# -----------------------
# Page Config
st.set_page_config(
    page_title="Lexica - AI Prompt Writer & Exam Prep",
    page_icon="✨",
    layout="wide",
)

# Initialize session state
if 'generated_prompt' not in st.session_state:
    st.session_state.generated_prompt = ""
    # Custom CSS for iOS 26 liquid glass effect with brush fonts and animated background
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Caveat:wght@400;700&family=JetBrains+Mono:wght@400;500&display=swap');

        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        body {
            background: linear-gradient(-45deg, #667eea, #764ba2, #f093fb, #f5576c, #4facfe, #00f2fe);
            background-size: 400% 400%;
            animation: gradientShift 15s ease infinite;
            font-family: 'Caveat', cursive;
            color: #ffffff;
            margin: 0;
            padding: 0;
            min-height: 100vh;
        }
        .title {
            font-size: 72px;
            font-weight: 700;
            text-align: center;
            color: #FFD700;
            margin-bottom: 10px;
            letter-spacing: -0.03em;
            text-shadow: 0 4px 15px rgba(0,0,0,0.5);
            font-family: 'Caveat', cursive;
        }
        .subtitle {
            font-size: 24px;
            text-align: center;
            color: rgba(255,255,255,0.8);
            margin-bottom: 50px;
            font-weight: 400;
            font-family: 'Caveat', cursive;
        }
        .result {
            background: rgba(0,0,0,0.3);
            backdrop-filter: blur(20px);
            border-radius: 20px;
            padding: 25px;
            margin: 20px 0;
            font-size: 16px;
            color: #ffffff;
            border: 1px solid rgba(255,255,255,0.2);
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            font-family: 'JetBrains Mono', monospace;
        }
        .stButton button {
            background: rgba(0,0,0,0.4);
            backdrop-filter: blur(10px);
            color: #ffffff;
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.3);
            padding: 15px 30px;
            font-size: 18px;
            font-weight: 700;
            transition: all 0.3s ease;
            font-family: 'Caveat', cursive;
        }
        .stButton button:hover {
            background: rgba(0,0,0,0.6);
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        }
        .stTextArea textarea {
            background: rgba(0,0,0,0.2);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.2);
            padding: 15px;
            font-size: 16px;
            color: #ffffff;
            font-family: 'JetBrains Mono', monospace;
        }
        .stTextArea textarea::placeholder {
            color: rgba(255,255,255,0.6);
        }
        .footer {
            text-align: center;
            margin-top: 50px;
            font-size: 14px;
            color: rgba(255,255,255,0.6);
            font-family: 'Caveat', cursive;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Title
    st.markdown("<div class='title'>✨ Lexica ✨</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Craft Intelligent Prompts with AI Precision</div>", unsafe_allow_html=True)

    # User Input
    user_input = st.text_area("✍️ Describe your task:", placeholder="e.g. help me to code in python", height=100)

    generate_clicked = st.button("⚡ Generate New Prompt", use_container_width=True)

    if generate_clicked:
        if user_input.strip():
            with st.spinner("Generating prompt..."):
                st.session_state.generated_prompt = generate_new_prompt(user_input)
            st.markdown("### ✨ Generated Prompt:")
            st.markdown(f"<div class='result'>{st.session_state.generated_prompt}</div>", unsafe_allow_html=True)
        else:
            st.warning("⚠️ Please enter a description to generate a prompt.")

    # Display current generated prompt if exists
    if st.session_state.generated_prompt:
        st.markdown("### 📝 Current Generated Prompt:")
        st.markdown(f"<div class='result'>{st.session_state.generated_prompt}</div>", unsafe_allow_html=True)
        if st.button("🔄 Regenerate", key="regenerate"):
            with st.spinner("Regenerating..."):
                st.session_state.generated_prompt = generate_new_prompt(user_input)
            st.rerun()

    # Footer
    st.markdown(
        """
        <div class='footer'>
        Made by Virat Dhama. All rights reserved. © 2024
        </div>
        """,
        unsafe_allow_html=True,
    )
