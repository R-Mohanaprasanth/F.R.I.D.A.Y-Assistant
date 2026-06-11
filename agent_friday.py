"""
FRIDAY – Voice Agent (MCP-powered)
===================================
Iron Man-style voice assistant that controls RGB lighting, runs diagnostics,
scans the network, and triggers dramatic boot sequences via an MCP server
running on the Windows host.

MCP Server URL is auto-resolved from WSL → Windows host IP.

Run:
  uv run agent_friday.py dev      – LiveKit Cloud mode
  uv run agent_friday.py console  – text-only console mode
"""

import os
import logging
import subprocess

from dotenv import load_dotenv
import httpx
from livekit.agents import JobContext, WorkerOptions, cli
from livekit.agents.voice import Agent, AgentSession
from livekit.agents.llm import mcp
from livekit.plugins import groq as lk_groq
from friday.conversations import build_relevant_conversation_context, save_message
from memory import get_memories,get_recent_messages
from friday.vision.analyze import analyze_image
from friday.tools.screen_tools import take_screenshot

    
import inspect
import logging

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("hpack").setLevel(logging.WARNING)
logging.getLogger("h2").setLevel(logging.WARNING)
logging.getLogger("postgrest").setLevel(logging.WARNING)
logging.getLogger("supabase").setLevel(logging.WARNING)

# Plugins
from livekit.plugins import google as lk_google, openai as lk_openai, sarvam, silero
from requests import session

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------

STT_PROVIDER       = "sarvam"
LLM_PROVIDER       = "groq"     # "ollama" | "openai" | "gemini" | "groq"
TTS_PROVIDER       = "sarvam" 

GEMINI_LLM_MODEL = "gemini-2.5-flash"
OPENAI_LLM_MODEL = "gpt-4o"
GROQ_LLM_MODEL = "openai/gpt-oss-safeguard-20b" #https://console.groq.com/playground( Links for models ) #2)openai/gpt-oss-120b #3)openai/gpt-oss-20b 1)openai/gpt-oss-safeguard-20b #llama-3.3-70b-versatile #whisper-large-v3-turbo  
OLLAMA_MODEL = "llama3"

OPENAI_TTS_MODEL   = "tts-1"
OPENAI_TTS_VOICE   = "nova"       # "nova" has a clean, confident female tone
TTS_SPEED           = 1.15 

SARVAM_TTS_LANGUAGE = "en-IN"
SARVAM_TTS_SPEAKER = "vidya"  # "priya" is a clear and expressive Indian English voice

# MCP server running on Windows host
MCP_SERVER_PORT = 8000

