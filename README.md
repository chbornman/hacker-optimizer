# Hacker-Optimizer

Hacker News fed into a local LLM that knows your interests and re-ranks stories for you.

## Features

- Re-rank HN front page based on:
  - **Keywords**: Direct matches (e.g., "Rust", "FastAPI")
  - **Concepts**: LLM understands broader interests (e.g., "societal change", "truth stranger than fiction")
  - **URL blacklist**: Hide domains you never want to see
- Simple web interface (single HTML file with vanilla JS)
- Works with any OpenAI-compatible local LLM (llama.cpp, Ollama, etc.)

## Configuration

Edit `config.json`:

```json
{
  "llm_url": "http://192.168.1.100:8080/v1/chat/completions",
  "llm_model": "local-model",
  "keywords": ["Rust", "FastAPI", "Bun"],
  "concepts": "I'm interested in changing tech and societal change, humorous accidents of nature, and 'truth stranger than fiction' stories.",
  "blacklist": ["bloomberg.com", "wsj.com"],
  "num_posts": 20
}
```

## Usage

```bash
# Serve the files locally
cd hacker-optimizer
python -m http.server 8000

# Open http://localhost:8000 in your browser
```

Click "Refresh" to fetch and rank stories.

## How It Works

1. Fetches top stories from HN API
2. Filters out blacklisted domains
3. Scores each post:
   - +10 points per keyword match in title
   - LLM scores 0-10 based on concept relevance
4. Sorts by combined score, shows top 20

## File Structure

```
hacker-optimizer/
├── index.html      # Single-page app (HTML + CSS + JS)
├── config.json     # Your preferences
└── README.md
```
