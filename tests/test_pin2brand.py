"""Automated test suite for Pin2Brand (NumPy K-Means++, CIEDE2000, W3C DTCG §9.6, MCP security, and parametric heuristics)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

from pin2brand.exporter import run_pin2brand_pipeline
from pin2brand.mcp_server import validate_mcp_request
from pin2brand.scraper import parse_pinterest_board_url
from pin2brand.synthesizer import _sanitize_css_declaration_value
from pin2brand.vision_math import (
    _kmeans_plusplus_numpy,
    _lab_to_rgb,
    _rgb_to_lab,
    delta_e_cie76,
    delta_e_ciede2000,
    hex_to_rgb,
    rgb_to_hex,
    wcag_contrast_ratio,
)


def test_parse_pinterest_board_url_variants() -> None:
    url, host, user, slug = parse_pinterest_board_url(
        "https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/"
    )
    assert host == "mx.pinterest.com"
    assert user == "jonathanduransandoval"
    assert slug == "coyote-burguer"
    assert url == "https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/"

    _url2, _host2, user2, slug2 = parse_pinterest_board_url(
        "https://www.pinterest.com/user123/my-board.rss"
    )
    assert user2 == "user123"
    assert slug2 == "my-board"


def test_pure_numpy_kmeans_ciede2000_and_wcag() -> None:
    sample_rgb = np.array([[244, 239, 230], [177, 59, 41], [30, 27, 24]], dtype=np.uint8)
    lab = _rgb_to_lab(sample_rgb)
    reconstructed = _lab_to_rgb(lab)
    assert np.allclose(sample_rgb, reconstructed, atol=2)

    # Verify CIEDE2000 properties: identity = 0, symmetry, and perceptual differentiation
    assert delta_e_ciede2000((177, 59, 41), (177, 59, 41)) == pytest.approx(0.0, abs=1e-6)
    d12 = delta_e_ciede2000((177, 59, 41), (104, 150, 216))
    d21 = delta_e_ciede2000((104, 150, 216), (177, 59, 41))
    assert d12 == pytest.approx(d21, abs=1e-6)
    assert d12 > 35.0

    # Verify pure NumPy BLAS K-Means++ separates 2 clear clusters
    cluster_a = np.tile(np.array([10.0, 0.0, 0.0]), (50, 1))
    cluster_b = np.tile(np.array([90.0, 20.0, 30.0]), (50, 1))
    data = np.vstack([cluster_a, cluster_b])
    centers, labels = _kmeans_plusplus_numpy(data, k=2, seed=42)
    assert centers.shape == (2, 3)
    assert len(set(labels.tolist())) == 2

    ratio = wcag_contrast_ratio(hex_to_rgb("#F4EFE6"), hex_to_rgb("#1E1B18"))
    assert ratio >= 12.0
    assert rgb_to_hex((177, 59, 41)) == "#B13B29"


def test_parametric_minimal_burger_and_valid_css_shadow(tmp_path: Path) -> None:
    """Ensure a low-saturation smooth board named 'Japanese Burger' gets Minimalist Editorial rules and valid CSS shadow."""
    src_folder = tmp_path / "minimalist-japanese-burger"
    src_folder.mkdir()

    for idx, gray_val in enumerate([238, 224, 210, 42], start=1):
        img = Image.new("RGB", (300, 300), (gray_val, gray_val, gray_val - 4))
        img.save(src_folder / f"minimal_{idx:02d}.jpg", format="JPEG")

    result = asyncio.run(
        run_pin2brand_pipeline(
            board_url=str(src_folder),
            output_root=tmp_path / "out_minimal",
            max_pins=10,
            force_offline=True,
        )
    )
    manifest = result["manifest"]
    assert "Minimalist" in manifest.frontend_ui_rules.aesthetic_archetype
    assert manifest.frontend_ui_rules.border_style.startswith("1px solid")
    assert manifest.frontend_ui_rules.shadow_style == "none"
    assert "(" not in manifest.frontend_ui_rules.shadow_style
    assert manifest.typography.display_heading.family_recommended == "Instrument Serif"

    assert _sanitize_css_declaration_value("4px 4px 0px #1E1B18 (Hard offset shadow)", "none") == "4px 4px 0px #1E1B18"
    assert _sanitize_css_declaration_value("0 6px 18px rgba(10, 20, 30, 0.2)", "none") == "0 6px 18px rgba(10, 20, 30, 0.2)"


def test_end_to_end_local_folder_w3c_dtcg_and_templates(tmp_path: Path) -> None:
    """Verify full pipeline produces portable paths, W3C DTCG §9.6 structured shadow, and distinct agent files."""
    src_folder = tmp_path / "desert-coyote-mood"
    src_folder.mkdir()

    palettes = [
        [(177, 59, 41), (212, 185, 155)],
        [(198, 62, 48), (106, 128, 138)],
        [(163, 151, 138), (205, 181, 155)],
        [(42, 40, 45), (92, 137, 202)],
        [(100, 99, 83), (177, 59, 41)],
    ]
    for idx, (col_a, col_b) in enumerate(palettes, start=1):
        img = Image.new("RGB", (320, 400), col_a)
        draw = ImageDraw.Draw(img)
        draw.rectangle([40, 40, 280, 360], fill=col_b)
        img.save(src_folder / f"sample_{idx:02d}.jpg", format="JPEG")

    out_root = tmp_path / "out"
    result = asyncio.run(
        run_pin2brand_pipeline(
            board_url=str(src_folder),
            output_root=out_root,
            max_pins=10,
            force_offline=True,
        )
    )

    artifacts = result["artifacts"]
    manifest_raw = artifacts["visual_identity_json"].read_text(encoding="utf-8")
    prompts_raw = artifacts["generative_prompts_json"].read_text(encoding="utf-8")
    assert "C:\\\\" not in manifest_raw and "Users" not in manifest_raw
    assert "C:\\\\" not in prompts_raw and "Users" not in prompts_raw
    assert '"local_path": "references/pin_01.jpg"' in manifest_raw

    # Verify W3C DTCG §9.6 structured shadow object
    w3c_data = json.loads(artifacts["w3c_tokens_json"].read_text(encoding="utf-8"))
    shadow_val = w3c_data["brand"]["shadow"]["default"]["$value"]
    assert isinstance(shadow_val, dict)
    assert {"color", "offsetX", "offsetY", "blur", "spread"} == set(shadow_val.keys())

    # Verify each agent file has a distinct purpose-built template
    design_md = artifacts["design_system_md"].read_text(encoding="utf-8")
    agents_md = artifacts["agents_md"].read_text(encoding="utf-8")
    cursor_mdc = artifacts["cursor_rules_mdc"].read_text(encoding="utf-8")
    skill_md = artifacts["skill_md"].read_text(encoding="utf-8")

    assert len({design_md, agents_md, cursor_mdc, skill_md}) == 4
    assert "Pre-Commit UI Verification Checklist" in agents_md
    assert "Token-Driven JSX / Tailwind Component Blueprints" in cursor_mdc
    assert "var(--brand-accent-primary)" in cursor_mdc
    assert "Skill Workflow:" in skill_md

    # Verify WCAG AA (>= 4.5:1) on all 9 color tokens AND text_primary vs text_secondary Delta-E
    cs = result["manifest"].color_system
    for tok in [
        cs.background_primary,
        cs.background_secondary,
        cs.surface_card,
        cs.text_primary,
        cs.text_secondary,
        cs.accent_primary,
        cs.accent_secondary,
        cs.semantic_warning,
        cs.semantic_success,
    ]:
        assert wcag_contrast_ratio(hex_to_rgb(tok.hex), hex_to_rgb(tok.contrast_text_hex)) >= 4.5

    assert delta_e_ciede2000(hex_to_rgb(cs.text_primary.hex), hex_to_rgb(cs.text_secondary.hex)) >= 10.0
    assert delta_e_ciede2000(hex_to_rgb(cs.accent_primary.hex), hex_to_rgb(cs.accent_secondary.hex)) >= 14.0

    html_raw = artifacts["brand_preview_html"].read_text(encoding="utf-8")
    assert "hydratePinCanvasesFromContactSheet" in html_raw
    assert "payloadVersions" in html_raw


def test_simulator_is_dynamic_and_gemini_uses_rest(tmp_path: Path, monkeypatch) -> None:
    """Studio copy must come from the board (no leaked demo brand), and Gemini must go through plain httpx REST."""
    src = tmp_path / "french-perfume-atelier"
    src.mkdir()
    for i, (a, b) in enumerate([((235, 228, 218), (120, 90, 70)), ((30, 30, 34), (200, 170, 120))], start=1):
        img = Image.new("RGB", (300, 300), a)
        ImageDraw.Draw(img).ellipse([90, 90, 210, 210], fill=b)
        img.save(src / f"p{i}.jpg", format="JPEG")

    result = asyncio.run(
        run_pin2brand_pipeline(board_url=str(src), output_root=tmp_path / "out", max_pins=5, force_offline=True)
    )
    html = result["artifacts"]["brand_preview_html"].read_text(encoding="utf-8")
    for leaked in ["COYOTE", "MXN", "mezquite", "MEZQUITE", "Taza de Barro"]:
        assert leaked not in html
    assert "Welcome to French Perfume Atelier" in html
    assert "FRENCH PERFUME ATELIER" in html  # hero title derives from the board
    assert '"visual-identity.json":' not in html  # manifest embedded once, not duplicated in payloadVersions

    from pin2brand import synthesizer

    captured: dict = {}

    class FakeResp:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {"candidates": [{"content": {"parts": [{"text": result["manifest"].model_dump_json()}]}}]}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["headers"] = kwargs.get("headers", {})
        return FakeResp()

    monkeypatch.setattr(synthesizer.httpx, "post", fake_post)
    manifest = synthesizer._synthesize_with_gemini(
        result["board"], result["math_report"], "gemini-2.5-flash", "test-key"
    )
    assert "models/gemini-2.5-flash:generateContent" in captured["url"]
    assert captured["headers"]["x-goog-api-key"] == "test-key"
    assert manifest.project_name == result["manifest"].project_name


def test_mcp_security_boundaries() -> None:
    """Ensure MCP server blocks arbitrary local directory scanning and path traversal."""
    from pin2brand.mcp_server import _resolve_safe_workspace_dir

    with pytest.raises(ValueError, match="Local directory scanning via MCP is disabled"):
        validate_mcp_request("C:/Users/Public", "output")

    with pytest.raises(ValueError, match="MCP only permits Pinterest board URLs"):
        validate_mcp_request("https://evil.example.com/user/board/", "output")

    with pytest.raises(ValueError, match="Path traversal blocked"):
        validate_mcp_request(
            "https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/",
            "../../outside_workspace",
        )

    with pytest.raises(ValueError, match="Path traversal blocked"):
        _resolve_safe_workspace_dir("../../outside_workspace")

    safe_path = validate_mcp_request(
        "https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/",
        "output",
    )
    assert safe_path.name == "output"


def test_real_assets_and_collaborative_ai_ledger(tmp_path: Path) -> None:
    """Verify real seamless textures, traced SVG silhouettes, and append-only AI Visual Ledger across re-runs."""
    from pin2brand.synthesizer import append_observation_to_board

    src = tmp_path / "folk-craft-board"
    src.mkdir()

    # Pin 1: High-contrast sharp diamond motif on cream backdrop (should trace cleanly into SVG)
    img1 = Image.new("RGB", (300, 300), (240, 232, 220))
    ImageDraw.Draw(img1).polygon([(150, 45), (245, 150), (150, 255), (55, 150)], fill=(177, 59, 41))
    img1.save(src / "pin_motif.jpg", format="JPEG")

    # Pin 2: High-grain noisy stone surface (should produce seamless surface + high-pass grain)
    rng = np.random.default_rng(123)
    stone = rng.integers(110, 210, size=(300, 300, 3), dtype=np.uint8)
    Image.fromarray(stone).save(src / "pin_stone.jpg", format="JPEG")

    out_root = tmp_path / "out"
    res1 = asyncio.run(
        run_pin2brand_pipeline(board_url=str(src), output_root=out_root, max_pins=5, force_offline=True)
    )
    board_dir = res1["output_dir"]
    va = res1["manifest"].visual_assets

    assert (board_dir / "assets" / "texture_surface.jpg").exists()
    assert (board_dir / "assets" / "texture_grain.png").exists()
    assert len(va.motifs) >= 1
    assert (board_dir / va.motifs[0].svg_file).exists()
    assert va.pattern_file == "assets/pattern_motifs.svg"
    assert (board_dir / va.pattern_file).exists()
    assert va.shape_language in {"angular", "mixed", "organic"}

    # Append a board-level observation and a pin-level observation from two different AIs
    m2, _ = append_observation_to_board(
        board_dir=board_dir,
        author="claude-sonnet",
        what_i_see="Hand-carved diamond stamp in matte terracotta over sandstone paper.",
        usable_elements=["Use sharp 45-degree diamond dividers"],
        avoid=["No glossy gradients"],
        role="art-direction",
        pin_index=1,
    )
    m3, _ = append_observation_to_board(
        board_dir=board_dir,
        author="gemini-4-neon",
        what_i_see="Cohesive desert craft pairing sharp geometric stamps with raw stone grain.",
        usable_elements=["Overlay texture_grain.png at 14% opacity"],
        role="ui-engineering",
        pin_index=None,
    )
    assert any(o.author == "claude-sonnet" for o in m3.reference_pins[0].ai_observations)
    assert any(o.author == "gemini-4-neon" for o in m3.board_observations)

    # Re-running analyze on the same output_root MUST preserve prior AI observations
    # AND upsert (not duplicate) automated 'pin2brand-vision-math' entries!
    res2 = asyncio.run(
        run_pin2brand_pipeline(board_url=str(src), output_root=out_root, max_pins=5, force_offline=True)
    )
    m_re = res2["manifest"]
    assert any(o.author == "claude-sonnet" for o in m_re.reference_pins[0].ai_observations)
    assert any(o.author == "gemini-4-neon" for o in m_re.board_observations)
    assert sum(1 for o in m_re.board_observations if o.author == "pin2brand-vision-math") == 1
    assert sum(1 for o in m_re.reference_pins[0].ai_observations if o.author == "pin2brand-vision-math") == 1

    # Verify zero raw #HEX strings in image generation prompts + separated photo vs illustration
    gp = m_re.generative_ai_prompts
    for prompt_str in [
        gp.global_style_prefix,
        gp.global_style_suffix,
        gp.use_case_templates.hero_photography,
        gp.use_case_templates.brand_mascot_illustration,
        gp.use_case_templates.seamless_background_texture,
        gp.use_case_templates.ui_icon_sticker,
    ]:
        assert "#" not in prompt_str
    assert "linocut" not in gp.use_case_templates.hero_photography.lower()

    # Verify 60-30-10 UI ratio and Voice & Tone
    assert "60%" in m_re.color_system.background_primary.recommended_ui_ratio
    assert len(m_re.frontend_ui_rules.voice_and_tone.forbidden_cliches) >= 2

    # Verify 0-API-Key refine_board_identity
    from pin2brand.synthesizer import refine_board_identity

    refined, _ = refine_board_identity(
        board_dir=board_dir,
        author="chat-agent",
        archetype="Hand-Carved Desert Folk",
        display_font="Alfa Slab One",
    )
    assert refined.frontend_ui_rules.aesthetic_archetype == "Hand-Carved Desert Folk"
    assert "Alfa+Slab+One" in refined.typography.google_fonts_import_url
    assert "Alfa+Slab+One:wght@" not in refined.typography.google_fonts_import_url

    agents_md = (board_dir / "AGENTS.md").read_text(encoding="utf-8")
    html = (board_dir / "brand-preview.html").read_text(encoding="utf-8")
    assert "gemini-4-neon" in agents_md
    assert "claude-sonnet" in html
    assert "assets/texture_grain.png" in html

    # Reject empty/trivial observations
    with pytest.raises(ValueError, match="cannot be empty"):
        append_observation_to_board(board_dir, author="", what_i_see="Valid description text")
    with pytest.raises(ValueError, match="at least 5 characters"):
        append_observation_to_board(board_dir, author="agent", what_i_see="ok")


def test_outlier_detection_flags_clashing_pin(tmp_path: Path) -> None:
    """Ensure a neon cyan/magenta outlier pin among warm earth pins is flagged with is_outlier=True."""
    src = tmp_path / "earth-plus-outlier"
    src.mkdir()
    for i in range(1, 5):
        Image.new("RGB", (240, 240), (160 + i * 4, 58 + i * 2, 40)).save(src / f"earth_{i}.jpg", format="JPEG")
    # Pin 5: jarring neon cyan outlier
    Image.new("RGB", (240, 240), (0, 255, 245)).save(src / "neon_outlier.jpg", format="JPEG")

    res = asyncio.run(
        run_pin2brand_pipeline(board_url=str(src), output_root=tmp_path / "out", max_pins=10, force_offline=True)
    )
    outliers = [rp for rp in res["manifest"].reference_pins if rp.is_outlier]
    assert len(outliers) == 1
    assert outliers[0].contribution_role == "outlier_accent"


def test_google_fonts_url_uses_only_supported_weights() -> None:
    """Ensure single-weight families like Bebas Neue never get unsupported :wght@600;800 (which causes HTTP 400)."""
    from pin2brand.synthesizer import _build_google_fonts_url

    url = _build_google_fonts_url(["Fraunces", "Bebas Neue", "Plus Jakarta Sans", "Space Mono", "Alfa Slab One"])
    assert "family=Bebas+Neue&" in url
    assert "Bebas+Neue:wght@" not in url
    assert "Alfa+Slab+One:wght@" not in url
    assert "family=Space+Mono:wght@400;700" in url
    assert "family=Fraunces:wght@400;600;700;800" in url
