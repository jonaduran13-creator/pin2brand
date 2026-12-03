"""Real visual asset extractor: seamless surface tiles, high-pass grain overlays, and SVG silhouette tracing (pure NumPy + Pillow)."""

from __future__ import annotations

import math
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from .models import MotifAsset, PinColorSummary, ScrapedPin, TextureAsset, VisualAssets


def _rgb_to_lab_fast(rgb: np.ndarray) -> np.ndarray:
    """Convert uint8 RGB array (N, 3) to CIELAB (N, 3) using D65 illuminant."""
    srgb = np.clip(rgb.astype(np.float64) / 255.0, 0.0, 1.0)
    lin = np.where(srgb > 0.04045, ((srgb + 0.055) / 1.055) ** 2.4, srgb / 12.92)
    m = np.array(
        [
            [0.4124564, 0.3575761, 0.1804375],
            [0.2126729, 0.7151522, 0.0721750],
            [0.0193339, 0.1191920, 0.9503041],
        ]
    )
    xyz = (lin @ m.T) / np.array([0.95047, 1.00000, 1.08883])
    eps = 216.0 / 24389.0
    kappa = 24389.0 / 27.0
    f = np.where(xyz > eps, np.cbrt(xyz), (kappa * xyz + 16.0) / 116.0)
    L = 116.0 * f[:, 1] - 16.0
    a = 500.0 * (f[:, 0] - f[:, 1])
    b = 200.0 * (f[:, 1] - f[:, 2])
    return np.stack([L, a, b], axis=1)


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def _make_seamless_tile(image_path: Path, tile_size: int = 256) -> Image.Image:
    """Center-crop a pin and apply separable 1D cosine-squared cross-fading (X then Y) for zero-artifact seamless tiling."""
    with Image.open(image_path) as raw:
        cropped = ImageOps.fit(raw.convert("RGB"), (tile_size, tile_size), method=Image.Resampling.LANCZOS)
    arr = np.asarray(cropped, dtype=np.float64)

    axis = np.linspace(0.0, math.pi, tile_size, dtype=np.float64)
    w1d = np.sin(axis) ** 2  # 0 at edges, 1 at center; w1d + roll(w1d, N/2) == 1.0 everywhere

    # Pass 1: Horizontal seamless wrap
    arr_x = np.roll(arr, tile_size // 2, axis=1)
    wx = w1d[None, :, None]
    seam_x = arr * wx + arr_x * (1.0 - wx)

    # Pass 2: Vertical seamless wrap
    arr_y = np.roll(seam_x, tile_size // 2, axis=0)
    wy = w1d[:, None, None]
    blended = seam_x * wy + arr_y * (1.0 - wy)

    return Image.fromarray(np.clip(np.round(blended), 0, 255).astype(np.uint8), mode="RGB")


def _extract_highpass_grain_png(seamless_tile: Image.Image) -> Image.Image:
    """Isolate high-frequency physical surface grain as a transparent RGBA overlay PNG."""
    gray = seamless_tile.convert("L")
    low_freq = gray.filter(ImageFilter.GaussianBlur(radius=4))
    g_arr = np.asarray(gray, dtype=np.float64)
    l_arr = np.asarray(low_freq, dtype=np.float64)
    hp = g_arr - l_arr

    # Normalize contrast gently while preserving real micro-structure
    std = float(np.std(hp)) or 1.0
    norm_hp = np.clip((hp / (2.5 * std)) * 127.0 + 128.0, 0.0, 255.0).astype(np.uint8)
    alpha = np.clip(np.abs(hp) / (2.2 * std) * 140.0 + 18.0, 0.0, 130.0).astype(np.uint8)

    rgba = np.stack([norm_hp, norm_hp, norm_hp, alpha], axis=2)
    return Image.fromarray(rgba, mode="RGBA")


def _binary_dilate3(mask: np.ndarray) -> np.ndarray:
    padded = np.pad(mask, 1, mode="constant", constant_values=False)
    out = np.zeros_like(mask, dtype=bool)
    for dy in range(3):
        for dx in range(3):
            out |= padded[dy : dy + mask.shape[0], dx : dx + mask.shape[1]]
    return out


def _binary_erode3(mask: np.ndarray) -> np.ndarray:
    padded = np.pad(mask, 1, mode="constant", constant_values=False)
    out = np.ones_like(mask, dtype=bool)
    for dy in range(3):
        for dx in range(3):
            out &= padded[dy : dy + mask.shape[0], dx : dx + mask.shape[1]]
    return out


def _largest_connected_component(mask: np.ndarray) -> np.ndarray:
    """Return boolean mask of the largest 4-connected foreground component."""
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=bool)
    best_coords: list[tuple[int, int]] = []

    ys, xs = np.nonzero(mask)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if visited[sy, sx]:
            continue
        comp: list[tuple[int, int]] = []
        q: deque[tuple[int, int]] = deque([(sy, sx)])
        visited[sy, sx] = True
        while q:
            cy, cx = q.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
        if len(comp) > len(best_coords):
            best_coords = comp

    out = np.zeros_like(mask, dtype=bool)
    if best_coords:
        by, bx = zip(*best_coords)
        out[np.array(by), np.array(bx)] = True
    return out


def _trace_moore_contour(mask: np.ndarray) -> list[tuple[float, float]]:
    """Trace ordered outer boundary of a binary component using Moore-Neighbor tracing."""
    padded = np.pad(mask, 1, mode="constant", constant_values=False)
    ys, xs = np.nonzero(padded)
    if len(ys) == 0:
        return []

    start = (int(ys[0]), int(xs[0]))
    # Clockwise 8-neighborhood offsets starting from West
    dirs = [(0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)]
    contour: list[tuple[float, float]] = [(float(start[1] - 1), float(start[0] - 1))]

    curr = start
    back_dir = 0  # entered from West
    max_steps = mask.shape[0] * mask.shape[1] * 2

    for _ in range(max_steps):
        found_next = False
        for offset in range(1, 9):
            d_idx = (back_dir + offset) % 8
            ny, nx = curr[0] + dirs[d_idx][0], curr[1] + dirs[d_idx][1]
            if padded[ny, nx]:
                curr = (ny, nx)
                back_dir = (d_idx + 4) % 8
                found_next = True
                break
        if not found_next or curr == start:
            break
        contour.append((float(curr[1] - 1), float(curr[0] - 1)))

    return contour


def _rdp_simplify(points: list[tuple[float, float]], epsilon: float) -> list[tuple[float, float]]:
    """Ramer-Douglas-Peucker polyline simplification."""
    if len(points) < 3:
        return points
    x1, y1 = points[0]
    x2, y2 = points[-1]
    dx, dy = x2 - x1, y2 - y1
    seg_len = math.hypot(dx, dy)

    max_dist = -1.0
    max_idx = 0
    for i in range(1, len(points) - 1):
        px, py = points[i]
        if seg_len < 1e-9:
            dist = math.hypot(px - x1, py - y1)
        else:
            dist = abs(dy * px - dx * py + x2 * y1 - y2 * x1) / seg_len
        if dist > max_dist:
            max_dist = dist
            max_idx = i

    if max_dist > epsilon:
        left = _rdp_simplify(points[: max_idx + 1], epsilon)
        right = _rdp_simplify(points[max_idx:], epsilon)
        return left[:-1] + right
    return [points[0], points[-1]]


def _measure_polygon_angularity(pts: list[tuple[float, float]]) -> float:
    """Measure 0..1 angularity from exterior turning angles of a simplified closed polygon."""
    n = len(pts)
    if n < 3:
        return 0.5
    sharp_corners = 0
    valid_angles = 0
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        v1 = (p1[0] - p0[0], p1[1] - p0[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1 = math.hypot(*v1)
        l2 = math.hypot(*v2)
        if l1 < 1e-6 or l2 < 1e-6:
            continue
        cos_a = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
        turn_deg = math.degrees(math.acos(cos_a))
        valid_angles += 1
        if turn_deg >= 42.0:
            sharp_corners += 1
    if valid_angles == 0:
        return 0.5
    return round(sharp_corners / valid_angles, 3)


def _trace_motif_from_pin(
    pin: ScrapedPin,
    assets_dir: Path,
    motif_num: int,
    grid_size: int = 96,
) -> MotifAsset | None:
    """Attempt figure-ground segmentation in CIELAB and trace the main silhouette into a clean SVG."""
    img_path = Path(pin.local_path)
    if not img_path.exists():
        return None

    with Image.open(img_path) as raw:
        small = ImageOps.fit(raw.convert("RGB"), (grid_size, grid_size), method=Image.Resampling.LANCZOS)
    arr = np.asarray(small, dtype=np.uint8)
    lab = _rgb_to_lab_fast(arr.reshape(-1, 3)).reshape(grid_size, grid_size, 3)

    # Estimate backdrop LAB from outer 4-pixel perimeter
    border_pixels = np.concatenate(
        [
            lab[:4, :, :].reshape(-1, 3),
            lab[-4:, :, :].reshape(-1, 3),
            lab[:, :4, :].reshape(-1, 3),
            lab[:, -4:, :].reshape(-1, 3),
        ],
        axis=0,
    )
    bg_lab = np.median(border_pixels, axis=0)
    dist_map = np.linalg.norm(lab - bg_lab[None, None, :], axis=2)

    thresh = max(17.0, float(np.percentile(dist_map, 66)))
    raw_mask = dist_map >= thresh

    # Pure-NumPy morphological closing then opening to remove speckles
    clean_mask = _binary_erode3(_binary_dilate3(raw_mask))
    clean_mask = _binary_dilate3(_binary_erode3(clean_mask))

    comp = _largest_connected_component(clean_mask)
    area_px = int(np.sum(comp))
    area_ratio = area_px / float(grid_size * grid_size)

    # Reject empty/tiny noise or full-frame textures that cover everything
    if area_ratio < 0.045 or area_ratio > 0.72:
        return None

    contour = _trace_moore_contour(comp)
    if len(contour) < 12:
        return None

    # Simplify closed contour by splitting at farthest point from start
    p0 = contour[0]
    farthest_i = max(range(1, len(contour)), key=lambda i: math.hypot(contour[i][0] - p0[0], contour[i][1] - p0[1]))
    half1 = _rdp_simplify(contour[: farthest_i + 1], epsilon=2.1)
    half2 = _rdp_simplify(contour[farthest_i:] + [p0], epsilon=2.1)
    poly = half1[:-1] + half2[:-1]
    if len(poly) < 4:
        return None

    xs = [pt[0] for pt in poly]
    ys = [pt[1] for pt in poly]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span = max(max_x - min_x, max_y - min_y, 1.0)
    scale = 86.0 / span
    pad_x = (100.0 - (max_x - min_x) * scale) * 0.5
    pad_y = (100.0 - (max_y - min_y) * scale) * 0.5

    norm_pts = [
        (round((x - min_x) * scale + pad_x, 1), round((y - min_y) * scale + pad_y, 1))
        for x, y in poly
    ]

    # Perimeter & raggedness on normalized polygon
    perim = sum(
        math.hypot(norm_pts[(i + 1) % len(norm_pts)][0] - norm_pts[i][0], norm_pts[(i + 1) % len(norm_pts)][1] - norm_pts[i][1])
        for i in range(len(norm_pts))
    )
    shoelace = abs(
        sum(
            norm_pts[i][0] * norm_pts[(i + 1) % len(norm_pts)][1]
            - norm_pts[(i + 1) % len(norm_pts)][0] * norm_pts[i][1]
            for i in range(len(norm_pts))
        )
    ) * 0.5
    raggedness = round((perim**2) / max(4.0 * math.pi * shoelace, 1.0), 2)
    angularity = _measure_polygon_angularity(norm_pts)

    # Mean foreground color from the pin itself
    fg_rgb = arr[comp].mean(axis=0)
    fill_hex = _rgb_to_hex((int(fg_rgb[0]), int(fg_rgb[1]), int(fg_rgb[2])))

    # Emit smooth midpoint quadratic Bezier curves (Q) for organic/mixed silhouettes, crisp polygons for sharp angular marks
    n_pts = len(norm_pts)
    if angularity < 0.80 and n_pts >= 5:
        mid_x0 = round((norm_pts[-1][0] + norm_pts[0][0]) * 0.5, 1)
        mid_y0 = round((norm_pts[-1][1] + norm_pts[0][1]) * 0.5, 1)
        segs = [f"M {mid_x0} {mid_y0}"]
        for i in range(n_pts):
            cx, cy = norm_pts[i]
            nx, ny = norm_pts[(i + 1) % n_pts]
            mx, my = round((cx + nx) * 0.5, 1), round((cy + ny) * 0.5, 1)
            segs.append(f"Q {cx} {cy} {mx} {my}")
        path_d = " ".join(segs) + " Z"
    else:
        path_d = (
            f"M {norm_pts[0][0]} {norm_pts[0][1]} "
            + " ".join(f"L {x} {y}" for x, y in norm_pts[1:])
            + " Z"
        )

    svg_name = f"motif_{motif_num:02d}.svg"
    svg_path = assets_dir / svg_name
    svg_content = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">\n'
        f'  <path d="{path_d}" fill="{fill_hex}" />\n'
        f"</svg>\n"
    )
    svg_path.write_text(svg_content, encoding="utf-8")

    return MotifAsset(
        id=f"motif_{motif_num:02d}",
        source_pin_index=pin.index,
        fill_hex=fill_hex,
        svg_path=path_d,
        area_ratio=round(area_ratio, 3),
        angularity=angularity,
        raggedness=raggedness,
        svg_file=f"assets/{svg_name}",
    )


def _write_motif_pattern_svg(motifs: list[MotifAsset], output_path: Path) -> str:
    """Compose a seamless 240x240 brick-offset SVG wallpaper pattern from traced real motifs."""
    if not motifs:
        return ""
    m1 = motifs[0]
    m2 = motifs[1] if len(motifs) > 1 else motifs[0]
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">\n'
        f'  <g transform="translate(20, 20) scale(0.68) rotate(-6 50 50)" opacity="0.22">\n'
        f'    <path d="{m1.svg_path}" fill="{m1.fill_hex}" />\n'
        "  </g>\n"
        f'  <g transform="translate(140, 130) scale(0.62) rotate(8 50 50)" opacity="0.20">\n'
        f'    <path d="{m2.svg_path}" fill="{m2.fill_hex}" />\n'
        "  </g>\n"
        "</svg>\n"
    )
    output_path.write_text(svg, encoding="utf-8")
    return f"assets/{output_path.name}"


def extract_visual_assets(
    pins: list[ScrapedPin],
    pin_summaries: list[PinColorSummary],
    board_dir: Path,
) -> VisualAssets:
    """Extract real seamless surface textures, high-pass grain PNG, and traced SVG silhouettes."""
    assets_dir = board_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    summary_by_id = {s.pin_id: s for s in pin_summaries}
    textures: list[TextureAsset] = []
    notes: list[str] = []

    # 1. Pick highest-texture pin for real seamless surface tile + high-pass grain overlay
    ranked_by_texture = sorted(
        [p for p in pins if p.local_path and Path(p.local_path).exists()],
        key=lambda p: summary_by_id[p.pin_id].texture_score if p.pin_id in summary_by_id else 0.0,
        reverse=True,
    )

    grain_file = ""
    grain_opacity = 0.0
    if ranked_by_texture:
        best_tex_pin = ranked_by_texture[0]
        best_score = summary_by_id[best_tex_pin.pin_id].texture_score if best_tex_pin.pin_id in summary_by_id else 0.0
        seamless = _make_seamless_tile(Path(best_tex_pin.local_path), tile_size=256)
        surface_path = assets_dir / "texture_surface.jpg"
        seamless.save(surface_path, format="JPEG", quality=88)
        textures.append(
            TextureAsset(
                id="surface_primary",
                kind="surface",
                source_pin_index=best_tex_pin.index,
                file="assets/texture_surface.jpg",
                grain_score=best_score,
            )
        )

        grain_png = _extract_highpass_grain_png(seamless)
        grain_path = assets_dir / "texture_grain.png"
        grain_png.save(grain_path, format="PNG")
        grain_file = "assets/texture_grain.png"
        grain_opacity = round(min(0.28, max(0.08, best_score / 180.0)), 2)
        textures.append(
            TextureAsset(
                id="grain_overlay",
                kind="grain",
                source_pin_index=best_tex_pin.index,
                file=grain_file,
                grain_score=best_score,
            )
        )
        notes.append(
            f"Seamless surface tile and high-pass grain overlay extracted directly from Pin #{best_tex_pin.index} (Laplacian grain={best_score})."
        )

    # 2. Trace up to 4 real silhouettes from figure-ground pins (skip extreme full-bleed stone/noise pins)
    motifs: list[MotifAsset] = []
    for pin in pins:
        if len(motifs) >= 4:
            break
        t_score = summary_by_id[pin.pin_id].texture_score if pin.pin_id in summary_by_id else 0.0
        if t_score >= 44.0 and len(pins) > 2:
            notes.append(
                f"Skipped silhouette tracing on Pin #{pin.index} (full-bleed surface texture, grain={t_score})."
            )
            continue
        motif = _trace_motif_from_pin(pin, assets_dir=assets_dir, motif_num=len(motifs) + 1)
        if motif is not None:
            motifs.append(motif)

    pattern_file = ""
    if motifs:
        pattern_file = _write_motif_pattern_svg(motifs, assets_dir / "pattern_motifs.svg")
        avg_ang = round(sum(m.angularity for m in motifs) / len(motifs), 3)
        if avg_ang >= 0.56:
            shape_lang = "angular"
        elif avg_ang <= 0.34:
            shape_lang = "organic"
        else:
            shape_lang = "mixed"
        notes.append(
            f"Traced {len(motifs)} SVG silhouettes directly from pins ({', '.join('#' + str(m.source_pin_index) for m in motifs)}); average angularity={avg_ang} ({shape_lang})."
        )
    else:
        avg_ang = 0.5
        shape_lang = "unknown"
        notes.append("No high-contrast isolated silhouettes detected; shape_language defaulted to 'unknown'.")

    return VisualAssets(
        shape_language=shape_lang,
        angularity=avg_ang,
        motifs=motifs,
        textures=textures,
        pattern_file=pattern_file,
        grain_file=grain_file,
        grain_opacity=grain_opacity,
        notes=notes,
    )
