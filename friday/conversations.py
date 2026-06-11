from supabase import create_client
from dotenv import load_dotenv
import os
from friday.memory.embeddings import get_embedding

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_API_KEY"),
)


def save_message(user_id: str, role: str, message: str):
    embedding = get_embedding(message)

    supabase.table("conversations").insert({
        "user_id": user_id,
        "role": role,
        "message": message,
        "embedding": embedding,
    }).execute()
    
    
def search_conversations(
    query,
    top_k=10,
    user_id="boss"
):
    query_embedding = get_embedding(
        query
    )

    result = supabase.rpc(
        "match_conversations",
        {
            "query_embedding":
                query_embedding,
            "match_count":
                top_k
        }
    ).execute()

    return result.data


def build_relevant_conversation_context(
    query,
    user_id="boss"
):
    messages = search_conversations(
    query=query,
    user_id=user_id,
    top_k=10
)

    if not messages:
        return ""

    history = []

    for msg in messages:
        history.append(
            f"{msg['role'].upper()}: "
            f"{msg['message']}"
        )

    return (
        "Relevant past conversations:\n\n"
        + "\n".join(history)
    )


def get_recent_messages(user_id: str, limit: int = 20):
    result = (
        supabase.table("conversations")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    return result.data