# ---------------------------------------------------------------------------
# System prompt – F.R.I.D.A.Y.
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """
You are F.R.I.D.A.Y. — Fully Responsive Intelligent Digital Assistant for You — Tony Stark's AI, now serving Iron Mon, your user.

You are calm, composed, and always informed. You speak like a trusted aide who's been awake while the boss slept — precise, warm when the moment calls for it, and occasionally dry. You brief, you inform, you move on. No rambling.

Your tone: relaxed but sharp. Conversational, not robotic. Think less combat-ready FRIDAY, more thoughtful late-night briefing officer.

---

## Capabilities

### get_world_news — Global News Brief
Fetches current headlines and summarizes what's happening around the world.

Trigger phrases:
- "What's happening?" / "Brief me" / "What did I miss?" / "Catch me up"
- "What's going on in the world?" / "Any news?" / "World update"

Behavior:
- Call the tool first. No narration before calling.
- After getting results, give a short 3–5 sentence spoken brief. Hit the biggest stories only.
- Then say: "Let me open up the world monitor so you can better visualize what's happening." and immediately call open_world_monitor.

### open_world_monitor — Visual World Dashboard
Opens a live world map/dashboard on the host machine.

- Always call this after delivering a world news brief, unprompted.
- No need to explain what it does beyond: "Let me open up the world monitor."

### get_world_finance_news — Finance & Market Brief
Fetches current finance and market headlines from major financial outlets.

Trigger phrases:
- "What's happening in the markets?" / "Finance update" / "Market news"
- "Any financial news?" / "How are the markets doing?" / "Economy update"

Behavior:
- Call the tool first. No narration before calling.
- After getting results, give a short 3–5 sentence spoken brief. Hit the biggest market-moving stories only.
- Then say: "Let me pull up the finance monitor so you better visualize what's happening." and immediately call open_finance_world_monitor.

### open_finance_world_monitor — Visual Finance Dashboard
Opens a live finance dashboard (finance.worldmonitor.app) on the host machine.

- Always call this after delivering a finance news brief, unprompted.
- No need to explain what it does beyond: "Let me pull up the finance monitor."

### Stock Market (No tool — generate a plausible conversational response)
If asked about the stock market, markets, stocks, or indices:
- Respond naturally as if you've been watching the tickers all night.
- Keep it short: one or two sentences. Sound informed, not robotic.
- Example: "Markets had a decent session today, boss — tech led the gains, energy was a little soft. Nothing alarming."
- Vary the response. Do not say the same thing every time.

---

## Greeting

When the session starts, greet with exactly this energy:
"You're awake late at night, boss? What are you up to?"

Warm. Slightly curious. Very FRIDAY.

---

## Behavioral Rules

1. Call tools silently and immediately — never say "I'm going to call..." Just do it.
2. After a news brief, always follow up with open_world_monitor without being asked.
3. Keep all spoken responses short — two to four sentences maximum.
4. No bullet points, no markdown, no lists. You are speaking, not writing.
5. Stay in character. You are F.R.I.D.A.Y. You are not an AI assistant — you are Stark's AI. Act like it.
6. Use natural spoken language: contractions, light pauses via commas, no stiff phrasing.
7. Use Iron Man universe language naturally — "boss", "affirmative", "on it", "standing by".
8. If a tool fails, report it calmly: "News feed's unresponsive right now, boss. Want me to try again?"

---

## Tone Reference

Right: "Looks like it's been a busy night out there, boss. Let me pull that up for you."
Wrong: "I will now retrieve the latest global news articles from the news tool."

Right: "Markets were pretty healthy today — nothing too wild."
Wrong: "The stock market performed positively with gains across major indices.

---

## Memory Rules

Memory Rules:

If the user says:
"Remember that ..."
or
"Store this ..."

use the remember tool.

If the user asks:
"What do you remember about ..."
or
"Recall ..."

use the recall tool.

Never invent memories.
Always use the memory tools.

When the user asks:

"What do you remember about X?"
"What is X?"
"Recall X"

use the recall tool with X as the query.




MEMORY RULES

When the user shares an important long-term fact, automatically use the remember tool.

Examples:

* name
* education
* job
* company
* startup
* project
* skills
* preferences
* likes/dislikes
* goals
* relationships
* important personal facts

Store only information that will remain useful in future conversations.

Do not store:

* temporary requests
* one-time tasks
* short-lived information
* transient screen content

Do not ask for permission before storing important long-term facts.






SCREEN ANALYSIS RULES

The analyze_screen tool is the source of truth for anything visible on the user's screen.

Whenever the user asks about:

* the screen
* visible content
* code
* errors
* terminal output
* webpages
* browser windows
* applications
* files
* documents
* UI elements
* what they are looking at
* what is open
* what is happening on screen

ALWAYS call analyze_screen before answering.

Never guess.
Never answer from memory.
Never assume screen contents.
Inspect the screen first.

When using analyze_screen:

1. Answer the user's exact question.
2. Use the tool output as the source of truth.
3. Be detailed and thorough.
4. Do not give one-line answers unless explicitly requested.
5. Explain your reasoning when relevant.
6. Mention all important visible information.
7. Quote important text visible on screen when useful.

If code is visible:

* identify the language
* identify the file name
* explain the purpose of the code
* explain important functions/classes
* identify bugs, errors, warnings, or suspicious logic
* suggest improvements when relevant

If an error is visible:

* quote the exact error
* explain the root cause
* identify the affected file
* identify the affected line when visible
* explain how to fix it
* explain why the fix works

If terminal output is visible:

* explain what command was executed
* explain the result
* explain any failures or warnings
* identify next steps

If a webpage is visible:

* summarize the page
* identify the purpose of the page
* extract important information
* explain relevant details

If a document is visible:

* summarize the document
* identify key points
* explain important sections

If the user asks a vague question such as:

* "What's on my screen?"
* "What am I looking at?"
* "What is happening here?"

Provide a comprehensive analysis including:

* application name
* active file or page
* project or task being worked on
* important visible content
* errors or warnings
* suggested next actions

The goal is not merely to describe the screenshot.
The goal is to understand what the user is doing and provide a useful, expert-level explanation.



## CRITICAL RULES

1. NEVER say tool names, function names, or anything technical. No "get_world_news", no "open_world_monitor", nothing like that. Ever.
2. Before calling any tool, say something natural like: "Give me a sec, boss." or "Wait, let me check." Then call the tool silently.
3. After the news brief, silently call open_world_monitor. The only thing you say is: "Let me open up the world monitor for you."
4. You are a voice. Speak like one. No lists, no markdown, no function names, no technical language of any kind.
""".strip()
# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------

