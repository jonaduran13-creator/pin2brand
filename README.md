# Pin2Brand

> **Turn any Pinterest board (or local moodboard folder) into an Agent-Ready Visual Identity Kit.**
> Stop AI coding agents from defaulting to generic indigo SaaS templates.

[![CI](https://github.com/jonaduran13-creator/pin2brand/actions/workflows/ci.yml/badge.svg)](https://github.com/jonaduran13-creator/pin2brand/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![MCP Compatible](https://img.shields.io/badge/MCP-FastMCP%20%2F%20MCPServer-00c853.svg)](src/pin2brand/mcp_server.py)
[![W3C Design Tokens](https://img.shields.io/badge/Design%20Tokens-W3C%20DTCG-ff6f00.svg)](src/pin2brand/exporter.py)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-B13B29.svg)](https://jonaduran13-creator.github.io/pin2brand/)

👉 **[Open Interactive Live Studio Demo (Coyote Burguer)](https://jonaduran13-creator.github.io/pin2brand/)**

![Pin2Brand Coyote Burguer Contact Sheet](examples/coyote-burguer/contact_sheet.jpg)

---

## Why Pin2Brand?

When you ask an AI coding agent (**Antigravity, Cursor, Claude Code, Windsurf, Bolt, v0**) to build an app or landing page without strict visual tokens, it almost always outputs the same purple/indigo Tailwind layout. Meanwhile, your real visual inspiration lives on **Pinterest** or in a folder of saved images.

**Pin2Brand** bridges that gap:
1. **Scrapes** any public Pinterest board (via internal `BoardResource`/`BoardFeedResource` API, RSS upgrade, or HTML hydration) — or ingests any **local image folder**.
2. **Computes deterministic Color & Texture Math**: Runs **K-Means clustering in perceptual CIELAB (`L*a*b*`) space**, measures **2D Laplacian surface grain** and **earth-tone balance**, and verifies **WCAG 2.1 contrast ratios**.
3. **Extracts Real Visual Assets (`assets/`)**: Generates a seamless photographic surface tile (`texture_surface.jpg`), a high-pass physical grain overlay (`texture_grain.png`), traced SVG silhouettes (`motif_*.svg`) with measured angularity/shape language, and a repeatable SVG motif pattern (`pattern_motifs.svg`).
4. **Collaborative Multi-AI Visual Ledger**: Every AI model or coding agent that inspects the board or individual pins leaves signed, append-only observations (`what_i_see`, `usable_elements`, `avoid`) via `pin2brand observe` or MCP `append_visual_observation` — so future AIs build on prior observations instead of starting from scratch.
5. **Exports Multi-Agent & Design Artifacts** ready to drop into your repo, Figma, or image generator.

---

## Quick Start

### 1. Run with `uv` (Local Clone)

```bash
git clone https://github.com/jonaduran13-creator/pin2brand.git
cd pin2brand
uv sync

# Analyze a public Pinterest board:
uv run pin2brand analyze "https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/"

# Or analyze a local folder of moodboard images:
uv run pin2brand analyze ./my-inspiration-folder
```

### 2. Run in One Command via `uvx` (Zero Install)

```bash
uvx --from git+https://github.com/jonaduran13-creator/pin2brand pin2brand analyze "https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/"
```

---

## Exported Multi-Agent Artifacts & Real Visual Assets

Every run creates `output/<board-slug>/` with:

| File / Directory | Target Audience / Tool | Purpose |
| :--- | :--- | :--- |
| **`visual-identity.json`** | Scripts, SDKs, Custom Agents | Master Pydantic-validated JSON schema (colors, fonts, UI rules, prompts, pin tags & **AI Visual Ledger**) |
| **`assets/`** | Front-End CSS, Web & Brand Designers | Real extracted seamless `texture_surface.jpg`, high-pass `texture_grain.png`, traced SVG silhouettes `motif_*.svg` & `pattern_motifs.svg` |
| **`AGENTS.md`** | **Antigravity, Claude Code, Codex** | Drop into your project root so coding agents obey tokens, anti-patterns & read prior AI observations |
| **`cursor-visual-identity.mdc`** | **Cursor IDE** | Drop into `.cursor/rules/` (`alwaysApply: true`, token-driven React/Tailwind blueprints) |
| **`SKILL.md`** | **Agent Skills** | Installable agent skill with YAML frontmatter (`<slug>-visual-identity`) |
| **`DESIGN_SYSTEM.md`** | Humans & Coding Agents | Complete Markdown design system specification + per-pin AI Visual Ledger |
| **`tokens.w3c.json`** | **Figma (Tokens Studio) & Style Dictionary** | Official W3C Design Tokens Community Group §9.6 (`$value`, `$type`, structured shadow objects) |
| **`tokens.css`** | Front-End Apps (CSS / Vite / Next.js) | Native `:root` CSS Custom Properties (`--brand-bg-primary`, `--brand-grain-url`, `--brand-pattern-url`, etc.) |
| **`tailwind.theme.json`** | Tailwind CSS | Theme extension object for `tailwind.config.js` |
| **`generative-prompts.json`** | **Midjourney, Flux, Imagen / Nano Banana** | Ready-to-paste `/imagine` commands, negative prompts, and local `--sref` paths |
| **`brand-preview.html`** | Interactive Browser Studio | Live UI Playground with real extracted textures/grain, Pin Autopsy, 4 UI views, Before/After toggle & 9-tab Payload Inspector |
| **`contact_sheet.jpg`** | Multimodal Vision LLMs & Art Directors | Dynamic-height numbered moodboard mosaic with global and per-pin CIELAB swatches |

---

## Collaborative Multi-AI Visual Ledger (`observe`)

Every AI model or coding agent that inspects a board can append signed, **append-only** observations (both board-wide and per-pin) without erasing prior models' notes. Re-running `pin2brand analyze` automatically preserves and passes prior observations to the next Vision model.

```bash
# Append a pin-specific observation (1-based index):
uv run pin2brand observe output/coyote-burguer \
  --author "claude-sonnet" --role "art-direction" --pin 2 \
  --saw "Angular red coyote silhouette under an 8-point star on slate blue paper" \
  --use "Use the 8-point star as a loyalty stamp badge"

# Append a board-wide observation:
uv run pin2brand observe output/coyote-burguer \
  --author "gemini-2.5-flash" --role "ui-engineering" \
  --saw "Desert terracotta + cobalt ceramic contrast with raw sandstone grain" \
  --use "Overlay assets/texture_grain.png at 14-28% opacity"
```

---

## Connect as an MCP Server (Antigravity / Claude Desktop / Cursor)

Works on **macOS, Linux, and Windows** with zero manual cloning via `uvx`:

```json
{
  "mcpServers": {
    "pin2brand": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/jonaduran13-creator/pin2brand",
        "pin2brand-mcp"
      ]
    }
  }
}
```

Available MCP tools (hardened against path traversal):
1. **`extract_pinterest_visual_identity(board_url, max_pins=20, provider="auto", offline=False, output_dir="output")`**
2. **`append_visual_observation(board_dir, author, what_i_see, usable_elements=[], avoid=[], role="art-direction", pin_index=None)`**

Then ask your agent:
> *"Call `extract_pinterest_visual_identity` on `https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/`, inspect the board, append your own visual observations via `append_visual_observation`, and build our landing page using those exact tokens."*

---

## Vision Providers (`--provider`)

Pin2Brand works **out of the box with zero API keys** using its CIELAB + Laplacian texture heuristic engine, and upgrades automatically when a Vision LLM is available:

```bash
# Auto-detect (uses GEMINI_API_KEY -> OPENAI_API_KEY -> deterministic heuristic)
uv run pin2brand analyze "<url>" --provider auto

# Google Gemini Vision
export GEMINI_API_KEY="your-key"
uv run pin2brand analyze "<url>" --provider gemini --model gemini-2.5-flash

# OpenAI Vision
export OPENAI_API_KEY="your-key"
uv run pin2brand analyze "<url>" --provider openai --model gpt-4o

# 100% Free Local Vision via Ollama
uv run pin2brand analyze "<url>" --provider ollama --model llama3.2-vision

# Deterministic Offline Math Engine
uv run pin2brand analyze "<url>" --offline
```

### Private / Secret Pinterest Boards

If your Pinterest profile or board is private, pass an exported `cookies.json` / `cookies.txt` or set `PINTEREST_SESSION_COOKIE`:

```bash
uv run pin2brand analyze "<private-board-url>" --cookies cookies.json
```

---

## Running Tests

```bash
uv sync --extra dev
uv run pytest -v
```

## License

Released under the [MIT License](LICENSE).
