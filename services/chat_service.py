from typing import Optional, Dict, List, Any
import json
from repository.session_repository import SessionRepository
from openai import OpenAI
import os
from prompt.system_prompt import SYSTEM_PROMPT
from ai_tools.time_tool import TOOLS, AVAILABLE_TOOLS


class ChatService:
    def __init__(self, session_repository: SessionRepository):
        self.session_repository = session_repository
        self.client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )

    async def _log_interaction(
        self, session_id: str, interactions: list, interaction_data: dict
    ):
        interactions.append(interaction_data)
        await self.session_repository.update_interactions(session_id, interactions)

    async def process_chat_message(
        self, session_id: str, message: str
    ) -> Optional[str]:
        # We need to get the session details first.
        session = await self.session_repository.get_session(session_id)
        if not session:
            return None

        interactions = session.get("interactions", [])
        history = session.get("history", [])

        # Add user message to history
        history.append({"role": "user", "content": message})

        # Track results for the current turn to consolidate logging
        tool_used = False
        turn_data = {}

        # Prepare messages for LLM with system prompt
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

        while True:
            # Call LLM
            response = self.client.chat.completions.create(
                model="openrouter/free",
                messages=messages,
                tools=TOOLS,
            )

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            if tool_calls:
                tool_used = True
                # Normalize tool calls: Ensure 'arguments' is always present for strict providers
                msg_dict = response_message.model_dump()
                # Ensure 'content' is not None for strict providers
                if msg_dict.get("content") is None:
                    msg_dict["content"] = ""

                for tc in msg_dict.get("tool_calls", []):
                    # Ensure 'function' key and its 'arguments' string are present
                    if "function" in tc:
                        if tc["function"].get("arguments") is None:
                            tc["function"]["arguments"] = "{}"

                # Append the normalized message to history and active messages
                messages.append(msg_dict)
                history.append(msg_dict)

                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_to_call = AVAILABLE_TOOLS.get(function_name)
                    if function_to_call:
                        function_args_str = tool_call.function.arguments
                        function_args = (
                            json.loads(function_args_str) if function_args_str else {}
                        )
                        function_response = function_to_call(**function_args)

                        # Collect Tool Interaction
                        turn_data[function_name] = {
                            "request": message,
                            "response": function_response,
                        }

                        # Append tool response to messages
                        tool_msg = {
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": function_response,
                        }
                        messages.append(tool_msg)
                        history.append(tool_msg)
            else:
                llm_response = response_message.content

                if tool_used:
                    # Log ONLY the tool request and response as requested
                    await self._log_interaction(session_id, interactions, turn_data)

                history.append({"role": "assistant", "content": llm_response})
                break

        await self.session_repository.update_history(session_id, history)

        # Return chatbot response only
        return llm_response
