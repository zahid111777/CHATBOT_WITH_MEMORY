import os
import json
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# ── Load API key ───────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent.parent
env_path = BASE_DIR / "keys" / ".env"
load_dotenv(dotenv_path=env_path)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found. Add it to keys/.env")

# ── Conversation history file ──────────────────────────────────────────────────
CONVERSATION_FILE = BASE_DIR / "conversation_history.json"

# ── LLM ───────────────────────────────────────────────────────────────────────
llm = ChatOpenAI(
    model="gpt-4o-mini",
    openai_api_key=OPENAI_API_KEY,
    temperature=0.7,
)

# ── Prompt with MessagesPlaceholder (ConversationBufferMemory equivalent) ──────
prompt = ChatPromptTemplate.from_messages(
    [
        SystemMessage(content="You are a helpful, friendly AI assistant."),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}"),
    ]
)

# ── LCEL chain ─────────────────────────────────────────────────────────────────
chain = prompt | llm

# ── In-process buffer memory (list of LangChain message objects) ───────────────
_buffer: list = []

# ── File helpers ───────────────────────────────────────────────────────────────
def load_conversation_history() -> list[dict]:
    """Load persisted conversation turns from the local JSON file."""
    if CONVERSATION_FILE.exists():
        with open(CONVERSATION_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_conversation_history(history: list[dict]) -> None:
    """Persist conversation turns to the local JSON file."""
    with open(CONVERSATION_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def _restore_buffer_from_file() -> None:
    """Rebuild the in-process buffer from the persisted file (called on startup)."""
    global _buffer
    for turn in load_conversation_history():
        _buffer.append(HumanMessage(content=turn["human"]))
        _buffer.append(AIMessage(content=turn["ai"]))


# ── Public API ─────────────────────────────────────────────────────────────────
def chat(user_message: str) -> str:
    """Send *user_message* to the model with full buffer context and return its reply.

    The exchange is appended to ``conversation_history.json`` so the full
    dialogue is persisted across sessions.
    """
    response = chain.invoke({"input": user_message, "history": _buffer})
    ai_text: str = response.content

    # Update in-process buffer (ConversationBufferMemory equivalent)
    _buffer.append(HumanMessage(content=user_message))
    _buffer.append(AIMessage(content=ai_text))

    # Append to persisted file
    history = load_conversation_history()
    history.append(
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "human": user_message,
            "ai": ai_text,
        }
    )
    save_conversation_history(history)

    return ai_text


def clear_memory() -> str:
    """Wipe the in-memory buffer **and** the local history file."""
    global _buffer
    _buffer = []
    if CONVERSATION_FILE.exists():
        CONVERSATION_FILE.unlink()
    return "Conversation memory cleared."


def get_conversation_history() -> list[dict]:
    """Return the full persisted conversation as a list of turn dicts."""
    return load_conversation_history()


# ── Restore memory on import ───────────────────────────────────────────────────
_restore_buffer_from_file()
