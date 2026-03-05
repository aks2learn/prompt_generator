# Prompt Agent

A local AI-powered tool that transforms plain English into expertly crafted LLM prompts. Runs entirely on your machine using **Ollama** — no API keys, no cloud, no cost.

## Features

- **Generate** — Describe what you want in plain English, get a perfectly structured prompt.
- **Refine** — Paste any prompt and give feedback to improve it iteratively.
- **Analyze** — Get a score and actionable suggestions for any prompt.
- **One-click launch** — Double-click a shortcut to open the app in your browser.

## Prerequisites

- **Python 3.10+**
- **Ollama** installed and running (`ollama serve`)
- At least one model pulled, e.g. `ollama pull llama3.1`

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Make sure Ollama is running

```bash
ollama serve
```

### 3. Run the app

```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**.

## Launch Like a Desktop App

### Option A — Double-click (with terminal window)

Double-click **`launch.bat`**. A terminal flashes briefly and the app opens in your browser.

### Option B — Silent launch (no terminal window)

Double-click **`launch.vbs`**. The app starts in the background — no terminal visible.

### Option C — Pin to Taskbar / Start Menu

1. Right-click **`launch.vbs`** → **Create shortcut**.
2. Move the shortcut to your Desktop.
3. Right-click the shortcut → **Pin to taskbar** or **Pin to Start**.

Now you can open Prompt Agent with a single click, just like any other app.

## Available Models

The app auto-detects all models installed in Ollama. Pull more anytime:

```bash
ollama pull llama3.1
ollama pull deepseek-r1:8b
ollama pull llama3.2
```

## Tech Stack

- **Streamlit** — UI framework
- **OpenAI Python SDK** — Talks to Ollama's OpenAI-compatible API
- **Ollama** — Local LLM runtime