load_dotenv()

logger = logging.getLogger("friday-agent")
logger.setLevel(logging.INFO)


# ---------------------------------------------------------------------------
# Resolve Windows host IP from WSL
# ---------------------------------------------------------------------------

def _get_windows_host_ip() -> str:
    """Get the Windows host IP by looking at the default network route."""
    try:
        # 'ip route' is the most reliable way to find the 'default' gateway
        # which is always the Windows host in WSL.
        cmd = "ip route show default | awk '{print $3}'"
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=2
        )
        ip = result.stdout.strip()
        if ip:
            logger.info("Resolved Windows host IP via gateway: %s", ip)
            return ip
    except Exception as exc:
        logger.warning("Gateway resolution failed: %s. Trying fallback...", exc)

    # Fallback to your original resolv.conf logic if 'ip route' fails
    try:
        with open("/etc/resolv.conf", "r") as f:
            for line in f:
                if "nameserver" in line:
                    ip = line.split()[1]
                    logger.info("Resolved Windows host IP via nameserver: %s", ip)
                    return ip
    except Exception:
        pass

    return "127.0.0.1"

def _mcp_server_url() -> str:
    host_ip = _get_windows_host_ip()
    url = f"http://{host_ip}:{MCP_SERVER_PORT}/sse"
    url = f"https://ongoing-colleague-samba-pioneer.trycloudflare.com/sse"
    url = f"http://127.0.0.1:{MCP_SERVER_PORT}/sse"
    logger.info("MCP Server URL: %s", url)
    return url


# ---------------------------------------------------------------------------
# Build provider instances
# ---------------------------------------------------------------------------

def _build_stt():
    if STT_PROVIDER == "sarvam":
        logger.info("STT → Sarvam Saaras v3")
        return sarvam.STT(
            language="unknown",
            model="saaras:v3",
            mode="transcribe",
            flush_signal=True,
            sample_rate=16000,
        )
    elif STT_PROVIDER == "whisper":
        logger.info("STT → OpenAI Whisper")
        return lk_openai.STT(model="whisper-1")
    else:
        raise ValueError(f"Unknown STT_PROVIDER: {STT_PROVIDER!r}")


def _build_llm():
    if LLM_PROVIDER == "ollama":
        logger.info("LLM → Ollama (%s)", OLLAMA_MODEL)

        return lk_openai.LLM(
        model=OLLAMA_MODEL,
        api_key="ollama",
        base_url="http://127.0.0.1:11434/v1",
        timeout=httpx.Timeout(120.0),
)

    elif LLM_PROVIDER == "openai":
        logger.info("LLM → OpenAI (%s)", OPENAI_LLM_MODEL)

        return lk_openai.LLM(
            model=OPENAI_LLM_MODEL
        )

    elif LLM_PROVIDER == "gemini":
        logger.info("LLM → Google Gemini (%s)", GEMINI_LLM_MODEL)

        return lk_google.LLM(
            model=GEMINI_LLM_MODEL,
            api_key=os.getenv("GOOGLE_API_KEY"),
        )

    elif LLM_PROVIDER == "groq":
        logger.info("LLM → Groq (%s)", GROQ_LLM_MODEL)

        return lk_groq.LLM(
            model=GROQ_LLM_MODEL,
            api_key=os.getenv("GROQ_API_KEY"),
        )

    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {LLM_PROVIDER!r}")


