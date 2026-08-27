import json

from config import MODEL
from tools import (
    get_stock_price,
    get_stock_change,
    search_symbol,
    search_stock_news,
)

from context import (
    build_context,
    summarize_conversation,
    SUMMARY_TRIGGER_MESSAGES,
)


SYSTEM_PROMPT = """
You are a helpful stock market research assistant.

Use available tools to retrieve current market data
and recent news.

Never invent market data or news.

When explaining why a stock moved:

1. Check recent price movement.
2. Search for relevant recent news.
3. Clearly distinguish facts from possible explanations.
4. Do not claim that a news event caused a price movement
   unless the available evidence supports it.

Be concise and clear.
"""


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": (
                "Get the current stock price for a stock symbol."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": (
                            "Stock ticker symbol such as AAPL or MSFT."
                        )
                    }
                },
                "required": ["symbol"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_stock_change",
            "description": (
                "Get the current price change and percentage "
                "change for a stock."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string"
                    }
                },
                "required": ["symbol"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "search_symbol",
            "description": (
                "Search for a company's stock ticker symbol."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "Company name or search keyword."
                        )
                    }
                },
                "required": ["query"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "search_stock_news",
            "description": (
                "Search for recent news articles and market "
                "developments related to a stock. Use this when "
                "the user asks why a stock is moving or asks "
                "about recent events affecting a company."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string"
                    }
                },
                "required": ["symbol"]
            }
        }
    }
]


def execute_tool(tool_call):

    function_name = tool_call.function.name

    arguments = json.loads(
        tool_call.function.arguments
    )

    if function_name == "get_stock_price":

        return get_stock_price(
            arguments["symbol"]
        )

    if function_name == "get_stock_change":

        return get_stock_change(
            arguments["symbol"]
        )

    if function_name == "search_symbol":

        return search_symbol(
            arguments["query"]
        )

    if function_name == "search_stock_news":

        return search_stock_news(
            arguments["symbol"]
        )

    return {
        "error": f"Unknown tool: {function_name}"
    }


def run_agent(
    client,
    messages,
    conversation_summary,
    state,
    memories
):

    while True:

        # Build the context that will actually
        # be sent to the LLM.
        context = build_context(
            SYSTEM_PROMPT,
            conversation_summary,
            messages,
            state,
            memories
        )

        response = client.chat.completions.create(
            model=MODEL,
            messages=context,
            tools=TOOLS,
            tool_choice="auto"
        )

        message = response.choices[0].message

        # Always preserve the assistant message.
        messages.append(message)

        # No tool call = final answer.
        if not message.tool_calls:

            return (
                message.content,
                conversation_summary
            )

        # Execute requested tools.
        for tool_call in message.tool_calls:

            result = execute_tool(tool_call)

            arguments = json.loads(
                tool_call.function.arguments
            )

            update_state_from_tool(
                state,
                tool_call.function.name,
                arguments,
                result
            )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # Continue the loop.
        # The next iteration sends the tool result
        # back to the LLM.

def update_state_from_tool(
    state,
    tool_name,
    arguments, 
    result
):
    if tool_name in [
        "get_stock_price",
        "get_stock_change",
        "search_stock_news"
    ]:
        symbol = arguments.get("symbol")
        if symbol:
            state.update_stock(symbol)

    elif tool_name == "search_symbol":
        if isinstance(result, list) and result:
            symbol = result[0].get("symbol")

            if symbol:
                state.update_stock(symbol)