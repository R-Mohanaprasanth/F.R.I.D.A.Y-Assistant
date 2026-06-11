# F.R.I.D.A.Y. OS

> **Fully Responsive Intelligent Digital Assistant for You**
>
> A Tony Stark-inspired multimodal AI assistant that can listen, speak, remember, see, and reason about your personal context.

---

## Overview

F.R.I.D.A.Y. OS is a personal AI operating system built using:

* Voice AI
* Long-term memory
* Semantic retrieval
* Screen vision
* Tool calling
* MCP architecture

Unlike a traditional chatbot, FRIDAY maintains persistent memory across conversations, understands your screen, recalls relevant past discussions, and can be extended with desktop automation and proactive assistance.

---

## Current Capabilities

### Voice Interaction

* Real-time speech-to-text
* Natural conversations
* Low-latency voice responses
* Multiple STT/TTS providers

### Long-Term Memory

FRIDAY can remember:

* Name
* Education
* Projects
* Companies
* Goals
* Preferences
* Important personal facts

Examples:

User:
"My startup is Ascendrix."

Later:

User:
"What is my startup?"

FRIDAY:
"Your startup is Ascendrix."

---

### Conversation Memory

FRIDAY stores conversations in Supabase and can retrieve previous discussions.

Example:

User:
"Explain binary search."

Later:

User:
"Continue where we left off."

FRIDAY can retrieve relevant conversation history and continue naturally.

---

### Semantic Memory Retrieval

FRIDAY uses vector embeddings to retrieve memories by meaning rather than exact keywords.

Example:

Stored memory:

"I enjoy ice cream."

User:

"What foods do I like?"

FRIDAY can retrieve the relevant memory even without matching exact wording.

---

### Semantic Conversation Retrieval

FRIDAY retrieves relevant past conversations using vector search.

Example:

User:
"Let's continue our placement preparation."

FRIDAY can recall previous placement-related discussions automatically.

---

### Screen Vision

FRIDAY can inspect the user's screen and answer questions about visible content.

Examples:

* What's on my screen?
* Explain this error.
* What file am I editing?
* What is this code doing?
* Summarize this webpage.

Vision is powered through screenshot capture and multimodal image analysis.

---

## Architecture

```text
Microphone
    │
    ▼
Speech-To-Text
    │
    ▼
LiveKit Agent
    │
    ├── Memory Retrieval
    ├── Conversation Retrieval
    ├── Vision Tools
    ├── MCP Tools
    │
    ▼
LLM Reasoning
    │
    ▼
Text-To-Speech
    │
    ▼
Speaker
```

---

## Project Structure

```text
friday-os/

├── agent_friday.py
├── server.py
├── memory.py
├── memory_manager.py
├── backfill_embeddings.py
│
├── friday/
│   ├── memory/
│   │   ├── embeddings.py
│   │   ├── knowledge_graph.py
│   │
│   ├── conversations/
│   │
│   ├── vision/
│   │   └── analyze.py
│   │
│   ├── tools/
│   │   ├── memory_tools.py
│   │   ├── screen_tools.py
│   │   ├── desktop_tools.py
│   │   ├── web.py
│   │   └── system.py
│   │
│   └── resources/
│
└── screenshots/
```

---

## Technology Stack

### Core

* Python
* LiveKit Agents
* FastMCP
* Supabase

### AI

* Groq
* Google Gemini
* OpenAI
* Ollama

### Voice

* Sarvam
* OpenAI TTS

### Memory

* Vector Embeddings
* Semantic Search
* Supabase pgvector

### Vision

* Screenshot Capture
* Groq Vision

---

## Setup

### Clone

```bash
git clone <your-repository>
cd friday-os
```

### Install

```bash
uv sync
```

### Configure

Create:

```bash
.env
```

Required variables:

```env
LIVEKIT_URL=
LIVEKIT_API_KEY=
LIVEKIT_API_SECRET=

GROQ_API_KEY=

SARVAM_API_KEY=

SUPABASE_URL=
SUPABASE_API_KEY=
```

---

## Running FRIDAY

### Start MCP Server

```bash
uv run friday
```

### Start Voice Agent

```bash
uv run friday_voice
```

---

## Roadmap

### Completed

* [x] Voice Assistant
* [x] MCP Tool Calling
* [x] Long-Term Memory
* [x] Conversation Storage
* [x] Semantic Memory Retrieval
* [x] Semantic Conversation Retrieval
* [x] Screen Vision

### In Progress

* [ ] Desktop Actions

### Planned

* [ ] Knowledge Graph
* [ ] Proactive Assistant
* [ ] Daily Summaries
* [ ] Reminders
* [ ] Browser Automation
* [ ] Autonomous Workflows

---

## Future Vision

FRIDAY is being developed toward a complete personal AI operating system capable of:

* Remembering everything important
* Understanding screen context
* Operating desktop applications
* Managing personal knowledge
* Acting proactively
* Becoming a true personal AI companion

---

## License

MIT License
