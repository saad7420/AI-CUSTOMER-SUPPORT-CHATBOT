"""Unit tests for service.py (LangChain ConversationChain logic)."""
from unittest.mock import patch, MagicMock


def test_generate_reply_returns_string():
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = {"response": "Hello from AI"}

    with patch("app.service.ConversationChain", return_value=mock_chain):
        from app.service import generate_reply
        result = generate_reply("session-1", "Hello")

    assert isinstance(result, str)
    assert result == "Hello from AI"


def test_generate_reply_seeds_memory_with_history():
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = {"response": "I remember"}

    with patch("app.service.ConversationChain", return_value=mock_chain), \
         patch("app.service.ConversationBufferMemory") as mock_mem_cls:

        mock_memory = MagicMock()
        mock_mem_cls.return_value = mock_memory

        from app.service import generate_reply
        history = [
            {"role": "human", "content": "First question"},
            {"role": "ai",    "content": "First answer"},
        ]
        generate_reply("session-1", "Follow-up", history)

        mock_memory.chat_memory.add_user_message.assert_called_once_with("First question")
        mock_memory.chat_memory.add_ai_message.assert_called_once_with("First answer")


def test_generate_reply_no_history():
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = {"response": "No history reply"}

    with patch("app.service.ConversationChain", return_value=mock_chain):
        from app.service import generate_reply
        result = generate_reply("session-x", "New question", history=None)

    assert result == "No history reply"
    mock_chain.invoke.assert_called_once_with({"input": "New question"})
