# PromptWritter-model
it is a prompt writter is converts your messy prompt to a engineered prompt for better results

## Run locally

From the repository root, install dependencies with `python -m pip install -r requirements.txt`, then launch `python -m streamlit run Prompt.py`. The generation code in [Prompt.py](Prompt.py) calls Ollama at `http://localhost:11434/api/generate`, so start Ollama before using model-backed generation.
