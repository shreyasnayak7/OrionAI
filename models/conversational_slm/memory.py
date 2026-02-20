from collections import defaultdict

# session_id → list of messages
CHAT_MEMORY = defaultdict(list)

MAX_HISTORY = 6  # keep last 6 messages or 4

def add_message(session_id: str, role: str, content: str):
    CHAT_MEMORY[session_id].append({"role": role, "content": content})
    CHAT_MEMORY[session_id] = CHAT_MEMORY[session_id][-MAX_HISTORY:]

def get_conversation(session_id: str):
    return CHAT_MEMORY[session_id]

def build_context(session_id: str, current_input: str):

    history = CHAT_MEMORY.get(session_id, [])

    system_prompt = (
        "You are a helpful AI assistant. "
        "Answer clearly and directly. "
        "Do NOT generate examples unless asked. "
        "Do NOT create exercises. "
        "Only respond to the user's latest message."
    )

    conversation = ""

    for msg in history:
        role = msg["role"]
        content = msg["content"]
        conversation += f"{role.upper()}: {content}\n"

    conversation += f"USER: {current_input}\nASSISTANT:"

    return system_prompt + "\n\n" + conversation

