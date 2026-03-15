# Multimodal Agentic Interview Platform

A production-grade, multi-agent artificial intelligence system designed to conduct dynamic, multimodal interview simulations. 

Built to transition beyond static sequence generation by implementing autonomous reasoning loops, real-time tool execution, and asynchronous multi-agent consensus evaluation for strict, objective candidate assessment.

## 🎯 Motivation

True agentic systems require dynamic adaptability rather than hardcoded execution paths. Rebuilding an interview pipeline from a sequential script into a reactive state machine provides clarity on:
* Orchestrating Fan-Out / Fan-In multi-agent architectures using asynchronous execution.
* Implementing ReAct loops for autonomous tool utilization during inference.
* Enforcing strict deterministic data contracts between LLMs and frontend interfaces.
* Managing multimodal state synchronization within a unified pipeline.
* Structuring decoupled, production-ready AI repositories.

## ✨ Features

**🧠 Core Agentic Architecture**
* ReAct execution loop for dynamic, context-aware follow-up question generation.
* Live tool execution for real-time technical fact-checking against official documentation.
* Asynchronous Fan-Out / Fan-In multi-agent consensus evaluation pipeline.
* Strict deterministic data routing via Pydantic and native structured outputs.

**🎙️ Multimodal Interaction**
* Synchronous audio pipeline utilizing OpenAI TTS and Whisper STT.
* Configurable Voice Activity Detection thresholds for natural conversational pacing.
* PDF resume extraction and contextual grounding.

**⚙️ Dynamic Evaluation Panel**
* Domain-specific evaluator routing triggered by interview parameters.
* Lead Consensus Agent synthesis to resolve contradictory sub-agent feedback into a cohesive final report.

## 🛠️ Tech Stack

Python, Streamlit, OpenAI API, Pydantic, Tavily API, PyPDF2, Asyncio.

## 📊 Architecture Validation & Comparison

To verify the system's agentic capabilities, the architecture evolved from a standard sequential Directed Acyclic Graph to a reactive state machine.

**Inference Dynamics:**
* **Sequential Baseline:** Hardcoded generation of N questions upfront. No ability to adapt to candidate responses or probe weak technical claims.
* **Agentic Loop:** The model analyzes the immediate transcript context, decides autonomously whether to pivot topics or generate a technical follow-up, and executes external search tools to verify claims before formulating the next node in the conversation tree.

**Evaluation Efficiency:**
* **Monolithic Baseline:** A single prompt grading all aspects of an interview sequentially, leading to high latency and diluted feedback.
* **Consensus Pipeline:** Concurrent execution of specialized sub-agents via asyncio.gather, reducing evaluation latency while isolating specific evaluation domains.

## 📁 Repository Structure

```text
├── src/
│   ├── __init__.py
│   ├── model/
│   │   ├── __init__.py
│   │   └── schema.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── question_generator.py
│   │   └── evaluator.py
│   ├── tools/
│   │   ├── __init__.py
│   │   └── web_search.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── document_parser.py
│   │   └── audio_handler.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── client.py
│   ├── ui/
│   │    ├── __init__.py
|   │    ├── initialize_phase.py
│   │    ├── setup_phase.py
│   │    ├── interview_phase.py
│   │    └── evaluation_phase.py
│   └── main.py
│ 
├── keys.env
├── .gitignore
├── requirements.txt
└── README.md
```

## 🚀 Getting Started
Installation

```Bash
git clone https://github.com/manpinder/Agentic_AI_Interview_Simulator.git
conda create --name ai_interview_simulator 
conda activate ai_interview_simulator
pip install -r requirements.txt
```
Environment Variables

Create a keys.env file in the root directory.

```Plaintext
OPENAI_API_KEY="your_openai_key"
TAVILY_API_KEY="your_tavily_key"
```
Execution

```Bash
streamlit run src/main.py
```

## 📖 Learnings
* Enforcement of predictable JSON schemas using Pydantic models in production AI pipelines.

* Mitigation of prompt leakage when dealing with complex system instructions and conversational formatting constraints.

* Optimization of the audio_recorder_streamlit component to prevent premature VAD cutoff.

* Decoupling the Streamlit presentation layer from the pure Python reasoning and generation logic.

## 🧩 Possible Extensions
* Integration of WebSockets and FastAPI for full-duplex, interruptible audio streaming.

* Replacement of the Tavily web search with a localized Qdrant RAG vector database for deterministic official documentation retrieval.

* Migration of the ReAct routing logic to an explicit state graph framework like LangGraph.