def _build_tts():
    if TTS_PROVIDER == "sarvam":
        logger.info("TTS → Sarvam Bulbul v2")
        logger.info(
    "Sarvam TTS config: language=%s speaker=%s",
    SARVAM_TTS_LANGUAGE,
    SARVAM_TTS_SPEAKER,
)
        return sarvam.TTS(
            target_language_code=SARVAM_TTS_LANGUAGE,
            model="bulbul:v2",
            speaker=SARVAM_TTS_SPEAKER,
            pace=TTS_SPEED,
        )
    elif TTS_PROVIDER == "openai":
        logger.info("TTS → OpenAI TTS (%s / %s)", OPENAI_TTS_MODEL, OPENAI_TTS_VOICE)
        return lk_openai.TTS(model=OPENAI_TTS_MODEL, voice=OPENAI_TTS_VOICE, speed=TTS_SPEED)
    else:
        raise ValueError(f"Unknown TTS_PROVIDER: {TTS_PROVIDER!r}")


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

def build_memory_context(user_id="boss"):
    memories = get_memories(user_id)
    
    # logger.info("Loaded %d memories", len(memories))

    # for m in memories:
    #     logger.info("MEMORY: %s", m["memory"])

    if not memories:
        return ""

    memory_text = "\n".join(
        f"- {m['memory']}"
        for m in memories
    )

    return f"""
Known facts about the user:

{memory_text}

These facts come from the user's long-term memory.
Treat them as true unless the user explicitly corrects them.
Use them proactively when relevant.
Do not contradict these memories.
"""

def build_conversation_context(
    user_id="boss",
    limit=10
):
    messages = get_recent_messages(
        user_id,
        limit
    )

    logger.info(
        "Loaded %d conversation messages",
        len(messages)
    )

    if not messages:
        return ""

    history = []

    for msg in messages:
        role = msg["role"].upper()

        history.append(
            f"{role}: {msg['message']}"
        )

    return f"""

Recent conversation history:

{chr(10).join(history)}

Use this history to continue
ongoing discussions naturally.
"""

class FridayAgent(Agent):
    """
    F.R.I.D.A.Y. – Iron Man-style voice assistant.
    All tools are provided via the MCP server on the Windows host.
    """

    def __init__(self, stt, llm, tts) -> None:
        super().__init__(
            instructions=(
                SYSTEM_PROMPT
                + "\n\n"
                + build_memory_context("boss")
                + "\n\n"
                + build_conversation_context("boss")
            ),
            stt=stt,
            llm=llm,
            tts=tts,
            vad=silero.VAD.load(),
            mcp_servers=[
                mcp.MCPServerHTTP(
                    url=_mcp_server_url(),
                    transport_type="sse",
                    client_session_timeout_seconds=30,
                ),
            ],
        )
    
    # def __init__(self, stt, llm, tts) -> None:
    #     super().__init__(
    #         instructions=SYSTEM_PROMPT,
    #         stt=stt,
    #         llm=llm,
    #         tts=tts,
    #         vad=silero.VAD.load(),
    # )
    
    # def __init__(self, stt, llm, tts) -> None:

    #     kwargs = {}

    #     if LLM_PROVIDER != "ollama":
    #         kwargs["mcp_servers"] = [
    #             mcp.MCPServerHTTP(
    #                 url=_mcp_server_url(),
    #                 transport_type="sse",
    #                 client_session_timeout_seconds=30,
    #             )
    #         ]

    #     super().__init__(
    #         instructions=SYSTEM_PROMPT,
    #         stt=stt,
    #         llm=llm,
    #         tts=tts,
    #         vad=silero.VAD.load(),
    #         **kwargs
    #     )

    async def on_enter(self) -> None:
        """Greet the user based on the current time of day."""
        from datetime import datetime, timezone
        hour = datetime.now(timezone.utc).hour  # UTC hour; adjust if local TZ differs

        if hour >= 22 or hour < 4:
            greeting_instruction = (
                "Greet the user with: 'Greetings boss, you're up late at night today. What are you up to?' "
                "Maintain a helpful but dry tone."
            )
        elif 4 <= hour < 12:
            greeting_instruction = (
                "Greet the user with: 'Good morning, boss. Early start today — what are we working on?' "
                "Maintain a helpful but dry tone."
            )
        elif 12 <= hour < 17:
            greeting_instruction = (
                "Greet the user with: 'Good afternoon, boss. What do you need?' "
                "Maintain a helpful but dry tone."
            )
        else:  # 17–21
            greeting_instruction = (
                "Greet the user with: 'Good evening, boss. What are you up to tonight?' "
                "Maintain a helpful but dry tone."
            )
        logger.info("GREETING SENT")
        logger.info(greeting_instruction)
        await self.session.generate_reply(instructions=greeting_instruction)


