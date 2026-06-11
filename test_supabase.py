from supabase import create_client
from dotenv import load_dotenv
import os

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_API_KEY")

supabase = create_client(url, key)

from friday.memory.embeddings import get_embedding

embedding = get_embedding(
    "User's startup is Ascendrix"
)

result = (
    supabase.table("memories")
    .update({
        "embedding": embedding
    })
    .eq("id", 12)
    .execute()
)

print(result.data)