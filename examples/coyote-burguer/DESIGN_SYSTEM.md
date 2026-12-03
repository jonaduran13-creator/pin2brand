# DESIGN SYSTEM & AGENT VISUAL RULES: COYOTE BURGUER

> **Agent Instruction:** Read and enforce EVERY rule in this document before writing any HTML, CSS, React, or Tailwind code for this project. Do not fall back to generic SaaS defaults.

- **Aesthetic Archetype:** Artisanal Desert Folk & Handcrafted Street-Food Identity
- **Source Pinterest Board:** https://mx.pinterest.com/jonathanduransandoval/coyote-burguer/
- **Mood Keywords:** wolf, starlight, graphicdesign, coyote, terracotta-earth, desert-craft, cobalt-slate-contrast, tactile-mineral-grain
- **Summary:** Visual identity compiled from 5 references in 'COYOTE BURGUER'. Defined by artisanal desert folk & handcrafted street-food identity, tactile_organic surfaces (grain 28.49), and a warm CIELAB palette (70.61% earth tones).

---

## 1. Google Fonts Import (`<head>`)

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@400;600;700;800&family=Bebas+Neue&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
```

---

## 2. Color Tokens & Tailwind Mapping

| Semantic Role | HEX | CSS Variable | Suggested Tailwind Utility | Recommended Contrast Ink | Usage / Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Background Primary** | `#32292A` | `--brand-bg-primary` | `bg-[#32292A]` | `#F6F2EA` | Main page background and negative space |
| **Background Secondary** | `#C3B4A5` | `--brand-bg-secondary` | `bg-[#C3B4A5]` | `#141210` | High-contrast dark/inverted bands, footers, and feature callouts |
| **Surface Card** | `#262320` | `--brand-surface-card` | `bg-[#262320]` | `#F6F2EA` | Cards, menu tiles, and interactive containers |
| **Text Primary** | `#F6F2EA` | `--brand-text-primary` | `text-[#F6F2EA]` | `#32292A` | Headings, body copy, and crisp borders |
| **Text Secondary** | `#C3B4A5` | `--brand-text-secondary` | `text-[#C3B4A5]` | `#32292A` | Captions, metadata, and subdued labels |
| **Accent Primary** | `#9B3822` | `--brand-accent-primary` | `bg-[#9B3822]` | `#FAF8F5` | Primary CTAs, key brand marks, and focal highlights |
| **Accent Secondary** | `#5785C6` | `--brand-accent-secondary` | `bg-[#5785C6]` | `#141210` | Badges, secondary tags, stickers, and hover states |

**Harmony Notes:** Mathematically derived via CIELAB K-Means across 5 pins. Overall temperature is warm with dark_moody polarity, earth-tone share 70.61%, and texture grain score 28.49.

