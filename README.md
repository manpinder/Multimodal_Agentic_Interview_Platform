# Multimodal Agentic Interview Platform

A  multi-agent AI system designed to conduct dynamic, multimodal interview simulations. 

Powered by **Agno**, this application transitions beyond static sequence generation by implementing autonomous ReAct reasoning loops, persistent database-backed memory, real-time tool execution, and asynchronous multi-agent consensus evaluation for strict, objective candidate assessment.

## 🎯 Motivation

True agentic systems require dynamic adaptability rather than hardcoded execution paths. Building an interview pipeline with a reactive state machine provides clarity on:
* Orchestrating Fan-Out / Fan-In multi-agent architectures using modern framework paradigms (Agno `Team` orchestration).
* Implementing rigorous ReAct loops for autonomous tool utilization and fact-checking during live inference.
* Combating "Prompt Dilution" and LLM bias in long-context conversations.
* Managing multimodal state synchronization, defensive audio handling, and robust session caching within a unified pipeline.
* Structuring decoupled, production-ready AI repositories.

## ✨ Features

**🧑‍💻 User Experience**

* **Tailor Your Preparation:** Upload your PDF resume and define your exact target role, company, and interview type (Technical, Behavioral, etc.).
* **Simulate Real Interview Pressure:** Engage in a live, multimodal (voice and text) conversation where the AI actively listens, fact-checks your claims, and pushes back on shallow answers.
* **Receive Unbiased, Multi-Perspective Feedback:** Conclude the interview and be evaluated by a concurrent panel of specialized AI agents (e.g., Technical Architect, Communication Coach) rather than a single LLM prompt.
* **Real World Evaluation Criteria:** The system strictly enforces an 70/30 evaluation split, prioritizing your actual interview answers over your stated resume experience.
* **Take Actionable Insights Offline:** Download a well formatted, comprehensive PDF report of your consensus evaluation.

**🧠 Core Agentic Architecture**
* **Agno:** Utilizes Agno's state-of-the-art framework for stateless agent definitions backed by local `SqliteDb` persistent memory.
* **Strict ReAct Execution Loop:** Enforces step-by-step reasoning (Identify -> Verify -> Generate) to ensure dynamic, context-aware follow-ups and reliable tool execution.
* **Live Fact-Checking:** Autonomous tool execution via Tavily API to verify technical claims against official documentation in real-time.
* **Dynamic Directives:** Turn-by-turn persona injection to maintain rigorous interview standards and prevent the LLM from defaulting to generic HR questions.

**🎙️ Multimodal Interaction**
* Synchronous audio pipeline utilizing OpenAI TTS and Whisper STT.
* PDF resume extraction and contextual grounding.

**⚙️ Dynamic Evaluation Panel**
* **Multi-Agent Consensus Pipeline:** Domain-specific evaluator routing (Technical, Communication, Code Quality) orchestrated via an Agno `Team` Lead Manager.
* **Strict 70/30 Evaluation Weighting:** Systematically combats LLM "resume bias" by forcing the panel to weigh the actual interview transcript at 70% and the resume at 30%.
* **Automated PDF Reporting:** Generates a sanitized, heavily formatted PDF export of the consensus report using `fpdf2`, cleanly cached in Streamlit's session state to minimize redundant API calls.

## 🛠️ Tech Stack

**Language & UI:** Python, Streamlit  
**AI & Orchestration:** Agno, OpenAI API (GPT-4o, Whisper-1, TTS), Prompt Engineering  
**Tools & Data:** Tavily API, SQLite, PyPDF2, fpdf2, SQLAlchemy  

## 📊 Architecture Validation & Comparison

To verify the system's agentic capabilities, the architecture evolved from a standard sequential Directed Acyclic Graph to a persistent, memory-backed reactive state machine.

**Inference Dynamics:**
* **Sequential Baseline:** Hardcoded generation of N questions upfront. No ability to adapt to candidate responses or probe weak technical claims.
* **Agentic Loop:** The model analyzes the immediate transcript context, decides autonomously whether to pivot topics or generate a technical follow-up, and executes external search tools to verify claims before formulating the next node in the conversation tree.

**Evaluation Efficiency:**
* **Monolithic Baseline:** A single prompt grading all aspects of an interview sequentially, leading to high latency and diluted feedback.
* **Consensus Pipeline:** Concurrent execution of specialized sub-agents. The Lead Manager synthesizes conflicting feedback and enforces strict grading rubrics (70/30 split) before outputting a deterministic, structured Pydantic schema.

## 📁 Repository Structure

```text
├── src/                               # Main source code
│   ├── models/                        # Data contracts
│   │   ├── __init__.py
│   │   └── schemas.py                 # Pydantic models for structured JSON outputs
│   ├── agents/                        # Agno AI agents
│   │   ├── __init__.py
│   │   ├── question_generator.py      # ReAct agent with SQLite memory for dynamic questions
│   │   └── evaluator.py               # Multi-agent consensus evaluation pipeline
│   ├── tools/                         # External integrations
│   │   ├── __init__.py
│   │   └── web_search.py              # Tavily tool for fact-checking
│   ├── utils/                         # Helper functions
│   │   ├── __init__.py
│   │   ├── document_parser.py         # Resume extraction via PyPDF2
│   │   └── audio_handler.py           # OpenAI STT/TTS audio processing pipelines
│   ├── core/                          # Core configurations
│   │   ├── __init__.py
│   │   └── api_key.py                 # Environment variable management
│   ├── ui/                            # Streamlit frontend
│   │    ├── __init__.py
│   │    ├── initialize_phase.py       # Session state initialization
│   │    ├── setup_phase.py            # Initial UI interview configuration form 
│   │    ├── interview_phase.py        # Active multimodal chat interface
│   │    └── evaluation_phase.py       # Consensus report rendering and PDF export
│   └── main.py                        # Primary Streamlit entry point
├── .gitignore                         # Ignored files
├── requirements.txt                   # Python dependencies
└── README.md                          # Project documentation
```

## 🚀 Getting Started
Installation

```Bash
git clone https://github.com/manpinder/Multimodal_Agentic_Interview_Platform.git
```

```Bash
conda create --name <env_name> 
conda activate <env_name>
pip install -r requirements.txt
```
Environment Variables

Create a .env file in the root directory.

```Plaintext
OPENAI_API_KEY="your_openai_key"
TAVILY_API_KEY="your_tavily_key"
```
Execution

```Bash
streamlit run src/main.py
```

## 📖 Learnings
* **Mitigating Prompt Dilution:** Discovered that background system prompts lose effectiveness as conversational memory grows. Solved by actively injecting strict directives directly into the user-message turn.

* **Enforcing ReAct Tool Usage:** Learned that merely providing a tool to an LLM does not guarantee its use. Implementing a forced "Identify -> Verify -> Generate" reasoning prompt drastically increased tool execution reliability.

* **State Management in Streamlit:** Mastered decoupling expensive LLM execution from UI rendering by heavily leveraging st.session_state to cache multi-agent evaluations and binary PDF data streams.

* **PDF Generation Edge Cases:** Overcame complex line-breaking and text-alignment math bugs within the fpdf2 library by sanitizing unpredictable LLM unicode output and utilizing absolute Effective Page Width (epw) calculations.

## 🧩 Possible Extensions
* Integration of WebSockets and FastAPI for full-duplex, interruptible audio streaming.

* Replacement of the Tavily web search with a localized Qdrant RAG vector database for deterministic official documentation retrieval.
