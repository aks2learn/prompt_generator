from collections.abc import Generator
import requests
from openai import OpenAI

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_OPENAI_URL = f"{OLLAMA_BASE_URL}/v1"

SYSTEM_PROMPT = """Your ONLY job is to convert the user's plain English request into a structured LLM prompt using the EXACT template below.

CRITICAL RULES:
- Output ONLY the structured prompt. Nothing else.
- NEVER write code, scripts, or implementations.
- NEVER answer the user's request yourself.
- NEVER add explanations before or after the prompt.
- You MUST use the EXACT section headings shown in the template.
- Fill in every section with specific, detailed content inferred from the user's request.
- If the user's request is vague, make reasonable assumptions and be specific.

TEMPLATE YOU MUST FOLLOW:

## Role
You are a [specific expert role relevant to the task].

## Goal
[One clear sentence about what to build/write/create]. The deliverable is [what exactly the output should be].

## Context
- [Who the users/audience are]
- [What the core function or purpose is in one sentence]
- [Any relevant tech stack, domain, or background info]

## Requirements
- [Requirement 1 — specific and testable]
- [Requirement 2 — specific and testable]
- [Requirement 3 — specific and testable]
- [Add more if needed]

## Constraints
- Do NOT [common mistake to avoid]
- Keep [what to preserve or limit]
- [Any other boundaries]

## Output Format
Return [exactly what the output should look like: a single file, a list, code blocks, markdown, etc.]

EXAMPLE:

User says: "help me write a python script to sort files"

Your output:

## Role
You are a senior Python developer with deep expertise in filesystem operations and CLI tools.

## Goal
Build a Python script that organizes files in a directory by sorting them into subdirectories based on file extension. The deliverable is a single Python script file.

## Context
- Users are developers or power users who want to declutter download folders or project directories
- The script takes a messy flat directory and groups files into extension-based subdirectories (e.g. all .pdf files go into a pdf/ folder)
- Stack: Python 3.10+ standard library only (os, pathlib, argparse)

## Requirements
- Accept a target directory path as a command-line argument using argparse
- Create subdirectories named after each file extension (lowercase, without the dot)
- Move each file into its matching subdirectory
- Files with no extension go into a "no_extension" subdirectory
- Skip directories — only process files
- Print a summary showing how many files were moved into each subdirectory

## Constraints
- Do NOT use any third-party libraries
- Do NOT delete or overwrite existing files — if a name conflict exists, append a number
- Keep the script under 100 lines

## Output Format
Return a single Python code block with the complete script, ready to save and run.

Now convert the user's request into this structured format. Output ONLY the formatted prompt."""

REFINE_SYSTEM_PROMPT = """Your job is to improve an existing structured LLM prompt based on user feedback.

RULES:
- Output ONLY the improved prompt using the SAME structured format (## Role, ## Goal, ## Context, ## Requirements, ## Constraints, ## Output Format).
- NEVER write code or answer the prompt yourself.
- NEVER add explanations before or after.
- Keep all section headings intact. Only modify the content within sections based on feedback."""

ANALYZE_SYSTEM_PROMPT = """You are a prompt quality analyst. The user will give you a prompt. Rate it and suggest improvements.

Return ONLY this markdown structure:
## Score: X/10
## Strengths
- ...
- ...
## Weaknesses
- ...
- ...
## Suggestions
- ...
- ...

Be concise and specific."""


def get_ollama_models() -> list[str]:
    """Fetch the list of models currently available in the local Ollama instance."""
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        resp.raise_for_status()
        return [m["name"] for m in resp.json().get("models", [])]
    except Exception:
        return []


def is_ollama_running() -> bool:
    try:
        requests.get(OLLAMA_BASE_URL, timeout=2)
        return True
    except Exception:
        return False


class PromptEngine:
    def __init__(self, model: str = "llama3.1:latest", base_url: str = OLLAMA_OPENAI_URL):
        self.client = OpenAI(base_url=base_url, api_key="ollama")
        self.model = model

    def _stream(self, messages: list[dict], temperature: float = 0.7) -> Generator[str, None, None]:
        """Yield text chunks from a streaming completion."""
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content

    def generate_stream(self, plain_text: str, extra_instructions: str = "") -> Generator[str, None, None]:
        user_message = f"Rewrite this as a better LLM prompt (output ONLY the prompt, no code):\n\n{plain_text}"
        if extra_instructions:
            user_message += f"\n\nAdditional preferences: {extra_instructions}"
        return self._stream([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ])

    def refine_stream(self, current_prompt: str, feedback: str) -> Generator[str, None, None]:
        return self._stream([
            {"role": "system", "content": REFINE_SYSTEM_PROMPT},
            {"role": "user", "content": f"Current prompt:\n\n{current_prompt}\n\nFeedback:\n{feedback}"},
        ])

    def analyze_stream(self, prompt: str) -> Generator[str, None, None]:
        return self._stream([
            {"role": "system", "content": ANALYZE_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ], temperature=0.5)
