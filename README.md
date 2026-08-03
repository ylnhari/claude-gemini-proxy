# Claude Gemini Proxy

A local LiteLLM gateway that routes supported client requests to the Google Gemini API. `start_claude.py` is an optional Claude Code adapter; the gateway itself is client-neutral.

## Overview

This project sets up a LiteLLM gateway that:
- Accepts requests from configured compatible clients
- Converts them to Google Gemini API calls
- Returns responses in the configured compatible format
- Supports multiple LLM models including Gemini, Gemma, and more

## Features

- 🚀 LiteLLM proxy for model routing
- 🔄 Optional client adapters, including Claude Code
- 📊 Multi-model support (Gemini, Gemma, and more)
- 🛠️ Easy configuration management
- 📝 Model availability checker
- ⚙️ Environment-based configuration

## Prerequisites

- **Python 3.11+** (download from [python.org](https://www.python.org/downloads/))
- **Google Gemini API key** (get from [ai.google.dev](https://ai.google.dev))
- An optional supported client adapter (Claude Code is needed only for `start_claude.py`)

## Setup Instructions

### Step 1: Clone/Navigate to Repository

```bash
cd claude-gemini-proxy
```

### Step 2: Install uv (Python Package Manager)

If you don't have `uv` installed, install it first:

**On Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**On macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify installation:
```bash
uv --version
```

### Step 3: Create Virtual Environment and Install Dependencies

Using uv (recommended):
```bash
uv sync
```

This will:
- Create a virtual environment automatically
- Install all project dependencies from `pyproject.toml`
- Download required packages (litellm, google-genai, python-dotenv, pyyaml)

**Activate the virtual environment (optional but recommended for running scripts):**

```bash
# On Windows PowerShell:
. .\.venv\Scripts\Activate.ps1

# On Windows Command Prompt (cmd.exe):
.venv\Scripts\activate.bat

# On macOS/Linux:
source .venv/bin/activate
```

**Alternative with pip:**
```bash
# Create venv manually
python -m venv venv

# Activate venv
# On Windows PowerShell:
. .\venv\Scripts\Activate.ps1
# On Windows Command Prompt:
venv\Scripts\activate.bat
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -e .
```

### Step 4: Configure Environment Variables

Copy the example configuration:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```ini
# Your Google Gemini API Key (REQUIRED)
GEMINI_API_KEY=your_google_gemini_api_key_here

# Proxy Configuration
PROXY_HOST=127.0.0.1
# PROXY_PORT=4000   # unset = use ports.json if present, else 4000
PROXY_CONFIG=litellm_config.yaml
PROXY_ENDPOINT=/v1/chat/completions

# Claude Code Settings
ANTHROPIC_MODEL=gemini-3.1-flash-lite
ANTHROPIC_API_KEY=sk-dummy
ANTHROPIC_AUTH_TOKEN=sk-dummy
CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1

# Model Checker Settings (tests directly against Gemini API)
TEST_PROMPT=Say 'Hello, I am available' in one sentence.
REQUEST_TIMEOUT=30
```

### Step 5: Setup Pre-commit Hooks (Optional but Recommended)

Pre-commit hooks automatically lint code and check for secrets before each commit.

**First, activate your virtual environment:**

```bash
# On Windows PowerShell:
. .\.venv\Scripts\Activate.ps1

# On Windows Command Prompt (cmd.exe):
.venv\Scripts\activate.bat

# On macOS/Linux:
source .venv/bin/activate
```

**Option A: Install dev dependencies with uv (if dependency-groups are configured):**

```bash
# Install dev dependencies (ruff, detect-secrets, pre-commit)
uv sync --group dev
```

**Option B: Install dev dependencies manually (recommended if Option A fails):**

```bash
# Install dev packages individually
uv pip install pre-commit ruff detect-secrets
```

**Then initialize pre-commit hooks in git:**

```bash
# Install pre-commit hooks into .git/hooks
pre-commit install

# (Optional) Run checks on all existing files
pre-commit run --all-files

# (Optional) Generate secrets baseline
detect-secrets scan --baseline .secrets.baseline
```

This enables:
- 🔍 **Ruff linting** - Fast Python linter with auto-fix
- 📝 **Code formatting** - Automatic code style formatting
- 🔐 **Secret detection** - Prevents accidental commits of API keys
- ✔️ **General checks** - YAML/JSON validation, large file checks, merge conflict detection

**Configuration:**
- Ruff exclusions are defined in `pyproject.toml` under `[tool.ruff]`
- Pre-commit hooks automatically use this configuration
- Generated files (`.json`, etc.) and `.venv/` are excluded from all checks

**What `pre-commit install` does:**
- Registers git hooks in `.git/hooks/pre-commit`
- Runs checks automatically before each `git commit`
- Prevents commits if checks fail (unless you use `git commit --no-verify`)

**Verify setup is complete:**
```bash
python scripts/list_gemini_models.py
```

If successful, you'll see a list of available Gemini models!

## Quick Start

### Terminal 1: Start the LiteLLM Proxy

```bash
python start_proxy.py
```

You should see:
```
Starting LiteLLM proxy on 127.0.0.1:4000 using config litellm_config.yaml...
```

### Optional: start the Claude Code adapter

```bash
python start_claude.py
```

This launches Claude Code configured to use the local gateway. Other clients should be configured with their own documented settings and the resolved local gateway endpoint.

## Usage

### List Available Models

Get all supported Gemini models categorized by type:

```bash
python scripts/list_gemini_models.py
```

This will output models organized by category and save them to `all_models.json`:
- **Multimodal Models** - Text, Image, Video, Audio support
- **Text-Only / Legacy Models** - Text-only models
- **Embedding Models** - For RAG and semantic search
- **Specialized Models** - Experimental and specialized models

### Check Model Availability

Test which models are currently available by sending direct requests to the Gemini API:

```bash
python scripts/model_checker.py
```

This script:
- Tests each model with actual text generation requests
- Directly calls the Gemini API (not through proxy)
- Saves results to `model_checker_results.json` showing:
  - ✅ **Available** - Model is working and responsive
  - ⚠️ **Rate Limited** - Model hit quota limits (can still be used)
  - ❌ **Not Found** - Model doesn't exist or is disabled
  - ❌ **Permission Denied** - API key doesn't have access
  - ❌ **Connection Errors** - Network or API issues

### Generate LiteLLM Configuration

Create an optimized LiteLLM configuration with tested-available general-purpose text models:

```bash
python scripts/llm_lite_config_generator.py
```

This script:
1. Loads model test results from `model_checker_results.json`
2. Loads model capabilities from `all_models.json`
3. Filters for **general-purpose text models** only:
   - ✅ Includes models that passed tests (status: "available")
   - ✅ Includes rate-limited models if they support text generation
   - ❌ Excludes specialized models: nano, banana, pro, deep research, audio, vision, embedding, etc.
4. Generates `litellm_config.yaml` with only production-ready text models

**Note:** Run `python scripts/list_gemini_models.py` and `python scripts/model_checker.py` first to generate required input files.

## Configuration Files

### `.env` (Local Configuration)
Set your environment variables here. Never commit this file to version control.

### `.env.example` (Template)
Template for environment variables. Share this with your team.

### `litellm_config.yaml` (Generated Configuration)
Generated LiteLLM configuration with tested-available models (created by `llm_lite_config_generator.py`).

**Important:** This file is generated from `model_checker_results.json` and only includes models that:
- Successfully respond to API requests
- Support general-purpose text generation
- Are not specialized/experimental models

## Project Structure

```
claude-gemini-proxy/
├── start_proxy.py                    # Start LiteLLM proxy server
├── start_claude.py                   # Start Claude Code with proxy
├── litellm_config.yaml               # Generated model configuration
├── all_models.json                   # All available models (generated)
├── model_checker_results.json        # Model availability status (generated)
├── .env                              # Environment variables (local)
├── .env.example                      # Environment template
├── .pre-commit-config.yaml           # Pre-commit hooks configuration
├── pyproject.toml                    # Project dependencies
├── README.md                         # This file
├── activate.ps1                      # PowerShell activation script
└── scripts/
    ├── list_gemini_models.py         # List all available models
    ├── model_checker.py              # Check model availability
    ├── model_utils.py                # Shared utilities module
    └── llm_lite_config_generator.py  # Generate LiteLLM config
```

## Environment Variables Reference

### Required Variables

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | **REQUIRED** - Your Google Gemini API key from [ai.google.dev](https://ai.google.dev) |

### Proxy Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `PROXY_HOST` | `127.0.0.1` | Host the proxy binds. Passed to litellm as `--host`. Keep it loopback: this gateway is unauthenticated and injects your `GEMINI_API_KEY` into every request. |
| `PROXY_PORT` | `4000` | Port. Resolution order: `--port` > `PROXY_PORT` > a `ports.json` registry entry for `claude-gemini-proxy` (if you keep one) > `4000`. Leave it unset to let the registry decide. |
| `PROXY_CONFIG` | `litellm_config.yaml` | Path to LiteLLM config (generated by `llm_lite_config_generator.py`) |
| `PROXY_ENDPOINT` | `/v1/chat/completions` | OpenAI-compatible API endpoint path |

### Claude Code Integration

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_MODEL` | `gemini-3.1-flash-lite` | Model to use with Claude Code (must be in config) |
| `ANTHROPIC_API_KEY` | `sk-dummy` | Dummy API key for Claude (proxy intercepts requests) |
| `ANTHROPIC_AUTH_TOKEN` | `sk-dummy` | Dummy auth token for Claude (proxy intercepts requests) |
| `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` | `1` | Disable experimental Claude features for stability |

### Model Testing (model_checker.py)

| Variable | Default | Description |
|----------|---------|-------------|
| `TEST_PROMPT` | `Say 'Hello, I am available' in one sentence.` | Prompt used to test model availability |
| `REQUEST_TIMEOUT` | `30` | Request timeout in seconds for API calls |

### Notes on Dummy Credentials

The `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` are set to dummy values because:
- Claude Code connects to `localhost:4000` (your proxy)
- The proxy intercepts and routes requests to Gemini API
- The actual authentication is handled via `GEMINI_API_KEY`
- Claude Code doesn't need real Anthropic credentials

## How It Works

### Workflow Overview

The system follows a three-step workflow to generate and use the LiteLLM configuration:

```
Step 1: Fetch Models
┌─────────────────────────────────────┐
│ list_gemini_models.py               │
│ Fetches all Gemini models from API  │
│ Outputs: all_models.json            │
└─────────────────────────────────────┘
                  ↓
Step 2: Test Models
┌─────────────────────────────────────┐
│ model_checker.py                    │
│ Tests each model with text requests │
│ Outputs: model_checker_results.json │
└─────────────────────────────────────┘
                  ↓
Step 3: Generate Config
┌─────────────────────────────────────┐
│ llm_lite_config_generator.py        │
│ Filters & generates configuration   │
│ Inputs: test results + model list   │
│ Outputs: litellm_config.yaml        │
└─────────────────────────────────────┘
                  ↓
Step 4: Use With Proxy
┌─────────────────────────────────────┐
│ start_proxy.py                      │
│ Launches LiteLLM proxy with config  │
│ Ready for Claude Code integration   │
└─────────────────────────────────────┘
```

### Shared Utilities Module

`scripts/model_utils.py` provides core utilities used by all other scripts:

- **`fetch_and_categorize_models(api_key)`** - Fetch models from Gemini API with categorization
  - Returns models organized by type (Multimodal, Text-Only, Embedding, Specialized)

- **`load_models_from_json(json_path)`** - Load cached models from `all_models.json`
  - Used for fast access without hitting the API

- **`save_models_to_json(models, output_path)`** - Persist models to JSON for caching
  - Enables offline usage and faster iterations

- **`categorize_model(model_obj)`** - Categorize individual models by capability
  - Checks for text generation, multimodal, embedding support

This eliminates code duplication and ensures consistent model handling across all scripts.

### Filtering Logic

The `llm_lite_config_generator.py` applies intelligent filtering:

**Included Models:**
- ✅ Models with `status == "available"` (passed direct API test)
- ✅ Rate-limited models that support text generation

**Excluded Models:**
- ❌ Models matching keywords: nano, banana, pro, deep, research, audio, speech, vision, embedding, agentic, exp
- ❌ Models with non-text focused purposes
- ❌ Experimental or specialized-only models

This ensures your `litellm_config.yaml` only contains production-ready, general-purpose text models.

## Supported Models

### Gemini 2.5 Series (Stable/GA)
- `gemini-2.5-pro` - Most capable model
- `gemini-2.5-flash` - Balanced performance/speed
- `gemini-2.5-flash-lite` - Lightweight, fast
- `gemini-2.5-flash-tts` - Text-to-speech capable

### Gemini 3.x Series (Preview - Requires Paid Plan)
- `gemini-3-flash` - Flash tier (preview)
- `gemini-3.1-flash-lite` - Lightweight (preview)
- `gemini-3.1-pro` - Pro tier (preview)

### Other Models
- `gemma-4-31b` - Open-source model

For the latest model availability, run:
```bash
python scripts/list_gemini_models.py
```

## Troubleshooting

### "GEMINI_API_KEY not found"
Make sure you've:
1. Created `.env` file from `.env.example`
2. Added your actual Google Gemini API key
3. Both `start_proxy.py` and `start_claude.py` are loading the `.env` file

### Port 4000 already in use
Either:
- Change `PROXY_PORT` in `.env`
- Kill the process using port 4000

### Claude Code won't connect
1. Ensure proxy is running on the correct port
2. Check `ANTHROPIC_BASE_URL` is set to `http://127.0.0.1:{resolved port}`
3. Verify firewall allows localhost connections

### Model not available error
1. Verify your Gemini API key is valid
2. Check model is listed: `python scripts/list_gemini_models.py`
3. Check availability: `python scripts/model_checker.py`
4. Ensure model is in `litellm_config.yaml`

## Development

### Add a New Model

1. Update `litellm_config.yaml` with the new model
2. Add to `MODELS_TO_TEST` in `.env.example`
3. Run `python scripts/model_checker.py` to verify it works

### Customize Request Timeout

Update the `REQUEST_TIMEOUT` in `.env`:
```ini
REQUEST_TIMEOUT=60  # Set to 60 seconds
```

### Use Different Proxy Port

Update `PROXY_PORT` in `.env`:
```ini
PROXY_PORT=5000  # Change from 4000 to 5000
```

## Contributing

To contribute improvements:
1. Test your changes locally
2. Update `.env.example` if adding new variables
3. Update `README.md` for significant changes
4. Follow existing code style

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
1. Check this README's troubleshooting section
2. Review the `.env.example` for proper configuration
3. Run diagnostic scripts: `list_gemini_models.py` and `model_checker.py`

## Links

- [LiteLLM Documentation](https://docs.litellm.ai/docs/)
- [Google Gemini API](https://ai.google.dev/)
- [Claude Code Setup](https://docs.anthropic.com)
