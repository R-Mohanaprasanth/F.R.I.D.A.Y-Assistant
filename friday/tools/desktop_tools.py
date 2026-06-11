import subprocess
import webbrowser


def register(mcp):
    

    @mcp.tool()
    def open_chrome() -> str:
        """Open Google Chrome."""
        try:
            subprocess.Popen(
                r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            )
            return "Chrome opened successfully."
        except Exception as e:
            return f"Failed to open Chrome: {e}"

    @mcp.tool()
    def open_vscode() -> str:
        """Open Visual Studio Code."""
        try:
            subprocess.Popen("code")
            return "VS Code opened successfully."
        except Exception as e:
            return f"Failed to open VS Code: {e}"

    @mcp.tool()
    def open_notepad() -> str:
        """Open Notepad."""
        try:
            subprocess.Popen("notepad")
            return "Notepad opened successfully."
        except Exception as e:
            return f"Failed to open Notepad: {e}"

    @mcp.tool()
    def open_calculator() -> str:
        """Open Calculator."""
        try:
            subprocess.Popen("calc")
            return "Calculator opened successfully."
        except Exception as e:
            return f"Failed to open Calculator: {e}"

    @mcp.tool()
    def open_youtube() -> str:
        """Open YouTube."""
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."
    