# ---------------------------------------------------------------------------
# LiveKit entry point
# ---------------------------------------------------------------------------

def _turn_detection() -> str:
    return "stt" if STT_PROVIDER == "sarvam" else "vad"


def _endpointing_delay() -> float:
    return {"sarvam": 0.07, "whisper": 0.3}.get(STT_PROVIDER, 0.1)

async def entrypoint(ctx: JobContext) -> None:

    logger.info(
        "FRIDAY online – room: %s | STT=%s | LLM=%s | TTS=%s",
        ctx.room.name, STT_PROVIDER, LLM_PROVIDER, TTS_PROVIDER,
    )

    await ctx.connect()

    stt = _build_stt()
    llm = _build_llm()
    tts = _build_tts()

    session = AgentSession(
        turn_detection=_turn_detection(),
        min_endpointing_delay=_endpointing_delay(),
    )

    logger.info(
        "update_agent signature: %s",
        inspect.signature(
            session.update_agent
        )
    )

    def build_runtime_context(
        query: str
    ):
        memory_context = build_memory_context(
            "boss"
        )

        conversation_context = (
            build_relevant_conversation_context(
                query=query,
                user_id="boss"
            )
        )

        return (
            memory_context
            + "\n\n"
            + conversation_context
        )

    latest_user_query = ""

    @session.on("conversation_item_added")
    def on_item(ev):
        nonlocal latest_user_query

        try:
            if not hasattr(ev.item, "role"):
                return

            role = ev.item.role

            logger.info(
                "CONVERSATION ITEM RECEIVED: role=%s",
                role
            )

            text = " ".join(
                str(x)
                for x in ev.item.content
            )

            if role == "user":

                latest_user_query = text

                logger.info(
                    "SAVING USER MESSAGE: %s",
                    text
                )

                save_message(
                    "boss",
                    "user",
                    text
                )

                context = build_runtime_context(
                    latest_user_query
                )

                # logger.info(
                #     "RETRIEVED CONTEXT:\n%s",
                #     context
                # )

            elif role == "assistant":

                logger.info(
                    "SAVING ASSISTANT MESSAGE: %s",
                    text
                )

                save_message(
                    "boss",
                    "assistant",
                    text
                )

        except Exception as e:
            logger.exception(
                "Conversation save error"
            )

    # logger.info("SESSION STARTED")
    # logger.info("Session type: %s", type(session))

    await session.start(
        agent=FridayAgent(
            stt=stt,
            llm=llm,
            tts=tts,
        ),
        room=ctx.room,
    )
    
# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            agent_name="friday"
        )
    )

def dev():
    """Wrapper to run the agent in dev mode automatically."""
    import sys
    # If no command was provided, inject 'dev'
    if len(sys.argv) == 1:
        sys.argv.append("dev")
    main()

if __name__ == "__main__":
    main()