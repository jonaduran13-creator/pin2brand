# AGENTS.md — Visual Identity Contract (COYOTE BURGUER)

> **Compact Agent Directive:** Enforce these tokens on every front-end file. Do not use default Tailwind indigo/slate palettes.

## 1. Mandatory Tokens
- **Archetype:** `Artisanal Desert Folk & Handcrafted Street-Food Identity`
- **Canvas & Surfaces (60-30-10 UI Budget):**
  - Primary BG: `#32292A` (ink: `#F6F2EA`) — *60% primary canvas & negative space*
  - Contrast Band BG: `#C3B4A5` (ink: `#141210`) — *15% inverted contrast bands & footers*
  - Card Surface: `#262320` (ink: `#F6F2EA`) — *15% elevated cards & containers*
- **Ink & Accents:**
  - Text Primary: `#F6F2EA` | Text Secondary: `#C3B4A5`
  - Primary CTA Accent: `#9B3822` (ink: `#FAF8F5`) — *7% primary CTAs & focal highlights*
  - Supporting Badge Accent: `#5785C6` (ink: `#141210`) — *3% badges, pills & secondary tags*
- **Spacing & Voice:**
  - Density: `balanced` | Scale: `1.33` | Section padding: `64px 24px`
  - Brand Voice: Earthy, bold, unpretentious craft — speaks with the warmth of handmade clay, open fire, and desert folklore.
  - Forbidden Copy Cliches: elevate your experience, next-gen, seamless synergy, world-class, artisanal perfection
- **Typography:**
  - Display: `'Fraunces'` (`800`, `uppercase`, tracking `-0.02em`)
  - Section: `'Bebas Neue'` (`400`, `uppercase`)
  - Body: `'Plus Jakarta Sans'` | Mono: `'Space Mono'`
  - Import URL: `https://fonts.googleapis.com/css2?family=Fraunces:wght@400;600;700;800&family=Bebas+Neue&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Mono:wght@400;700&display=swap`
- **Geometry:**
  - Border: `2px solid #9B3822`
  - Shadow: `4px 4px 0px #14110F`
  - Radii: `sm=0px`, `md=2px`, `lg=6px`, `pill=9999px`

## 2. Pre-Commit UI Verification Checklist
- [ ] Google Fonts `<link>` for `Fraunces` & `Plus Jakarta Sans` is loaded.
- [ ] `tokens.css` variables (or `tailwind.theme.json` tokens) are imported at root.
- [ ] All interactive buttons and cards use `border: 2px solid #9B3822` and `box-shadow: 4px 4px 0px #14110F`.
- [ ] Verified Violation-Free: Do NOT use glossy corporate SaaS gradients, neon purple/cyan, or glassmorphism
- [ ] Verified Violation-Free: Do NOT use sterile pure #FFFFFF backgrounds — always use warm sandstone/adobe cream or deep earth charcoal
- [ ] Verified Violation-Free: Do NOT use generic stock-photo icons; use bold folk-art silhouettes and stamp borders


## 3. Extracted Real Assets & Collaborative AI Visual Ledger
- **Shape Language:** `angular` (angularity `0.904`)
- **Real Grain Overlay:** `assets/texture_grain.png` (opacity `0.28`)
- **Real Motif Pattern SVG:** `assets/pattern_motifs.svg` (4 traced silhouettes)

### Prior AI Observations (Read & Enrich)
- **[pin2brand-vision-math | color-math]:** Mathematical scan of 5 pins: tactile_organic surface character (grain=28.49), 70.61% earth tones, warm temperature, and angular silhouette geometry.
  - **Use:** CIELAB palette anchored on #32292A + #9B3822 + #5785C6; Shape language 'angular' (angularity=0.904) governing UI radii; Real high-pass surface grain overlay: assets/texture_grain.png; Real traced SVG motif wallpaper: assets/pattern_motifs.svg
  - **Avoid:** Do NOT use glossy corporate SaaS gradients, neon purple/cyan, or glassmorphism; Do NOT use sterile pure #FFFFFF backgrounds — always use warm sandstone/adobe cream or deep earth charcoal
- **[gemini-4-neon | art-direction]:** El tablero COYOTE BURGUER construye una identidad cohesiva de arte folk artesanal del desierto: siluetas angulosas de coyote y estrella de 8 puntas en rojo terracota, cerámica de barro con trazos azul cobalto y superficies minerales de cantera arenisca.
  - **Use:** Combinar geometría angular (radios 0px-6px, bordes 2px solid, sombras duras 4px 4px 0px) con la capa real de grano mineral (assets/texture_grain.png); Reservar terracota (#9B3822) para CTAs/foco principal, azul cobalto (#5785C6) para badges/etiquetas secundarias y carbón tierra (#32292A) + arena (#C3B4A5) para lienzos
  - **Avoid:** Evitar estética genérica de SaaS blanco/morado, sombras difusas suaves y tipografías corporativas neutras

> **Agent Handoff Rule:** If you inspect the pins or build UI and notice visual details missing above, append your own signed observation without erasing prior ones via `pin2brand observe <board_dir> --author "<your-model>" --saw "..." --use "..."` or MCP tool `append_visual_observation`.