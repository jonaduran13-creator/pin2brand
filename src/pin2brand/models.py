"""Pydantic data models for Pin2Brand structured outputs and pipeline contracts."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ColorToken(BaseModel):
    """A single semantic color token with contrast pairing."""

    hex: str = Field(..., description="Hex color code, e.g. #F4EFE6")
    name: str = Field(..., description="Descriptive human name, e.g. Warm Aged Cream")
    role: str = Field(..., description="UI and branding usage role")
    usage_percentage: float = Field(
        ..., ge=0.0, le=100.0, description="Observed pixel share in source board images (0-100)"
    )
    recommended_ui_ratio: str = Field(
        "",
        description="Recommended 60-30-10 UI surface budget (e.g. '60% primary canvas', '8% primary CTAs')",
    )
    contrast_text_hex: str = Field(
        ..., description="WCAG AA+ readable foreground text hex on this color"
    )


class ColorSystem(BaseModel):
    """Complete semantic color palette and harmony constraints."""

    background_primary: ColorToken
    background_secondary: ColorToken
    surface_card: ColorToken
    text_primary: ColorToken
    text_secondary: ColorToken
    accent_primary: ColorToken
    accent_secondary: ColorToken
    semantic_warning: ColorToken
    semantic_success: ColorToken
    color_harmony_notes: str = Field(
        ..., description="Guidance on temperature, pairing ratios, and surface contrast"
    )
    forbidden_colors: list[str] = Field(
        default_factory=list,
        description="Colors or hex patterns agents must avoid (e.g. pure #FFFFFF, neon purple)",
    )


class TypographyRule(BaseModel):
    """Typographic specification mapped to Google Fonts."""

    family_recommended: str = Field(..., description="Primary font family name")
    google_fonts_fallbacks: list[str] = Field(
        default_factory=list, description="Valid Google Fonts alternatives"
    )
    weight: str = Field(..., description="CSS font-weight value or range, e.g. '700' or '800'")
    letter_spacing: str = Field(..., description="CSS letter-spacing, e.g. '-0.02em'")
    text_transform: str = Field(..., description="CSS text-transform: uppercase | none | capitalize")
    styling_notes: str = Field(..., description="Usage, shadow, stroke, or pairing guidance")


class TypographySystem(BaseModel):
    """Full typographic hierarchy for front-end implementation."""

    display_heading: TypographyRule
    section_heading: TypographyRule
    body_copy: TypographyRule
    monospace_accent: TypographyRule
    google_fonts_import_url: str = Field(
        ..., description="Valid https://fonts.googleapis.com/css2?... URL importing all selected fonts"
    )


class BorderRadiusTokens(BaseModel):
    """Border radius scale for UI components."""

    sm: str = Field(..., description="Small radius, e.g. '2px'")
    md: str = Field(..., description="Medium radius, e.g. '4px'")
    lg: str = Field(..., description="Large radius, e.g. '8px'")
    pill: str = Field(..., description="Pill/badge radius, e.g. '9999px'")


class ComponentGuidelines(BaseModel):
    """Concrete implementation instructions for key front-end components."""

    buttons: str
    cards: str
    navigation: str
    hero_section: str
    badges: str


class VoiceAndTone(BaseModel):
    """Copywriting voice, sensory vocabulary, and anti-cliche rules for UI text."""

    brand_voice: str = "Tactile, grounded, and direct"
    copywriting_principles: list[str] = Field(default_factory=list)
    allowed_vocabulary: list[str] = Field(default_factory=list)
    forbidden_cliches: list[str] = Field(default_factory=list)


class SpacingRhythm(BaseModel):
    """Layout density and typographic scale rhythm."""

    density: str = "balanced"  # "airy" | "balanced" | "dense_editorial"
    base_unit_px: int = 8
    type_scale_ratio: float = 1.25
    section_padding: str = "64px 24px"
    container_max_width: str = "1200px"


class FrontendUIRules(BaseModel):
    """Design system tokens and rules consumed by coding agents."""

    aesthetic_archetype: str = Field(
        ..., description="Short archetype label, e.g. 'Retro 70s Desert Diner / Neo-Brutalist Street Food'"
    )
    border_radius_tokens: BorderRadiusTokens
    border_style: str = Field(..., description="CSS border specification, e.g. '2px solid #1E1B18'")
    shadow_style: str = Field(..., description="CSS box-shadow specification")
    layout_grid_style: str = Field(..., description="Layout density, grid, and framing guidance")
    spacing_rhythm: SpacingRhythm = Field(default_factory=SpacingRhythm)
    voice_and_tone: VoiceAndTone = Field(default_factory=VoiceAndTone)
    texture_and_effects: list[str] = Field(
        default_factory=list,
        description="Surface treatments like grain, halftone dots, stamps, or paper textures",
    )
    component_guidelines: ComponentGuidelines
    anti_patterns: list[str] = Field(
        default_factory=list,
        description="Explicit UI mistakes coding agents must avoid",
    )


class PromptUseCaseTemplates(BaseModel):
    """Ready-to-use prompt templates for image generation models."""

    hero_photography: str
    brand_mascot_illustration: str
    seamless_background_texture: str
    ui_icon_sticker: str


class GenerativeAIPrompts(BaseModel):
    """Prompt engineering kit for Midjourney, Flux, and Imagen."""

    global_style_prefix: str
    global_style_suffix: str
    negative_prompt: str
    midjourney_parameters: str
    use_case_templates: PromptUseCaseTemplates


class VisualObservation(BaseModel):
    """Append-only visual observation signed by an AI model or coding agent."""

    author: str = Field(..., description="Model or agent identifier, e.g. 'gemini-2.5-flash', 'claude-sonnet'")
    role: str = Field(
        "art-direction",
        description="Observation lens: art-direction | texture-craft | ui-engineering | color-math | brand-critique",
    )
    timestamp: str = Field(..., description="ISO 8601 UTC timestamp")
    what_i_see: str = Field(
        ...,
        description="Concrete visual description of subjects, materials, lighting, shapes, typography, or composition",
    )
    usable_elements: list[str] = Field(
        default_factory=list,
        description="Specific visual motifs, textures, or rules that downstream agents SHOULD apply",
    )
    avoid: list[str] = Field(
        default_factory=list,
        description="Specific visual mistakes or off-brand tropes to avoid",
    )


class ReferencePin(BaseModel):
    """Annotated Pinterest reference pin included in the brand kit."""

    id: str
    title: str
    source_url: str
    local_path: str
    dominant_hex_colors: list[str] = Field(default_factory=list)
    visual_tags: list[str] = Field(default_factory=list)
    why_it_matters: str
    contribution_role: str = Field(
        "chromatic_anchor",
        description="surface_texture | symbol_and_silhouette | accent_contrast | ornamental_detail | chromatic_anchor | outlier_accent",
    )
    is_outlier: bool = False
    outlier_reason: str = ""
    ai_observations: list[VisualObservation] = Field(
        default_factory=list,
        description="Cumulative append-only observations written by AI models that inspected this pin",
    )


class MotifAsset(BaseModel):
    """A silhouette traced from a real pin (flat figure segmented from its backdrop), as an SVG path in a 100x100 box."""

    id: str
    source_pin_index: int
    fill_hex: str = Field(..., description="Color of the segmented figure, taken from the image")
    svg_path: str = Field(..., description="SVG path 'd' normalized to viewBox 0 0 100 100")
    area_ratio: float = Field(..., description="Figure area / image area")
    angularity: float = Field(..., description="0 = fully rounded outline, 1 = fully angular outline")
    raggedness: float = Field(..., description="Perimeter^2 / (4*pi*area); 1 = circle, higher = jagged")
    svg_file: str = ""


class TextureAsset(BaseModel):
    """A real surface/grain tile cropped from a pin and made seamless."""

    id: str
    kind: str = Field(..., description="'surface' (photographic tile) or 'grain' (high-pass overlay)")
    source_pin_index: int
    file: str
    grain_score: float = 0.0


class VisualAssets(BaseModel):
    """Textures, patterns and shapes extracted from the images themselves."""

    shape_language: str = Field("unknown", description="angular | mixed | organic | unknown")
    angularity: float = 0.0
    motifs: list[MotifAsset] = Field(default_factory=list)
    textures: list[TextureAsset] = Field(default_factory=list)
    pattern_file: str = ""
    grain_file: str = ""
    grain_opacity: float = 0.0
    notes: list[str] = Field(default_factory=list, description="Honest extraction notes/limits")


class VisualIdentityManifest(BaseModel):
    """Master Visual Identity JSON schema exported by Pin2Brand."""

    project_name: str
    board_url: str
    generated_at: str
    brand_essence_summary: str
    mood_keywords: list[str]
    color_system: ColorSystem
    typography: TypographySystem
    frontend_ui_rules: FrontendUIRules
    generative_ai_prompts: GenerativeAIPrompts
    reference_pins: list[ReferencePin]
    visual_assets: VisualAssets = Field(default_factory=VisualAssets)
    board_observations: list[VisualObservation] = Field(
        default_factory=list,
        description="Cumulative append-only holistic observations written by AI models about the whole board",
    )


# --- Internal Pipeline Data Models ---


class ScrapedPin(BaseModel):
    """Raw pin metadata discovered by the Pinterest scraper."""

    pin_id: str
    index: int
    title: str
    description: str = ""
    pin_url: str
    image_url: str
    local_path: str = ""
    width: int = 0
    height: int = 0


class ScrapedBoard(BaseModel):
    """Result returned by the Pinterest scraper."""

    board_url: str
    canonical_url: str
    username: str
    board_slug: str
    board_title: str
    source_method: str
    pins: list[ScrapedPin] = Field(default_factory=list)


class ExtractedColorCluster(BaseModel):
    """Mathematical color cluster computed in CIELAB space."""

    hex: str
    rgb: tuple[int, int, int]
    percentage: float
    relative_luminance: float
    saturation: float
    hue_degrees: float
    temperature: str  # "warm" | "cool" | "neutral"
    suggested_role: str  # "background_light" | "background_dark" | "accent" | "midtone"
    best_contrast_text: str
    contrast_ratio_on_best: float


class PinColorSummary(BaseModel):
    """Per-pin mathematical color, texture, and coherence summary."""

    pin_id: str
    index: int
    local_path: str
    dominant_hex_colors: list[str]
    texture_score: float = 0.0
    board_delta_e: float = 0.0
    is_outlier: bool = False
    outlier_reason: str = ""


class BoardMathReport(BaseModel):
    """Complete mathematical vision analysis for a Pinterest board."""

    global_clusters: list[ExtractedColorCluster]
    pin_summaries: list[PinColorSummary]
    contact_sheet_path: str
    overall_temperature: str
    average_saturation: float
    contrast_polarity: str  # "high_contrast" | "light_airy" | "dark_moody" | "balanced"
    texture_grain_score: float = 0.0
    surface_character: str = "tactile_organic"  # "tactile_organic" | "graphic_flat" | "photographic_rich"
    earth_tone_ratio: float = 0.0
    visual_assets: VisualAssets = Field(default_factory=VisualAssets)
