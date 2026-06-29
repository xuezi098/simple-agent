# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Simple Agent is a lightweight AI agent framework with a plugin-based architecture for LLM providers, tools, and memory systems. The design philosophy is simplicity and extensibility—each component is a small, well-defined module.

## Build & Development Commands

```bash
# Install in development mode
pip install -e .

# Install with all dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run a single test file
pytest tests/test_basic.py -v

# Format code
black .

# Type checking
mypy simple_agent/

# Run the CLI
python -m simple_agent --chat "your message"
python -m simple_agent --interactive
```

## Architecture

The framework follows a **provider pattern** with three pluggable subsystems:

### Core Components (`core/`)

- **`LLM` (abstract base)**: Defines `chat()`, `get_tool_calls()`, `get_content()`. All providers implement this interface.
- **`Agent`**: Orchestrates the agent loop—receives user input, calls LLM, detects tool calls, executes tools, feeds results back. The loop runs up to `max_iterations` times.
- **`Tool` / `ToolRegistry`**: Tools are Python functions decorated with `@tool`. The registry auto-generates JSON Schema from function signatures (type hints + inspect). Tools are passed to LLMs as OpenAI-compatible function definitions.

### LLM Providers (`core/llm.py`)

Three concrete providers, all implementing the `LLM` ABC:
- **`DeepSeekProvider`**: Primary provider for this project. Base URL: `https://api.deepseek.com`
- **`OpenAIProvider`**: Supports custom `base_url` for OpenAI-compatible APIs
- **`OllamaProvider`**: Local models via Ollama HTTP API

Key pattern: providers must normalize their response format to extract `tool_calls` and `content` consistently.

### Memory (`memory/memory.py`)

Two-tier memory system:
- **Short-term**: Rolling buffer (default 50 messages), used as conversation context
- **Long-term**: Persistent facts, stored via JSON file. Included as system message prefix.

### Tools (`tools/`)

Built-in tools: `calculator`, `web_search`, `read_file`, `write_file`. File operations have path safety checks (`ALLOWED_DIRECTORIES`).

Adding a new tool: decorate a function with `@tool(description="...")`. Parameter types are inferred from type hints.

## Key Design Patterns

1. **LLM Response Normalization**: All providers return raw API response dicts. `get_tool_calls()` and `get_content()` extract standardized fields—this is the adapter layer between different API formats.

2. **Tool Schema Auto-generation**: `Tool._generate_parameters()` uses `inspect.signature()` and `get_type_hints()` to build JSON Schema. No manual schema definitions needed.

3. **Agent Loop**: The core loop in `Agent.run()` is: call LLM → check for tool calls → execute tools → append results → repeat. Exits when no tool calls are returned.

4. **Memory Integration**: `Agent._build_messages()` assembles context from system prompt + long-term memory (as system message) + short-term history.

## Configuration

API keys are managed via environment variables:
- `DEEPSEEK_API_KEY` for DeepSeek
- `OPENAI_API_KEY` for OpenAI

See `config_example.py` for patterns (env vars, .env files, direct config).
