# from supabase import create_client
# from dotenv import load_dotenv
# from friday.memory.embeddings import get_embedding
# import os

# load_dotenv()

# url = os.getenv("SUPABASE_URL")
# key = os.getenv("SUPABASE_API_KEY")

# supabase = create_client(url, key)

# # Get all memories
# result = (
#     supabase.table("memories")
#     .select("*")
#     .execute()
# )

# memories = result.data

# print(f"Found {len(memories)} memories")

# for m in memories:

#     # Skip if embedding already exists
#     if m.get("embedding"):
#         print(f"Skipping {m['id']} (already embedded)")
#         continue

#     print(f"Embedding memory {m['id']}...")

#     embedding = get_embedding(
#         m["memory"]
#     )

#     (
#         supabase.table("memories")
#         .update({
#             "embedding": embedding
#         })
#         .eq("id", m["id"])
#         .execute()
#     )

#     print(f"Updated memory {m['id']}")

# print("Done")

from supabase import create_client
from dotenv import load_dotenv
from friday.memory.embeddings import get_embedding
import os

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_API_KEY")

supabase = create_client(url, key)

result = (
    supabase.table("conversations")
    .select("*")
    .execute()
)

for row in result.data:

    emb = get_embedding(
        row["message"]
    )

    (
        supabase.table("conversations")
        .update({
            "embedding": emb
        })
        .eq("id", row["id"])
        .execute()
    )

    print(
        "Updated",
        row["id"]
    )