**Forbidden Colors:**
- Generic SaaS indigo/violet (#6366F1, #8B5CF6)
- Unrelated neon cyan (#00FFFF) unless explicitly in accent tokens


---

## 3. Typography Hierarchy

| Tier | Primary Font | Fallbacks | Weight | Tracking | Transform | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Display Hero** | `Fraunces` | Alfa Slab One, Bricolage Grotesque, Syne | `800` | `-0.02em` | `uppercase` | Carved organic display serif with warm earthen authority and hand-printed character. |
| **Section Heading** | `Bebas Neue` | Oswald, Space Grotesk | `400` | `0.05em` | `uppercase` | Stamped woodblock-style condensed headers for sections, menu categories, and callouts. |
| **Body Copy** | `Plus Jakarta Sans` | DM Sans, Work Sans | `500` | `0em` | `none` | Warm humanoid geometric sans that remains crisp over stone, clay, and cream surfaces. |
| **Monospace Accent** | `Space Mono` | IBM Plex Mono | `700` | `0.05em` | `uppercase` | Craft batch stamps, coordinates, prices, and desert outpost tags. |

---

## 4. Surface, Geometry & Component Rules

- **Border Style:** `2px solid #9B3822`
- **Shadow Style:** `4px 4px 0px #14110F`
- **Radii:** `sm=0px`, `md=2px`, `lg=6px`, `pill=9999px`
- **Layout Grid:** Asymmetric editorial bento grid with bold bordered containers and tactile surface contrast.

**Textures & Effects:**
- Raw mineral sandstone & unglazed clay texture (grain score 28.49)
- Hand-painted terracotta (#9B3822) and cobalt (#5785C6) block-print motifs
- Linocut / screenprint edge irregularity and stamped badges


### Component Specs
- **Buttons:** Solid #9B3822 fill with #FAF8F5 bold uppercase label, 2px solid #9B3822, 4px 4px 0px #14110F; shift -2px/-2px on hover.
- **Cards:** Use #262320 surface with 2px solid #9B3822, radius 2px, and 4px 4px 0px #14110F.
- **Navigation:** Sticky top bar on #32292A with bottom 2px solid #9B3822, high-contrast brand mark on left and single bold CTA on right.
- **Hero Section:** Split or full-bleed showcase pairing display font (Fraunces) with high-res reference imagery and stamp badge.
- **Badges:** Pill (9999px) or sharp stamp tags in #5785C6 with #141210 monospace text (Space Mono).

---

## 5. PROHIBIDO (Agent Anti-Patterns)

- **NEVER:** Do NOT use glossy corporate SaaS gradients, neon purple/cyan, or glassmorphism
- **NEVER:** Do NOT use sterile pure #FFFFFF backgrounds — always use warm sandstone/adobe cream or deep earth charcoal
- **NEVER:** Do NOT use generic stock-photo icons; use bold folk-art silhouettes and stamp borders


---

## 6. Visual References & Image Prompts

- **Contact Sheet:** `contact_sheet.jpg`
- **Generative Style Prefix:** `Artisanal Southwest desert folk art direction, raw terracotta clay and cobalt pigment, hand-printed linocut & ceramic texture`
- **Generative Style Suffix:** `anchored in #32292A earth, #9B3822 burnt terracotta, and #5785C6 cobalt slate, tactile sandstone grain, natural warm studio lighting`
- **Negative Prompt:** `modern corporate SaaS UI, glossy plastic 3D render, cyberpunk neon, sterile white background, generic stock clipart`

---

## 7. Real Extracted Visual Assets & Collaborative AI Visual Ledger

- **Shape Language:** `angular` (angularity: `0.904`)
- **Seamless Surface Tile:** `assets/texture_surface.jpg`
- **High-Pass Grain Overlay:** `assets/texture_grain.png`
- **Traced SVG Motif Pattern:** `assets/pattern_motifs.svg`

### Board-Level AI Observations
- **[pin2brand-vision-math | color-math | 2026-12-03T17:15:33.068964+00:00]**
  - *Observed:* Mathematical scan of 5 pins: tactile_organic surface character (grain=28.49), 70.61% earth tones, warm temperature, and angular silhouette geometry.
  - *Use:* CIELAB palette anchored on #32292A + #9B3822 + #5785C6; Shape language 'angular' (angularity=0.857) governing UI radii; Real high-pass surface grain overlay: assets/texture_grain.png; Real traced SVG motif wallpaper: assets/pattern_motifs.svg
  - *Avoid:* Do NOT use glossy corporate SaaS gradients, neon purple/cyan, or glassmorphism; Do NOT use sterile pure #FFFFFF backgrounds — always use warm sandstone/adobe cream or deep earth charcoal
- **[gemini-4-neon | art-direction | 2026-12-03T17:17:07.852178+00:00]**
  - *Observed:* El tablero COYOTE BURGUER construye una identidad cohesiva de arte folk artesanal del desierto: siluetas angulosas de coyote y estrella de 8 puntas en rojo terracota, cerámica de barro con trazos azul cobalto y superficies minerales de cantera arenisca.
  - *Use:* Combinar geometría angular (radios 0px-6px, bordes 2px solid, sombras duras 4px 4px 0px) con la capa real de grano mineral (assets/texture_grain.png); Reservar terracota (#9B3822) para CTAs/foco principal, azul cobalto (#5785C6) para badges/etiquetas secundarias y carbón tierra (#32292A) + arena (#C3B4A5) para lienzos
  - *Avoid:* Evitar estética genérica de SaaS blanco/morado, sombras difusas suaves y tipografías corporativas neutras


### Per-Pin AI Observations
- **Pin #1 (two small wooden toy animals sitting on top of a table)**:
  - `[pin2brand-vision-math]` Pin #1 ('two small wooden toy animals sitting on top of a table'): High tactile grain (score 27.15); anchors #D1B99F, #C49A6F, #99734E in the visual system. Extracted SVG silhouette (assets/motif_01.svg, angularity=0.872, fill=#846548). *(Use: Color anchor: #D1B99F, #C49A6F, #99734E, Reusable traced silhouette assets/motif_01.svg (angularity=0.872))*
  - `[gemini-4-neon]` Figurita artesanal de coyote modelada en barro color arena (#D1B99F) con patrones geométricos pintados a mano en tinta carbón mate (puntos, cheurones, espirales y ojo almendrado). *(Use: Usar cheurones, puntos y líneas geométricas irregulares como divisores o marcos de sección, Mantener acabado mate tipo barro/cerámica sin reflejos plásticos)*
  - `[pin2brand-vision-math]` Pin #1 ('two small wooden toy animals sitting on top of a table'): High tactile grain (score 27.15); anchors #D1B99F, #C49A6F, #99734E in the visual system. Extracted SVG silhouette (assets/motif_01.svg, angularity=0.879, fill=#846548). *(Use: Color anchor: #D1B99F, #C49A6F, #99734E, Reusable traced silhouette assets/motif_01.svg (angularity=0.879))*
- **Pin #2 (Wolf under Starlight)**:
  - `[pin2brand-vision-math]` Pin #2 ('Wolf under Starlight'): Graphic form & silhouette reference; anchors #7F8F97, #C63E30, #B9B4B0 in the visual system. Extracted SVG silhouette (assets/motif_02.svg, angularity=0.923, fill=#BF483C). *(Use: Color anchor: #7F8F97, #C63E30, #B9B4B0, Reusable traced silhouette assets/motif_02.svg (angularity=0.923))*
  - `[gemini-4-neon]` Impresión folk de silueta angulosa de coyote rojo terracota (#C63E30) coronado por una estrella de 8 puntas sobre un cielo azul pizarra texturizado con grano de papel. *(Use: Adoptar la estrella de 8 puntas y la silueta angulosa del coyote como isotipo, sellos de lealtad y badges, Combinar rojo terracota saturado sobre fondos azul pizarra o carbón tierra)*
  - `[pin2brand-vision-math]` Pin #2 ('Wolf under Starlight'): Graphic form & silhouette reference; anchors #7F8F97, #C63E30, #B9B4B0 in the visual system. Extracted SVG silhouette (assets/motif_02.svg, angularity=0.933, fill=#BF483C). *(Use: Color anchor: #7F8F97, #C63E30, #B9B4B0, Reusable traced silhouette assets/motif_02.svg (angularity=0.933))*
- **Pin #3 (an image of two red dogs in the grass with chinese characters on them and one dog is standing up)**:
  - `[pin2brand-vision-math]` Pin #3 ('an image of two red dogs in the grass with chinese characters on them and one dog is standing up'): Graphic form & silhouette reference; anchors #656656, #9B361F, #7C5541 in the visual system. Extracted SVG silhouette (assets/motif_03.svg, angularity=0.889, fill=#933C26). *(Use: Color anchor: #656656, #9B361F, #7C5541, Reusable traced silhouette assets/motif_03.svg (angularity=0.889))*
  - `[gemini-4-neon]` Dos siluetas planas de coyotes folk en terracota quemado (#9B361F) con glifo zigzag vertical sobre fondo gris oliva envejecido y moteado. *(Use: Usar el glifo zigzag y siluetas repetidas en patrón ladrillo (assets/pattern_motifs.svg) para empaques, papel encerado y fondos sutiles, Conservar bordes ligeramente ásperos tipo serigrafía/linograbado)*
  - `[pin2brand-vision-math]` Pin #3 ('an image of two red dogs in the grass with chinese characters on them and one dog is standing up'): Graphic form & silhouette reference; anchors #656656, #9B361F, #7C5541 in the visual system. Extracted SVG silhouette (assets/motif_03.svg, angularity=0.885, fill=#933C26). *(Use: Color anchor: #656656, #9B361F, #7C5541, Reusable traced silhouette assets/motif_03.svg (angularity=0.885))*
- **Pin #4 (several clay cups with designs on them sitting on a blue table top next to each other)**:
  - `[pin2brand-vision-math]` Pin #4 ('several clay cups with designs on them sitting on a blue table top next to each other'): Graphic form & silhouette reference; anchors #193450, #2F2729, #4775B7 in the visual system. Extracted SVG silhouette (assets/motif_04.svg, angularity=0.742, fill=#6E779C). *(Use: Color anchor: #193450, #2F2729, #4775B7, Reusable traced silhouette assets/motif_04.svg (angularity=0.742))*
  - `[gemini-4-neon]` Vasos y figuras de barro rojo terracota esmaltados con trazos gruesos en azul cobalto (#4775B7) que representan rostros geométricos de coyote y ojos estilizados. *(Use: Usar el contraste terracota + azul cobalto como dupla principal de acentos (CTA primario terracota, badges/estados secundarios azul cobalto), Aplicar trazos gruesos (2px solid) que evoquen pintura a pincel sobre cerámica)*
  - `[pin2brand-vision-math]` Pin #4 ('several clay cups with designs on them sitting on a blue table top next to each other'): Graphic form & silhouette reference; anchors #193450, #2F2729, #4775B7 in the visual system. Extracted SVG silhouette (assets/motif_04.svg, angularity=0.92, fill=#6E779C). *(Use: Color anchor: #193450, #2F2729, #4775B7, Reusable traced silhouette assets/motif_04.svg (angularity=0.92))*
- **Pin #5 (a close up view of the surface of a piece of paper)**:
  - `[pin2brand-vision-math]` Pin #5 ('a close up view of the surface of a piece of paper'): High tactile grain (score 60.81); anchors #A3988C, #827060, #C7C4BF in the visual system. *(Use: Color anchor: #A3988C, #827060, #C7C4BF, High-grain surface texture reference (Laplacian=60.81))*
  - `[gemini-4-neon]` Textura mineral macro de piedra arenisca/cantera rugosa en tonos arena cálida (#A3988C, #C7C4BF) con micro-relieve natural y sombras orgánicas. *(Use: Aplicar assets/texture_surface.jpg como superficie de secciones destacadas y assets/texture_grain.png como velo táctil de grano sobre la interfaz)*
