from supabase import create_client
from dotenv import load_dotenv
from friday.memory.embeddings import get_embedding
import os

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_API_KEY")
)

def save_memory(user_id: str, memory: str):
    supabase.table("memories").insert({
        "user_id": user_id,
        "memory": memory
    }).execute()

def get_memories(user_id: str):
    result = (
        supabase.table("memories")
        .select("*")
        .eq("user_id", user_id)
        .execute()
    )
    
    return result.data
    
def get_recent_messages(
    user_id: str,
    limit: int = 20
):
    result = (
        supabase.table("conversations")
        .select("*")
        .eq("user_id", user_id)
        .order(
            "created_at",
            desc=True
        )
        .limit(limit)
        .execute()
    )

    return list(
        reversed(result.data)
    )


def build_conversation_context(
    user_id: str = "boss",
    limit: int = 20
):
    messages = get_recent_messages(
        user_id,
        limit
    )

    if not messages:
        return ""

    history = []

    for msg in messages:
        history.append(
            f"{msg['role'].upper()}: {msg['message']}"
        )

    return f"""

Recent conversation history:

{chr(10).join(history)}

Use this history to continue ongoing
discussions naturally.
"""


def search_memories(
    query: str,
    top_k: int = 5
):
    query_embedding = get_embedding(query)

    result = supabase.rpc(
        "match_memories",
        {
            "query_embedding": query_embedding,
            "match_count": top_k
        }
    ).execute()

    return result.data