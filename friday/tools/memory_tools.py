from memory import save_memory, get_memories


def register(mcp):

    @mcp.tool()
    def remember(memory: str) -> str:
        """Store a memory if it doesn't already exist."""

        from supabase import create_client
        import os

        supabase = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_API_KEY")
        )

        existing = (
            supabase.table("memories")
            .select("memory")
            .ilike("memory", memory)
            .execute()
        )

        if existing.data:
            return f"Already remembered: {memory}"

        supabase.table("memories").insert({
            "user_id": "boss",
            "memory": memory
        }).execute()

        return f"Remembered: {memory}"

    @mcp.tool()
    def recall(query: str) -> str:
        """
        Recall memories related to a topic.
        """

        memories = get_memories("boss")

        matches = []

        for m in memories:
            if query.lower() in m["memory"].lower():
                matches.append(m["memory"])

        if not matches:
            return "No memory found."

        return "\n".join(matches)
    
    @mcp.tool()
    def take_screenshot() -> str:
        """Take a screenshot of the current screen."""

        import pyautogui
        from pathlib import Path

        screenshot_path = (
            Path("screenshots")
            / "latest.png"
        )

        screenshot_path.parent.mkdir(
            exist_ok=True
        )

        pyautogui.screenshot(
            str(screenshot_path)
        )

        return str(screenshot_path)