"""Reusable fast uint8 rendering, bilingual subtitle, VFX, and SRT library for dark-horror-vertical-video."""

import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 24

EN_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
EN_SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
EN_MONO = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
ZH_SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

SUB_Y1, SUB_Y2 = 1320, 1840
TOP_Y1, TOP_Y2 = 110, 240

BAD_ZH_LEAD = "，。、；：？！”—…"


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def smoothstep(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0 + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def load_plate(directory, filename):
    path = os.path.join(directory, filename)
    im = cv2.imread(path)
    assert im is not None, f"Missing asset: {path}"
    if im.shape[1] != W or im.shape[0] != H:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    return im


def make_procedural_backdrop(seed=7):
    """Fallback A24 obsidian-slate dark textured backdrop when no custom Title-Backdrop PNG is supplied."""
    rng = np.random.default_rng(seed)
    yy = np.linspace(-1.0, 1.0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
    r = np.sqrt(xx * xx * 0.85 + (yy + 0.12) ** 2 * 0.72)
    glow = np.clip(1.0 - r * 0.92, 0.0, 1.0) ** 1.8
    # Low-frequency cloud texture
    coarse = rng.normal(0.0, 1.0, (H // 24, W // 24)).astype(np.float32)
    cloud = cv2.resize(coarse, (W, H), interpolation=cv2.INTER_CUBIC)
    cloud = cv2.GaussianBlur(cloud, (0, 0), 35)
    cloud = (cloud - cloud.min()) / (cloud.max() - cloud.min() + 1e-6)
    base = np.zeros((H, W, 3), dtype=np.float32)
    # BGR palette: obsidian (#070A0D) -> slate-teal (#1D2A30)
    base[:, :, 0] = 13.0 + 26.0 * glow * (0.65 + 0.35 * cloud)
    base[:, :, 1] = 10.0 + 22.0 * glow * (0.65 + 0.35 * cloud)
    base[:, :, 2] = 7.0 + 16.0 * glow * (0.65 + 0.35 * cloud)
    return np.clip(base, 0, 255).astype(np.uint8)


def make_procedural_mist_wide(seed=19, width_mult=2):
    """Fallback seamless horizontally tileable fog sheet when no custom Mist-Overlay PNG is supplied."""
    rng = np.random.default_rng(seed)
    mw = W * width_mult
    layer = np.zeros((H, W), dtype=np.float32)
    for grid, weight, sigma in [(12, 0.55, 65), (28, 0.30, 32), (64, 0.15, 14)]:
        n = rng.uniform(0.0, 1.0, (grid, max(4, grid // 2))).astype(np.float32)
        up = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
        up = cv2.GaussianBlur(up, (0, 0), sigma)
        layer += weight * up
    layer = (layer - layer.min()) / (layer.max() - layer.min() + 1e-6)
    # Soft vertical fade so bottom subtitle zone stays dark
    vfade = np.ones((H, 1), dtype=np.float32)
    vfade[:180, 0] = np.linspace(0.25, 1.0, 180)
    vfade[1240:, 0] = np.linspace(1.0, 0.0, H - 1240)
    layer = np.clip((layer ** 1.35) * vfade * 165.0, 0, 255).astype(np.uint8)
    bgr = np.stack([layer, (layer * 0.96).astype(np.uint8), (layer * 0.88).astype(np.uint8)], axis=2)
    return np.tile(bgr, (1, width_mult, 1))


def check_pair_alignment(plate_a, plate_b, region_slice=(slice(0, 260), slice(None))):
    """Return mean abs pixel difference on an unchanged border slice to verify A/B pixel lock."""
    return float(np.mean(np.abs(plate_a[region_slice].astype(np.float32) - plate_b[region_slice].astype(np.float32))))


def warp_ui_onto_quad(plate_bgr, ui_bgr, dst_pts, ui_weight=0.80):
    """Perspective-warp a crisp UI buffer onto a 4-point screen quad [TL, TR, BR, BL] with feathered edge."""
    sh, sw = ui_bgr.shape[:2]
    src_pts = np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]])
    dst = np.float32(dst_pts)
    M = cv2.getPerspectiveTransform(src_pts, dst)
    warped = cv2.warpPerspective(ui_bgr, M, (W, H), flags=cv2.INTER_LINEAR)
    mask = np.zeros((H, W), dtype=np.float32)
    cv2.fillConvexPoly(mask, dst.astype(np.int32), 1.0)
    mask = cv2.GaussianBlur(mask, (5, 5), 0)[:, :, None]
    orig = plate_bgr.astype(np.float32)
    comp = orig * (1.0 - mask) + (warped.astype(np.float32) * ui_weight + orig * (1.0 - ui_weight)) * mask
    return np.clip(comp, 0, 255).astype(np.uint8)


def wrap_zh_balanced(zh_text, font_zh=None, max_zh_w=976):
    """Pixel-width-verified 1–2 line Chinese wrapper that avoids splitting ——/…… or orphaning punctuation."""
    if font_zh is None:
        font_zh = ImageFont.truetype(ZH_SERIF, 35, index=2)
    draw = ImageDraw.Draw(Image.new("RGBA", (W, 80)))
    if draw.textbbox((0, 0), zh_text, font=font_zh)[2] <= max_zh_w:
        return [zh_text]

    best_p, best_score = -1, 1e9
    for p in range(6, len(zh_text) - 4):
        if zh_text[p] in BAD_ZH_LEAD:
            continue
        if p > 0 and zh_text[p - 1] in "—…" and zh_text[p] == zh_text[p - 1]:
            continue
        l1, l2 = zh_text[:p].strip(), zh_text[p:].strip()
        w1 = draw.textbbox((0, 0), l1, font=font_zh)[2]
        w2 = draw.textbbox((0, 0), l2, font=font_zh)[2]
        if w1 > max_zh_w or w2 > max_zh_w:
            continue
        is_punct = p > 0 and zh_text[p - 1] in BAD_ZH_LEAD
        score = abs(w1 - w2) + (0 if is_punct else 180)
        if score < best_score:
            best_score = score
            best_p = p
    if best_p == -1:
        best_p = len(zh_text) // 2
    return [zh_text[:best_p].strip(), zh_text[best_p:].strip()]


def verify_all_zh_subtitles(segments, max_zh_w=976):
    """Pre-flight assertion ensuring every Chinese subtitle line fits <= max_zh_w with clean line starts."""
    font_zh = ImageFont.truetype(ZH_SERIF, 35, index=2)
    draw = ImageDraw.Draw(Image.new("RGBA", (W, 80)))
    for s in segments:
        lines = wrap_zh_balanced(s["zh"], font_zh=font_zh, max_zh_w=max_zh_w)
        ws = [draw.textbbox((0, 0), ln, font=font_zh)[2] for ln in lines]
        assert all(w <= max_zh_w for w in ws), f"ZH overflow on seg {s.get('id')}: {ws} {lines}"
        if len(lines) > 1:
            assert lines[1][0] not in BAD_ZH_LEAD, f"Orphan ZH punctuation on seg {s.get('id')}: {lines}"
    return True


def render_title_card(backdrop_bgr, title, subtitle=None, kicker=None):
    if backdrop_bgr is None:
        backdrop_bgr = make_procedural_backdrop()
    img = Image.fromarray(cv2.cvtColor(backdrop_bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img)
    if kicker:
        f_k = ImageFont.truetype(EN_MONO, 24)
        kb = draw.textbbox((0, 0), kicker, font=f_k)
        draw.text(((W - (kb[2] - kb[0])) // 2, H // 2 - 185), kicker, font=f_k, fill=(210, 72, 68))
    f_main = ImageFont.truetype(EN_SERIF, 58)
    tb = draw.textbbox((0, 0), title, font=f_main)
    tx, ty = (W - (tb[2] - tb[0])) // 2, H // 2 - 125
    draw.text((tx, ty + 4), title, font=f_main, fill=(0, 0, 0))
    draw.text((tx, ty), title, font=f_main, fill=(242, 240, 234))
    draw.line([(W // 2 - 120, H // 2 - 36), (W // 2 + 120, H // 2 - 36)], fill=(198, 50, 48), width=2)
    if subtitle:
        f_sub = ImageFont.truetype(ZH_SERIF, 36, index=2)
        sb = draw.textbbox((0, 0), subtitle, font=f_sub)
        draw.text(((W - (sb[2] - sb[0])) // 2, H // 2 - 4), subtitle, font=f_sub, fill=(184, 188, 184))
    return cv2.cvtColor(np.array(img, dtype=np.uint8), cv2.COLOR_RGB2BGR)


def render_top_pill_roi(text, accent=(195, 54, 50)):
    rh = TOP_Y2 - TOP_Y1
    img = Image.new("RGBA", (W, rh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f = ImageFont.truetype(EN_MONO, 25)
    tw = draw.textbbox((0, 0), text, font=f)[2]
    x1, y1 = (W - tw) // 2 - 28, 42
    draw.rounded_rectangle([x1, y1, x1 + tw + 56, y1 + 52], radius=8, fill=(14, 18, 22, 206), outline=(*accent, 205), width=2)
    draw.text((x1 + 28, y1 + 12), text, font=f, fill=(238, 236, 232, 245))
    return cv2.cvtColor(np.array(img, dtype=np.uint8), cv2.COLOR_RGBA2BGRA)


def render_cb_waveform_roi(t_sec, label="CB CH-09 · FERRYMAN [TX]"):
    rh = TOP_Y2 - TOP_Y1
    img = Image.new("RGBA", (W, rh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f = ImageFont.truetype(EN_MONO, 24)
    tw = draw.textbbox((0, 0), label, font=f)[2]
    total_w = tw + 148
    x1, y1 = (W - total_w) // 2, 42
    draw.rounded_rectangle([x1, y1, x1 + total_w, y1 + 52], radius=8, fill=(12, 18, 16, 215), outline=(88, 182, 118, 215), width=2)
    dot_a = int(170 + 85 * math.sin(t_sec * 11.0))
    draw.ellipse([x1 + 16, y1 + 20, x1 + 28, y1 + 32], fill=(95, 224, 132, dot_a))
    draw.text((x1 + 38, y1 + 13), label, font=f, fill=(232, 244, 234, 248))
    bx0, cy = x1 + 48 + tw, y1 + 26
    for k in range(10):
        amp = abs(math.sin(t_sec * (10.5 + k * 2.1) + k * 0.9)) * 0.65 + abs(math.cos(t_sec * 17.3 - k)) * 0.35
        bh = max(3, int(14 * amp))
        bx = bx0 + k * 7
        draw.rectangle([bx, cy - bh, bx + 4, cy + bh], fill=(104, 214, 136, 228))
    return cv2.cvtColor(np.array(img, dtype=np.uint8), cv2.COLOR_RGBA2BGRA)


def render_subtitle_roi(en_text, zh_text, highlight_phrase=None, speaker="narrator", speaker_colors=None):
    rh = SUB_Y2 - SUB_Y1
    img = Image.new("RGBA", (W, rh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font_en = ImageFont.truetype(EN_SERIF, 40)
    font_zh = ImageFont.truetype(ZH_SERIF, 35, index=2)

    for y in range(rh):
        u = y / rh
        alpha = int(178 * math.sin(math.pi * u) ** 1.25)
        draw.line([(0, y), (W, y)], fill=(4, 6, 8, alpha))

    max_w = 924
    words = en_text.split(" ")
    en_lines, cur, cur_start, pos = [], "", 0, 0
    for wd in words:
        cand = (cur + " " + wd).strip()
        if draw.textbbox((0, 0), cand, font=font_en)[2] <= max_w or not cur:
            if not cur:
                cur_start = pos
            cur = cand
        else:
            en_lines.append((cur, cur_start))
            cur, cur_start = wd, pos
        pos += len(wd) + 1
    if cur:
        en_lines.append((cur, cur_start))

    hl_span = None
    if highlight_phrase:
        p0 = en_text.lower().find(highlight_phrase.lower())
        if p0 != -1:
            hl_span = (p0, p0 + len(highlight_phrase))

    zh_lines = wrap_zh_balanced(zh_text, font_zh=font_zh, max_zh_w=976)

    en_lh, zh_lh = 48, 44
    total_h = len(en_lines) * en_lh + 16 + len(zh_lines) * zh_lh
    base_y = 248 - total_h // 2

    default_cols = {
        "narrator": (246, 245, 240, 255),
        "alice": (236, 244, 246, 255),
        "rob": (238, 228, 206, 255),
        "rob_radio": (212, 232, 214, 255),
        "entity": (238, 218, 218, 255),
    }
    if speaker_colors:
        default_cols.update(speaker_colors)
    en_col = default_cols.get(speaker, (246, 245, 240, 255))
    hl_col = (232, 56, 54, 255)

    for idx, (line, line_s) in enumerate(en_lines):
        ly = base_y + idx * en_lh
        lw = draw.textbbox((0, 0), line, font=font_en)[2]
        lx = (W - lw) // 2
        for ox, oy in [(0, 3), (2, 2), (-2, 2), (0, 5)]:
            draw.text((lx + ox, ly + oy), line, font=font_en, fill=(0, 0, 0, 195))
        line_e = line_s + len(line)
        if hl_span and not (hl_span[1] <= line_s or hl_span[0] >= line_e):
            a = max(0, hl_span[0] - line_s)
            b = min(len(line), hl_span[1] - line_s)
            cx = lx
            for pt, col in [(line[:a], en_col), (line[a:b], hl_col), (line[b:], en_col)]:
                if pt:
                    draw.text((cx, ly), pt, font=font_en, fill=col)
                    cx += draw.textbbox((0, 0), pt, font=font_en)[2]
        else:
            draw.text((lx, ly), line, font=font_en, fill=en_col)

    zy = base_y + len(en_lines) * en_lh + 16
    for idx, zline in enumerate(zh_lines):
        zw = draw.textbbox((0, 0), zline, font=font_zh)[2]
        zx = (W - zw) // 2
        for ox, oy in [(0, 3), (2, 2), (-2, 2)]:
            draw.text((zx + ox, zy + idx * zh_lh + oy), zline, font=font_zh, fill=(0, 0, 0, 195))
        draw.text((zx, zy + idx * zh_lh), zline, font=font_zh, fill=(214, 212, 202, 246))

    return cv2.cvtColor(np.array(img, dtype=np.uint8), cv2.COLOR_RGBA2BGRA)


def handheld_offsets(t):
    """Subtle organic dual-frequency handheld breathing drift (px, py, angle_deg)."""
    hx = 3.2 * math.sin(t * 0.62) + 1.6 * math.sin(t * 1.43)
    hy = 2.6 * math.cos(t * 0.51) + 1.3 * math.sin(t * 1.19)
    h_ang = 0.14 * math.sin(t * 0.41)
    return hx, hy, h_ang


def apply_cam_u8(plate_u8, zoom, px=0.0, py=0.0, angle_deg=0.0):
    cx = W * 0.50 + px
    cy = H * 0.45 + py
    if abs(angle_deg) < 0.01:
        M = np.array([[zoom, 0.0, W * 0.50 - cx * zoom], [0.0, zoom, H * 0.45 - cy * zoom]], dtype=np.float32)
    else:
        M = cv2.getRotationMatrix2D((cx, cy), angle_deg, zoom)
        M[0, 2] += W * 0.50 - cx
        M[1, 2] += H * 0.45 - cy
    return cv2.warpAffine(plate_u8, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)


def precompute_rain_tiled(seed=42, streaks=210):
    """Pre-bake a 2x2 tiled cold rain sheet for zero-copy scrolling overlay."""
    rng = np.random.default_rng(seed)
    sheet = np.zeros((H, W, 3), dtype=np.uint8)
    for _ in range(streaks):
        x = int(rng.integers(0, W))
        y = int(rng.integers(0, H))
        length = int(rng.integers(32, 95))
        dx = int(rng.integers(-5, -1))
        val = int(rng.integers(120, 215))
        cv2.line(sheet, (x, y), (x + dx, y + length), (val, int(val * 0.96), int(val * 0.88)), 1, cv2.LINE_AA)
    sheet = cv2.GaussianBlur(sheet, (3, 3), 0)
    fade = np.ones((H, 1, 1), dtype=np.float32)
    fade[1280:, 0, 0] = np.linspace(1.0, 0.0, H - 1280)
    sheet = (sheet.astype(np.float32) * fade).astype(np.uint8)
    return np.tile(sheet, (2, 2, 1))


def add_rain_u8(frame, rain_tiled, fi, alpha=0.11, speed_y=46, speed_x=-3):
    if alpha <= 0.005:
        return frame
    oy = H - ((fi * speed_y) % H)
    ox = W - ((fi * speed_x) % W)
    if oy == H:
        oy = 0
    if ox == W:
        ox = 0
    return cv2.addWeighted(frame, 1.0, rain_tiled[oy : oy + H, ox : ox + W], alpha, 0)


def add_mist_u8(frame, mist_wide, fi, speed=1.4, alpha=0.14):
    if alpha <= 0.005:
        return frame
    mw = mist_wide.shape[1]
    ox = int((fi * speed) % (mw - W))
    return cv2.addWeighted(frame, 1.0, mist_wide[:, ox : ox + W], alpha, 0)


def apply_rgb_split_u8(frame, shift_px):
    s = int(round(shift_px))
    if s <= 0:
        return frame
    out = frame.copy()
    out[:, :-s, 0] = frame[:, s:, 0]
    out[:, s:, 2] = frame[:, :-s, 2]
    return out


def apply_static_glitch_u8(frame, strength, rng):
    if strength <= 0.01:
        return frame
    out = frame.copy()
    for _ in range(max(2, int(9 * strength))):
        y0 = int(rng.integers(140, 1260))
        bh = int(rng.integers(6, 36))
        sh = int(rng.integers(-int(38 * strength) - 1, int(38 * strength) + 2))
        if sh != 0:
            out[y0 : y0 + bh] = np.roll(out[y0 : y0 + bh], sh, axis=1)
    noise = rng.integers(0, 255, size=(1260 // 2, W // 2), dtype=np.uint8)
    noise_bgr = cv2.cvtColor(cv2.resize(noise, (W, 1260), interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR)
    out[:1260] = cv2.addWeighted(out[:1260], 1.0 - 0.32 * strength, noise_bgr, 0.32 * strength, 0)
    return out


def build_edge_vignette_mask():
    yy = np.linspace(-1.0, 1.0, H, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
    r = np.sqrt(xx * xx * 1.15 + (yy + 0.08) ** 2 * 0.92)
    return (np.clip((r - 0.42) / 0.85, 0.0, 1.0) ** 1.65)[:, :, None]


def apply_vignette_u8(frame, vig_mask, dark_amt=0.0, red_amt=0.0):
    if dark_amt <= 0.005 and red_amt <= 0.005:
        return frame
    f = frame.astype(np.float32)
    if dark_amt > 0.005:
        f *= 1.0 - dark_amt * vig_mask
    if red_amt > 0.005:
        f[:, :, 0] *= 1.0 - 0.45 * red_amt * vig_mask[:, :, 0]
        f[:, :, 1] *= 1.0 - 0.48 * red_amt * vig_mask[:, :, 0]
        f[:, :, 2] = np.clip(f[:, :, 2] + 92.0 * red_amt * vig_mask[:, :, 0], 0, 255)
    return np.clip(f, 0, 255).astype(np.uint8)


def blend_roi_bgra(frame_u8, y1, y2, roi_bgra, alpha_scale=1.0):
    if alpha_scale <= 0.01:
        return
    roi = frame_u8[y1:y2]
    a = roi_bgra[:, :, 3:4].astype(np.float32) * (alpha_scale / 255.0)
    frame_u8[y1:y2] = (roi.astype(np.float32) * (1.0 - a) + roi_bgra[:, :, :3].astype(np.float32) * a).astype(np.uint8)


def export_bilingual_srt(segments, out_path):
    """Export synced English + Simplified Chinese .srt file from timeline segments."""
    def fmt_ts(sec):
        ms = int(round(sec * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    blocks = [
        f"{idx}\n{fmt_ts(s['start'])} --> {fmt_ts(s['end'])}\n{s['en'].strip()}\n{s['zh'].strip()}\n"
        for idx, s in enumerate(segments, 1)
    ]
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(blocks))
    return out_path
