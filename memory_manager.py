from memory import save_memory, get_memories

IMPORTANT_PATTERNS = [
    "my name is",
    "i am",
    "i'm",
    "i study",
    "i work",
    "i like",
    "i dislike",
    "my favorite",
    "i am building",
    "i'm building",
    "my startup",
    "my company",
]


def should_save_memory(text: str) -> bool:
    text = text.lower()

    return any(pattern in text for pattern in IMPORTANT_PATTERNS)


def memory_exists(user_id: str, memory: str) -> bool:
    memories = get_memories(user_id)

    for m in memories:
        if m["memory"].lower() == memory.lower():
            return True

    return False


def auto_save_memory(user_id: str, text: str):
    if not should_save_memory(text):
        return

    if memory_exists(user_id, text):
        return

    save_memory(user_id, text)