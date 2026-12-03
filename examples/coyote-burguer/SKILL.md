---
name: coyote-burguer-visual-identity
description: Apply and audit the COYOTE BURGUER visual identity (Artisanal Desert Folk & Handcrafted Street-Food Identity) across front-end interfaces and generative AI prompts.
---

# Skill Workflow: `coyote-burguer-visual-identity`

Use this skill whenever building UI screens, brand assets, or image prompts for **COYOTE BURGUER**.

## Step 1: Wire Design Tokens First
1. Import `tokens.css` (or merge `tailwind.theme.json` / `tokens.w3c.json`) into the project stylesheet before writing components.
2. Inject the Google Fonts stylesheet into the document `<head>`:
   `https://fonts.googleapis.com/css2?family=Fraunces:wght@400;600;700;800&family=Bebas+Neue:wght@400;600;700;800&family=Plus+Jakarta+Sans:wght@400;600;700;800&family=Space+Mono:wght@400;600;700;800&display=swap`

## Step 2: Apply Archetype & Component Geometry
- **Archetype:** Artisanal Desert Folk & Handcrafted Street-Food Identity
- **Layout Grid:** Asymmetric editorial bento grid with bold bordered containers and tactile surface contrast.
- **Buttons:** Solid #9B3822 fill with #FAF8F5 bold uppercase label, 2px solid #9B3822, 4px 4px 0px #14110F; shift -2px/-2px on hover.
- **Cards:** Use #262320 surface with 2px solid #9B3822, radius 2px, and 4px 4px 0px #14110F.
- **Navigation:** Sticky top bar on #32292A with bottom 2px solid #9B3822, high-contrast brand mark on left and single bold CTA on right.
- **Hero Section:** Split or full-bleed showcase pairing display font (Fraunces) with high-res reference imagery and stamp badge.
- **Badges:** Pill (9999px) or sharp stamp tags in #5785C6 with #141210 monospace text (Space Mono).

## Step 3: Generate Cohesive Visual Assets
When invoking an image generator (Midjourney, Flux, Imagen / Nano Banana), always wrap subject prompts with:
- **Prefix:** `Artisanal Southwest desert folk art direction, raw terracotta clay and cobalt pigment, hand-printed linocut & ceramic texture`
- **Suffix:** `anchored in #32292A earth, #9B3822 burnt terracotta, and #5785C6 cobalt slate, tactile sandstone grain, natural warm studio lighting`
- **Negative Prompt:** `modern corporate SaaS UI, glossy plastic 3D render, cyberpunk neon, sterile white background, generic stock clipart`
- **Style Reference Images (`--sref`):** Use `contact_sheet.jpg` or `references/pin_01.jpg`.

## Step 4: Read & Enrich the Collaborative AI Visual Ledger
Before finalizing any design or code, review what previous AI models observed across this board and its individual pins:
- **[pin2brand-vision-math | color-math]:** Mathematical scan of 5 pins: tactile_organic surface character (grain=28.49), 70.61% earth tones, warm temperature, and angular silhouette geometry. (Use: CIELAB palette anchored on #32292A + #9B3822 + #5785C6; Shape language 'angular' (angularity=0.857) governing UI radii; Real high-pass surface grain overlay: assets/texture_grain.png; Real traced SVG motif wallpaper: assets/pattern_motifs.svg)
- **[gemini-4-neon | art-direction]:** El tablero COYOTE BURGUER construye una identidad cohesiva de arte folk artesanal del desierto: siluetas angulosas de coyote y estrella de 8 puntas en rojo terracota, cerámica de barro con trazos azul cobalto y superficies minerales de cantera arenisca. (Use: Combinar geometría angular (radios 0px-6px, bordes 2px solid, sombras duras 4px 4px 0px) con la capa real de grano mineral (assets/texture_grain.png); Reservar terracota (#9B3822) para CTAs/foco principal, azul cobalto (#5785C6) para badges/etiquetas secundarias y carbón tierra (#32292A) + arena (#C3B4A5) para lienzos)

If you spot additional motifs, textures, or constraints in `contact_sheet.jpg` or `references/pin_XX.jpg`, **append your own observation** (append-only) using `pin2brand observe` or the MCP tool `append_visual_observation`.

## Step 5: Final Visual Audit
Before completing any UI task, verify:
1. Contrast matches WCAG AA (`#F6F2EA` on `#32292A`).
2. Extracted real assets (`assets/texture_grain.png`, `assets/pattern_motifs.svg`, shape language `angular`) are respected.
3. None of the forbidden patterns appear (`Do NOT use glossy corporate SaaS gradients, neon purple/cyan, or glassmorphism; Do NOT use sterile pure #FFFFFF backgrounds — always use warm sandstone/adobe cream or deep earth charcoal; Do NOT use generic stock-photo icons; use bold folk-art silhouettes and stamp borders`).