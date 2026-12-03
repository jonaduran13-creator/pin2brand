"""Pin2Brand CLI powered by Typer and Rich."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .exporter import run_pin2brand_pipeline
from .scraper import BoardAccessError
from .synthesizer import append_observation_to_board, refine_board_identity

app = typer.Typer(
    name="pin2brand",
    help="Compile a public Pinterest board or local image folder into an Agent-Ready Visual Identity Kit.",
    no_args_is_help=True,
)
console = Console()


@app.callback()
def main_callback() -> None:
    """Pin2Brand CLI root."""


@app.command()
def analyze(
    board_url: str = typer.Argument(..., help="Pinterest board URL or path to a local image folder"),
    max_pins: int = typer.Option(24, "--max-pins", "-n", min=1, max=60, help="Max images to extract"),
    provider: str = typer.Option(
        "auto",
        "--provider",
        "-p",
        help="Vision provider: auto | gemini | openai | ollama | offline",
    ),
    model: str = typer.Option("gemini-2.5-flash", "--model", "-m", help="Vision model name"),
    offline: bool = typer.Option(False, "--offline", help="Force deterministic heuristic synthesis"),
    cookies: Optional[Path] = typer.Option(None, "--cookies", "-c", help="Optional cookies.json or cookies.txt"),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Root output directory"),
) -> None:
    """Analyze a Pinterest board or local folder and export JSON, AGENTS.md, Cursor .mdc, W3C tokens, CSS, Prompts, and HTML Studio."""
    console.print(
        Panel.fit(
            f"[bold cyan]Pin2Brand[/bold cyan]  |  Target: [white]{board_url}[/white]\n"
            f"Max pins: {max_pins}  |  Provider: {provider}  |  Model: {model}  |  Offline: {offline}",
            border_style="cyan",
        )
    )

    try:
        with console.status("[bold green]Extracting references, computing CIELAB + texture metrics & compiling identity..."):
            result = asyncio.run(
                run_pin2brand_pipeline(
                    board_url=board_url,
                    output_root=output_dir,
                    max_pins=max_pins,
                    model_name=model,
                    force_offline=offline,
                    provider=provider,
                    cookies_path=cookies,
                )
            )
    except BoardAccessError as exc:
        console.print(f"\n[bold red]Pinterest Access Error:[/bold red] {exc}")
        raise typer.Exit(code=2)
    except Exception as exc:
        console.print(f"\n[bold red]Pipeline Error:[/bold red] {exc}")
        raise typer.Exit(code=1)

    board = result["board"]
    math_report = result["math_report"]
    manifest = result["manifest"]
    artifacts = result["artifacts"]
    mode = result["synthesis_mode"]

    console.print(
        f"\n[bold green]Done![/bold green] Extracted [bold]{len(board.pins)}[/bold] pins via "
        f"[cyan]{board.source_method}[/cyan] | Synthesis: [magenta]{mode}[/magenta]\n"
        f"Archetype: [bold yellow]{manifest.frontend_ui_rules.aesthetic_archetype}[/bold yellow]\n"
        f"Surface: [white]{math_report.surface_character}[/white] (Grain={math_report.texture_grain_score}, Earth={math_report.earth_tone_ratio}%) | "
        f"Keywords: [dim]{', '.join(manifest.mood_keywords)}[/dim]"
    )

    # Color Palette Table
    color_table = Table(title=f"Extracted Color System — {manifest.project_name}")
    color_table.add_column("Role", style="bold")
    color_table.add_column("Swatch")
    color_table.add_column("HEX", style="cyan")
    color_table.add_column("Name")
    color_table.add_column("Contrast Ink")

    tokens = [
        ("BG Primary", manifest.color_system.background_primary),
        ("BG Secondary", manifest.color_system.background_secondary),
        ("Surface Card", manifest.color_system.surface_card),
        ("Text Primary", manifest.color_system.text_primary),
        ("Text Secondary", manifest.color_system.text_secondary),
        ("Accent Primary", manifest.color_system.accent_primary),
        ("Accent Secondary", manifest.color_system.accent_secondary),
    ]
    for label, tok in tokens:
        color_table.add_row(
            label,
            f"[{tok.hex}]██████[/{tok.hex}]",
            tok.hex,
            tok.name,
            tok.contrast_text_hex,
        )
    console.print(color_table)

    # Generated Artifacts Table
    art_table = Table(title="Generated Multi-Agent Artifacts")
    art_table.add_column("Artifact", style="bold green")
    art_table.add_column("Path")
    for key, path in artifacts.items():
        art_table.add_row(key, str(path.resolve()))
    console.print(art_table)


@app.command()
def observe(
    board_dir: Path = typer.Argument(..., help="Path to an existing Pin2Brand output folder (containing visual-identity.json)"),
    author: str = typer.Option(..., "--author", "-a", help="Model or agent name signing this observation"),
    saw: str = typer.Option(..., "--saw", "-s", help="Concrete description of what you observed in the pin or board"),
    use: list[str] = typer.Option([], "--use", "-u", help="Repeatable: visual element that SHOULD be used"),
    avoid: list[str] = typer.Option([], "--avoid", help="Repeatable: visual pitfall to avoid"),
    role: str = typer.Option("art-direction", "--role", "-r", help="Lens: art-direction | texture-craft | ui-engineering | color-math"),
    pin: Optional[int] = typer.Option(None, "--pin", "-p", min=1, help="1-based pin index (omit to annotate the whole board)"),
) -> None:
    """Append a signed AI visual observation to a pin or board and re-sync all exported agent files."""
    try:
        manifest, _artifacts = append_observation_to_board(
            board_dir=board_dir,
            author=author,
            what_i_see=saw,
            usable_elements=use,
            avoid=avoid,
            role=role,
            pin_index=pin,
        )
    except Exception as exc:
        console.print(f"[bold red]Observe Error:[/bold red] {exc}")
        raise typer.Exit(code=1)

    target_label = f"Pin #{pin}" if pin is not None else f"Board '{manifest.project_name}'"
    console.print(
        f"[bold green]Observation recorded![/bold green] Author: [cyan]{author}[/cyan] -> {target_label}\n"
        f"Synced visual-identity.json, AGENTS.md, SKILL.md, DESIGN_SYSTEM.md & brand-preview.html."
    )


@app.command()
def refine(
    board_dir: Path = typer.Argument(..., help="Path to an existing Pin2Brand output folder"),
    author: str = typer.Option(..., "--author", "-a", help="Chat agent or designer signing the refinement"),
    archetype: Optional[str] = typer.Option(None, "--archetype", help="Updated aesthetic archetype"),
    summary: Optional[str] = typer.Option(None, "--summary", help="Updated brand essence summary"),
    display_font: Optional[str] = typer.Option(None, "--display-font", help="Google Fonts display family"),
    section_font: Optional[str] = typer.Option(None, "--section-font", help="Google Fonts section heading family"),
    body_font: Optional[str] = typer.Option(None, "--body-font", help="Google Fonts body family"),
    mono_font: Optional[str] = typer.Option(None, "--mono-font", help="Google Fonts monospace family"),
    voice: Optional[str] = typer.Option(None, "--voice", help="Updated brand voice description"),
) -> None:
    """0-API-Key refinement: let a chat agent who inspected contact_sheet.jpg upgrade archetype, fonts, or voice."""
    try:
        manifest, _artifacts = refine_board_identity(
            board_dir=board_dir,
            author=author,
            archetype=archetype,
            summary=summary,
            display_font=display_font,
            section_font=section_font,
            body_font=body_font,
            mono_font=mono_font,
            brand_voice=voice,
        )
    except Exception as exc:
        console.print(f"[bold red]Refine Error:[/bold red] {exc}")
        raise typer.Exit(code=1)

    console.print(
        f"[bold green]Refined![/bold green] Updated '{manifest.project_name}' by [cyan]{author}[/cyan].\n"
        f"Archetype: [yellow]{manifest.frontend_ui_rules.aesthetic_archetype}[/yellow] | "
        f"Display Font: [magenta]{manifest.typography.display_heading.family_recommended}[/magenta]"
    )


if __name__ == "__main__":
    app()
