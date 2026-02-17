from typing import Optional, Dict, List, Any
import json
from repository.session_repository import SessionRepository
from openai import OpenAI
import os
from prompt.system_prompt import SYSTEM_PROMPT
from ai_tools.tools import TOOLS, AVAILABLE_TOOLS
from core.config import MODEL
import asyncio
from services.rag_service import RagService


class ChatService:
    def __init__(self, session_repository: SessionRepository, rag_service: RagService):
        self.session_repository = session_repository
        self.rag_service = rag_service
        self.client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )
        # Register tools
        self.tools = TOOLS
        # Copy available tools and add the bound method for RAG
        self.available_tools = AVAILABLE_TOOLS.copy()
        self.available_tools["search_knowledge_base"] = self._search_kb

    async def _search_kb(self, query: str = "") -> str:
        """Searches the knowledge base and returns formatted context."""
        if not query:
            return "Error: No search query provided."
        rag_results = await self.rag_service.search(query)
        if not rag_results:
            return "No relevant information found in the knowledge base."

        context_pieces = []
        for res in rag_results:
            source = res.get("metadata", {})
            content = res.get("content", "").strip()
            context_pieces.append(f"Source: {source}\nContent: {content}")
        return "\n\n".join(context_pieces)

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
            # Call LLM with retries
            max_retries = 3
            retry_delay = 1
            response = None

            for attempt in range(max_retries):
                try:
                    response = self.client.chat.completions.create(
                        model=MODEL,
                        messages=messages,
                        tools=self.tools,
                    )
                    if response and getattr(response, "choices", None):
                        break
                except Exception as e:
                    print(f"LLM call attempt {attempt + 1} failed: {e}")

                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 2

            if not response or not getattr(response, "choices", None):
                return "I'm sorry, I'm having trouble connecting to the AI service. Please try again later."

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            if tool_calls:
                tool_used = True
                # Normalize tool calls
                msg_dict = response_message.model_dump()
                if msg_dict.get("content") is None:
                    msg_dict["content"] = ""

                for tc in msg_dict.get("tool_calls", []):
                    if "function" in tc:
                        if tc["function"].get("arguments") is None:
                            tc["function"]["arguments"] = "{}"

                messages.append(msg_dict)
                history.append(msg_dict)

                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_to_call = self.available_tools.get(function_name)

                    if function_to_call:
                        function_args_str = tool_call.function.arguments
                        function_args = (
                            json.loads(function_args_str) if function_args_str else {}
                        )

                        # Handle both sync and async tools
                        if asyncio.iscoroutinefunction(function_to_call):
                            function_response = await function_to_call(**function_args)
                        else:
                            function_response = function_to_call(**function_args)

                        # Collect Tool Interaction
                        turn_data[function_name] = {
                            "request": message,
                            "response": function_response,
                        }

                        # Append tool response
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
