# Professional Digital Twin

An AI-powered chatbot that acts as your professional alter ego on your personal website. Powered by Claude (Anthropic), it answers questions about your career, background, and skills based on your LinkedIn profile — and notifies you in real time when someone wants to get in touch.

## Features

- Conversational AI trained on your LinkedIn profile
- Captures visitor email addresses and sends them to you via push notification
- Records questions it couldn't answer so you can follow up
- Simple web UI via Gradio — no frontend code needed

## How it works

1. The assistant reads your LinkedIn profile PDF at startup and injects it into the system prompt.
2. Visitors chat with the assistant via a Gradio web interface.
3. When a visitor shares their email, the `record_user_details` tool fires and sends you a Pushover notification.
4. When the assistant can't answer a question, the `record_unknown_question` tool fires and notifies you.

## Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- An [Anthropic API key](https://console.anthropic.com/)
- A [Pushover](https://pushover.net/) account and the Pushover mobile app (for notifications)

## Setup

**1. Clone the repository**

```bash
git clone https://github.com/your-username/professional-digital-twin.git
cd professional-digital-twin
```

**2. Add your LinkedIn profile**

Export your LinkedIn profile as a PDF and place it at:

```
me/linkedin.pdf
```

**3. Configure environment variables**

Create a `.env` file in the project root:

```env
ANTHROPIC_API_KEY=sk-ant-...
PUSHOVER_TOKEN=your_pushover_app_token
PUSHOVER_USER=your_pushover_user_key
```

- `ANTHROPIC_API_KEY` — from [console.anthropic.com](https://console.anthropic.com/)
- `PUSHOVER_TOKEN` — create an application at [pushover.net](https://pushover.net/) → "Your Applications"
- `PUSHOVER_USER` — your user key shown on the Pushover dashboard

**4. Personalise**

In `app/twin.py`, update the name on line 85:

```python
self.name = "Your Name"
```

**5. Install dependencies and run**

```bash
uv sync
uv run app/twin.py
```

Or with pip:

```bash
pip install -r requirements.txt
python app/twin.py
```

The Gradio UI will be available at `http://localhost:7860`.

## Project structure

```
.
├── app/
│   └── twin.py        # Main application
├── me/
│   └── linkedin.pdf   # Your LinkedIn profile (not committed)
├── pyproject.toml
└── .env               # API keys (not committed)
```

## Customising the system prompt

The system prompt is built in `Me.system_prompt()` in `app/twin.py`. Edit it to change how the assistant introduces itself, what tone it uses, or what it prioritises in conversations.

## License

MIT
