import json
import re
from gpt4all import GPT4All

# Load your local LLM model (adjust path if needed)
llm = GPT4All("mistral-7b-instruct-v0.1.Q4_0.gguf")  # Optional: specify model directory

def extract_fields_from_query(query: str) -> dict:
    prompt = f"""
You are a helpful assistant for a semantic document search engine.

Extract the following metadata fields from the user query and return **valid JSON** only:
- topic (string)
- keywords (list of strings)
- authors (list of strings)
- universities (list of strings)
- start_date (format: YYYY-MM-DD or YYYY)
- end_date (format: YYYY-MM-DD or YYYY)

User Query: "{query}"

"""
    try:
        with llm.chat_session():
            response = llm.generate(prompt, max_tokens=512, temp=0.3)
            print("LLM raw output:\n", response)

        # Clean escaped underscores and control characters
        response = response.replace("\\_", "_")
        response = re.sub(r"[^\x20-\x7E]+", "", response)

        # Try parsing entire block first
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try parsing line-by-line
        for line in response.strip().splitlines():
            try:
                return json.loads(line.strip())
            except json.JSONDecodeError:
                continue

        print("❌ JSON parsing failed.")
        return {}

    except Exception as e:
        print("LLM extraction error:", e)
        return {}

# ✅ Optional summarizer for top 3 results
def summarize_results(query: str, top_results: list) -> str:
    try:
        from gpt4all import GPT4All
        llm = GPT4All("mistral-7b-instruct-v0.1.Q4_0.gguf")

        doc_snippets = "\n\n".join(
            [f"Title: {r['meta'].get('title')}\nSummary: {r['preview']}" for r in top_results]
        )
        prompt = f"""
You are a helpful assistant. Based on the user's search query and the following top 3 research summaries, generate a short summary of what these documents are about.

User Query:
"{query}"

Top Documents:
{doc_snippets}

Respond with 3-4 sentence summary only:
"""

        with llm.chat_session():
            response = llm.generate(prompt, max_tokens=300, temp=0.4)

        return response.strip()

    except Exception as e:
        print("LLM summary error:", e)
        return ""
