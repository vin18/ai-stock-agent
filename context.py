from openai import OpenAI

from config import MODEL

MAX_RECENT_MESSAGES = 10
SUMMARY_TRIGGER_MESSAGES = 20

def summarize_conversation(
    client: OpenAI,
    messages: list
) -> str:

    summary_prompt = """
You are a conversation summarizer for a stock market AI assistant.

Summarize the conversation so another AI assistant can
continue the conversation without needing the full history.

Preserve:
- stocks and companies discussed
- ticker symbols
- important user questions
- important conclusions
- comparisons between stocks
- relevant user preferences
- unresolved questions
- important context needed for follow-up questions

Remove:
- greetings
- repetitive explanations
- irrelevant conversation
- unnecessary wording

Keep the summary concise and factual.

Do NOT invent information.
"""

    conversation_text = ""

    for message in messages:

        role = getattr(message, "role", None)

        if isinstance(message, dict):
            role = message.get("role")
            content = message.get("content")

        else:
            content = getattr(message, "content", None)

        if content:
            conversation_text += (
                f"{role}: {content}\n"
            )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": summary_prompt
            },
            {
                "role": "user",
                "content": conversation_text
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content


def build_context(
    system_prompt: str,
    summary: str,
    messages: list,
    state,
    memories
) -> list:

    recent_messages = get_recent_messages(
        messages,
        MAX_RECENT_MESSAGES
    )

    context = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    if summary:

        context.append({
            "role": "system",
            "content": (
                "Here is a summary of the earlier conversation. "
                "Use it when relevant:\n\n"
                f"{summary}"
            )
        })

    state_context = f"""
        Current application state:

        Active stock: {state.active_stock}
        Comparison stocks: {state.comparison_stocks}
        Last topic: {state.last_topic}
    """

    context.append({
        "role": "system",
        "content": state_context
    })

    if memories:
        memory_text = "\n".join(
            f"{key}: {value}"
            for key, value in memories.items()
        )

        context.append({
            "role": "system",
            "content": (
                "Relevant user preferences:\n\n"
                f"{memory_text}"
            )
        })

    context.extend(recent_messages)
    
    return context

def get_recent_messages(messages, limit=10):

    if len(messages) <= limit:
        return messages

    recent = messages[-limit:]

    def get_role(message):
        if isinstance(message, dict):
            return message.get("role")

        return getattr(message, "role", None)

    # Don't start with a tool result.
    # A tool result belongs to the assistant tool call
    # immediately before it.
    while recent and get_role(recent[0]) == "tool":

        first_index = messages.index(recent[0])

        if first_index == 0:
            break

        recent.insert(
            0,
            messages[first_index - 1]
        )

    return recent