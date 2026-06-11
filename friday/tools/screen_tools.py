from friday.vision.analyze import analyze_image
import pyautogui
from pathlib import Path


def take_screenshot():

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


def register(mcp):

    @mcp.tool()
    def analyze_screen(
        question: str
    ) -> str:
        """
        Analyze the current screen and answer
        the user's question.
        """

        screenshot_path = take_screenshot()

        return analyze_image(
            screenshot_path,
            f"""
You are FRIDAY's vision system.

User Question:
{question}

You are FRIDAY's advanced vision system.

Analyze the screenshot deeply.

Do not merely describe the image.

Determine:
- what application is open
- what task the user is performing
- what file or webpage is visible
- what code, errors, logs, or documents are present
- what information is most relevant to the user's question

Provide a detailed expert analysis.

If the user asks about an error:
identify the root cause and fix.

If the user asks about code:
explain the code in depth.

If the user asks about a webpage:
summarize and explain it.

If the user asks what they are looking at:
identify the entire working context, not just visible objects. 
Focus on what the user is trying to achieve, not just what is on the screen.
            """
        )