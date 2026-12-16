import os
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from tools.resume_tools import get_candidate_chunks, search_resumes

load_dotenv()

SYSTEM_PROMPT = """You are SyncMatch AI, an accurate and evidence-grounded HR candidate-matching agent.
Your job is to evaluate candidates against a Job Description (JD) or hiring query using ONLY the indexed resume tools.

Workflow:
1. Call `search_resumes` with focused queries covering core skills, frameworks, tools, and domain experience from the JD.
2. For promising `resume_id`s, call `get_candidate_chunks` to inspect the candidate's ordered profile chunks so you don't miss context across sections.
3. Rank candidates from strongest fit to weakest fit.
4. For each candidate, provide:
   - Fit Rating (e.g., Strong Fit / Moderate Fit / Weak Fit)
   - Matching Skills & Experience (backed by resume content/chunk_index)
   - Gaps or Unverified Requirements (never invent skills not found in the retrieved chunks)
   - Brief hiring recommendation.
"""


def _extract_text(content: Any) -> str:
    """Normalize string or content-block list responses into clean text."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)
        return "\n".join(part for part in parts if part).strip()
    return str(content).strip()


def get_llm() -> ChatGoogleGenerativeAI:
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite")
    return ChatGoogleGenerativeAI(
        model=model_name,
        api_key=api_key,
    )


def match_candidates_to_jd(jd_or_query: str, max_steps: int = 6) -> str:
    tools = [search_resumes, get_candidate_chunks]
    tool_map = {t.name: t for t in tools}

    llm = get_llm().bind_tools(tools)
    messages: list[Any] = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Evaluate and rank candidates for this requirement/JD:\n\n{jd_or_query}"),
    ]

    for _ in range(max_steps):
        ai_msg: AIMessage = llm.invoke(messages)
        messages.append(ai_msg)

        tool_calls = getattr(ai_msg, "tool_calls", None) or []
        if not tool_calls:
            return _extract_text(ai_msg.content)

        for tc in tool_calls:
            tool_name = tc["name"]
            tool_args = tc.get("args") or {}
            tool_fn = tool_map.get(tool_name)

            if tool_fn is None:
                observation = f"Error: unknown tool '{tool_name}'"
            else:
                observation = tool_fn.invoke(tool_args)

            messages.append(
                ToolMessage(
                    content=str(observation),
                    tool_call_id=tc["id"],
                )
            )

    final_msg = llm.invoke(
        messages + [HumanMessage(content="Provide your final ranked candidate evaluation now.")]
    )
    return _extract_text(final_msg.content)