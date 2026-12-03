"""MCP server exposing Pin2Brand to coding and creative AI agents with input sandboxing."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp < 2.0 fallback
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[no-redef]

from .exporter import run_pin2brand_pipeline
from .synthesizer import append_observation_to_board, refine_board_identity

mcp = MCPServer("pin2brand")


def validate_mcp_request(board_url: str, output_dir: str) -> Path:
    """Enforce security boundaries on MCP tool arguments (prevent path traversal & arbitrary local dir scans)."""
    raw_url = board_url.strip()
    allow_local = os.getenv("PIN2BRAND_MCP_ALLOW_LOCAL_DIRS", "").strip() == "1"

    if raw_url.startswith(("http://", "https://")):
        parsed = urlparse(raw_url)
        if "pinterest." not in parsed.netloc.lower():
            raise ValueError(
                f"MCP only permits Pinterest board URLs (got host '{parsed.netloc}')."
            )
    else:
        if not allow_local:
            raise ValueError(
                "Local directory scanning via MCP is disabled by default for security. "
                "Pass an https://pinterest.com/<user>/<board>/ URL or set PIN2BRAND_MCP_ALLOW_LOCAL_DIRS=1."
            )

    workspace_root = Path(os.getenv("PIN2BRAND_MCP_WORKSPACE_ROOT", str(Path.cwd()))).resolve()
    candidate_out = Path(output_dir)
    resolved_out = (
        candidate_out.resolve()
        if candidate_out.is_absolute()
        else (workspace_root / candidate_out).resolve()
    )
    if not resolved_out.is_relative_to(workspace_root):
        raise ValueError(
            f"Path traversal blocked: output_dir '{output_dir}' resolves outside workspace root '{workspace_root}'."
        )
    return resolved_out


@mcp.tool()
async def extract_pinterest_visual_identity(
    board_url: str,
    max_pins: int = 20,
    provider: str = "auto",
    offline: bool = False,
    output_dir: str = "output",
) -> dict[str, Any]:
    """Extract a Pinterest board's CIELAB color system, UI rules, W3C tokens, and generative prompts.

    Returns the generated artifact paths and the full VisualIdentityManifest dictionary.
    """
    safe_output_root = validate_mcp_request(board_url=board_url, output_dir=output_dir)
    result = await run_pin2brand_pipeline(
        board_url=board_url,
        output_root=safe_output_root,
        max_pins=max_pins,
        force_offline=offline,
        provider=provider,
    )
    return {
        "project_name": result["manifest"].project_name,
        "source_method": result["board"].source_method,
        "synthesis_mode": result["synthesis_mode"],
        "pins_downloaded": len(result["board"].pins),
        "output_dir": str(result["output_dir"].resolve()),
        "artifacts": {k: str(v.resolve()) for k, v in result["artifacts"].items()},
        "visual_identity": result["manifest"].model_dump(),
    }


def _resolve_safe_workspace_dir(target_dir: str) -> Path:
    workspace_root = Path(os.getenv("PIN2BRAND_MCP_WORKSPACE_ROOT", str(Path.cwd()))).resolve()
    candidate = Path(target_dir)
    resolved = (
        candidate.resolve()
        if candidate.is_absolute()
        else (workspace_root / candidate).resolve()
    )
    if not resolved.is_relative_to(workspace_root):
        raise ValueError(
            f"Path traversal blocked: '{target_dir}' resolves outside workspace root '{workspace_root}'."
        )
    return resolved


@mcp.tool()
async def append_visual_observation(
    board_dir: str,
    author: str,
    what_i_see: str,
    usable_elements: list[str] | None = None,
    avoid: list[str] | None = None,
    role: str = "art-direction",
    pin_index: int | None = None,
) -> dict[str, Any]:
    """Append a signed AI visual observation to an existing Pin2Brand board or specific pin (1-based).

    Preserves all prior AI observations (append-only) and re-exports AGENTS.md, SKILL.md,
    DESIGN_SYSTEM.md, visual-identity.json, and brand-preview.html.
    """
    safe_dir = _resolve_safe_workspace_dir(board_dir)
    manifest, artifacts = await asyncio.to_thread(
        append_observation_to_board,
        board_dir=safe_dir,
        author=author,
        what_i_see=what_i_see,
        usable_elements=usable_elements or [],
        avoid=avoid or [],
        role=role,
        pin_index=pin_index,
    )
    return {
        "project_name": manifest.project_name,
        "target": f"pin_{pin_index}" if pin_index is not None else "board",
        "board_observations_count": len(manifest.board_observations),
        "artifacts": {k: str(v.resolve()) for k, v in artifacts.items()},
    }


@mcp.tool()
async def refine_visual_identity(
    board_dir: str,
    author: str,
    archetype: str | None = None,
    summary: str | None = None,
    display_font: str | None = None,
    section_font: str | None = None,
    body_font: str | None = None,
    mono_font: str | None = None,
    brand_voice: str | None = None,
    mood_keywords: list[str] | None = None,
) -> dict[str, Any]:
    """0-API-Key refinement tool: update archetype, fonts, brand voice, or keywords after inspecting contact_sheet.jpg."""
    safe_dir = _resolve_safe_workspace_dir(board_dir)
    manifest, artifacts = await asyncio.to_thread(
        refine_board_identity,
        board_dir=safe_dir,
        author=author,
        archetype=archetype,
        summary=summary,
        display_font=display_font,
        section_font=section_font,
        body_font=body_font,
        mono_font=mono_font,
        brand_voice=brand_voice,
        mood_keywords=mood_keywords,
    )
    return {
        "project_name": manifest.project_name,
        "archetype": manifest.frontend_ui_rules.aesthetic_archetype,
        "google_fonts_import_url": manifest.typography.google_fonts_import_url,
        "artifacts": {k: str(v.resolve()) for k, v in artifacts.items()},
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
