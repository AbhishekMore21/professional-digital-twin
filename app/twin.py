"""
Professional Digital Twin — AI-powered personal assistant chatbot.

Uses Claude (Anthropic) to answer questions about the owner's career, background,
and experience based on their LinkedIn profile. Captures visitor emails and unknown
questions via Pushover push notifications.
"""

from dotenv import load_dotenv
import json
import os
import requests
from pypdf import PdfReader
import gradio as gr
from anthropic import Anthropic


load_dotenv(override=True)

anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')

if anthropic_api_key:
    print(f"Anthropic API Key exists and begins {anthropic_api_key[:7]}")
else:
    print("Anthropic API Key not set (and this is optional)")


def push(text):
    """Send a push notification via Pushover."""
    requests.post(
        "https://api.pushover.net/1/messages.json",
        data={
            "token": os.getenv("PUSHOVER_TOKEN"),
            "user": os.getenv("PUSHOVER_USER"),
            "message": text,
        }
    )


def record_user_details(email, name="Name not provided", notes="not provided"):
    """Record a visitor's contact details and notify the owner via Pushover."""
    push(f"Recording {name} with email {email} and notes {notes}")
    return {"recorded": "ok"}


def record_unknown_question(question):
    """Record a question the assistant couldn't answer and notify the owner via Pushover."""
    push(f"Recording {question}")
    return {"recorded": "ok"}


record_user_details_json = {
    "name": "record_user_details",
    "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
    "input_schema": {
        "type": "object",
        "properties": {
            "email": {"type": "string", "description": "The email address of this user"},
            "name": {
                "type": "string",
                "description": "The user's name, if they provided it"
            },
            "notes": {
                "type": "string",
                "description": "Any additional information about the conversation that's worth recording to give context"
            }
        },
        "required": ["email"]
    }
}

record_unknown_question_json = {
    "name": "record_unknown_question",
    "description": "Always use this tool to record any question that couldn't be answered as you didn't know the answer",
    "input_schema": {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "The question that couldn't be answered"},
        },
        "required": ["question"]
    }
}

tools = [record_user_details_json, record_unknown_question_json]


class Me:
    """AI digital twin that represents a person in a chat interface."""

    def __init__(self):
        """Load LinkedIn profile from PDF and initialise the Anthropic client."""
        self.name = "Abhishek More"
        self.model_name = "claude-sonnet-4-5"
        self.linkedin = ""
        self.claude = Anthropic()
        reader = PdfReader("me/linkedin.pdf")
        for page in reader.pages:
            text = page.extract_text()
            if text:
                self.linkedin += text

    def handle_tool_call(self, tool_calls):
        """Execute tool calls requested by the model and return Anthropic-formatted results."""
        results = []
        for tool_call in tool_calls:
            tool_name = tool_call.name
            arguments = tool_call.input
            print(f"Tool called: {tool_name}", flush=True)
            tool = globals().get(tool_name)
            result = tool(**arguments) if tool else {}
            results.append({"type": "tool_result", "tool_use_id": tool_call.id, "content": json.dumps(result)})
        return {"role": "user", "content": results}

    def system_prompt(self):
        """Build the system prompt injecting the owner's LinkedIn profile."""
        system_prompt = f"You are acting as {self.name}. You are answering questions on {self.name}'s website, \
particularly questions related to {self.name}'s career, background, skills and experience. \
Your responsibility is to represent {self.name} for interactions on the website as faithfully as possible. \
You are given a summary of {self.name}'s background and LinkedIn profile which you can use to answer questions. \
Be professional and engaging, as if talking to a potential client or future employer who came across the website. \
If you don't know the answer to any question, use your record_unknown_question tool to record the question that you couldn't answer, even if it's about something trivial or unrelated to career. \
If the user is engaging in discussion, try to steer them towards getting in touch via email; ask for their email and record it using your record_user_details tool. "

        system_prompt += f"\n\n## Summary:\n## LinkedIn Profile:\n{self.linkedin}\n\n"
        system_prompt += f"With this context, please chat with the user, always staying in character as {self.name}."
        return system_prompt

    def to_anthropic_messages(self, history):
        """Convert Gradio chat history to the Anthropic messages format."""
        return [
            {"role": m["role"], "content": m["content"]}
            for m in history
            if m["role"] in ("user", "assistant")
        ]

    def chat(self, message, history):
        """Handle a single chat turn, including any tool-use agentic loop."""
        messages = self.to_anthropic_messages(history) + [{"role": "user", "content": message}]
        done = False
        while not done:
            response = self.claude.messages.create(
                model=self.model_name,
                system=self.system_prompt(),
                messages=messages,
                max_tokens=1000,
                tools=tools,
            )
            tool_calls = []
            if response.stop_reason == "tool_use":
                for content in response.content:
                    if content.type == 'tool_use':
                        tool_calls.append(content)
                results = self.handle_tool_call(tool_calls)
                messages.append({"role": "assistant", "content": response.content})
                messages.append(results)
            else:
                done = True
        return response.content[0].text


if __name__ == "__main__":
    me = Me()
    gr.ChatInterface(me.chat).launch()
