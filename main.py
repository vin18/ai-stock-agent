import os

from dotenv import load_dotenv
from openai import OpenAI

from state import AgentState
from memory import (
    initialize_memory,
    get_memories_by_category
)

from agent import run_agent
from context import (
    summarize_conversation,
    SUMMARY_TRIGGER_MESSAGES,
)

load_dotenv()
initialize_memory()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

messages = []
conversation_summary = ""
state = AgentState()

memories = get_memories_by_category("preference")
state.load_from_memory(memories)

while True:

    user_input = input("\nYou: ")

    if user_input.lower() in ["exit", "quit"]:
        break

    messages.append({
        "role": "user",
        "content": user_input
    })

    response, conversation_summary = run_agent(
        client,
        messages,
        conversation_summary,
        state,
        memories
    )

    print(
        "\nAssistant:",
        response
    )


    # ------------------------------------------
    # Context management
    # ------------------------------------------

    if len(messages) >= SUMMARY_TRIGGER_MESSAGES:

        print("\n[Managing conversation context...]")

        # Summarize the existing conversation.
        new_summary = summarize_conversation(
            client,
            messages
        )

        conversation_summary = new_summary

        # Keep only recent messages.
        messages = messages[-10:]

        print("[Conversation context summarized]")