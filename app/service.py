from langchain_groq import ChatGroq
from langchain_classic.memory import ConversationBufferMemory
from langchain_classic.chains import ConversationChain
from langchain_classic.prompts import PromptTemplate

from app.config import settings


# ── LLM ──────────────────────────────────────────────────────────────────────
def _make_llm() -> ChatGroq:
    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model="llama-3.1-8b-instant",        
        temperature=0.7,
        max_tokens=1024,
    )


# ── Prompt ────────────────────────────────────────────────────────────────────
_TEMPLATE = """You are a helpful customer support assistant.
Answer questions clearly, politely, and concisely.
If you do not know the answer, say so honestly and offer to escalate to a human agent.

Current conversation:
{history}
Human: {input}
AI Assistant:"""

_PROMPT = PromptTemplate(
    input_variables=["history", "input"],
    template=_TEMPLATE,
)


# ── Public function ───────────────────────────────────────────────────────────
def generate_reply(
    session_id: str,
    user_message: str,
    history: list[dict] | None = None,
) -> str:
    """
    Build a LangChain ConversationChain seeded with the existing DB history,
    run the user's message through it, and return the AI reply.

    Parameters
    ----------
    session_id   : str        – for logging / future per-session config
    user_message : str        – the latest message from the user
    history      : list[dict] – prior messages: [{"role": "human"|"ai", "content": "..."}]
    """

    llm = _make_llm()

    memory = ConversationBufferMemory(
        human_prefix="Human",
        ai_prefix="AI Assistant",
    )

    # Seed memory with existing conversation so the chain has full context
    if history:
        for msg in history:
            if msg["role"] == "human":
                memory.chat_memory.add_user_message(msg["content"])
            else:
                memory.chat_memory.add_ai_message(msg["content"])

    chain = ConversationChain(
        llm=llm,
        memory=memory,
        prompt=_PROMPT,
        verbose=False,    )

    
    try:
        reply = chain.predict(input=user_message)
        return reply
    except Exception as e:
        # Fallback to invoke if predict fails
        result = chain.invoke({"input": user_message})
        return result.get("response", result.get("text", str(result)))
