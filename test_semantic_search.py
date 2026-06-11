# test_semantic_search.py

from friday.conversations import search_conversations
from memory import search_memories


results = search_conversations(
    query="Ice Creams",
    top_k=3,
)

for r in results:
    print(
        "Conversation:",
        r["message"]
    )