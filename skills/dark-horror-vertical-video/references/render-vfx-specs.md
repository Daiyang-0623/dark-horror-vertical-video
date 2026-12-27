# Fast uint8 Rendering, VFX Catalog & Archival Reference

## 1. Performance Rules (Preventing 10-Minute Render Timeouts)
- **Never** run full-frame `float32` Python film grain or `float32` `warpAffine` per frame—that drops speed to `< 8 fps` and times out on 4–5 min videos.
- **Always** keep frame buffers in `uint8` (`bgr24`), use `cv2.warpAffine(..., flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)`, use **zero-copy 2×2 tiled slices** for rain (`precompute_rain_tiled` + `add_rain_u8`) and mist (`mist_wide` + `add_mist_u8`), pre-render subtitle/HUD ROIs once at startup (`SUB_Y1=1320..1840`, `TOP_Y1=110..240`), and offload 35mm film grain to native FFmpeg (`-vf "noise=alls=2:allf=t"`).
- Expected throughput: **25–45 fps** (`~2.5–4.5 min` total for a 5-minute 24fps 1080×1920 video).

## 2. Standard Linux Fonts (Ubuntu/Debian)
Install via `sudo apt-get install -y fonts-liberation fonts-noto-cjk` if missing:
- English Serif Bold: `/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf`
- English Sans Bold: `/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf`
- English Mono Bold: `/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf`
- Simplified Chinese Serif Bold: `/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc` (**ALWAYS pass `index=2`** for SC; `index=0` renders Japanese glyph variants).

## 3. Immersive Screen VFX Catalog (Implemented in `scripts/horror_video_lib.py`)
| Effect | Helper | Recommended Usage |
| :--- | :--- | :--- |
| **Organic Handheld Drift** | `handheld_offsets(t)` + `apply_cam_u8(..., angle_deg=...)` | Default subtle camera life on every shot (`±3px`, `±0.14°`) instead of static linear zooms. |
| **Scrolling Cold Rain** | `precompute_rain_tiled()` + `add_rain_u8()` | Rainy windows, wet suburban streets, exterior windshields (`alpha=0.08..0.13`, `speed_y=36..54`). Fades out cleanly above `y=1280` subtitle zone. |
| **Drifting Fog Layer** | `make_procedural_mist_wide()` (or custom PNG) + `add_mist_u8(frame, mist_wide, fi)` | Forests, foggy streets, driveways, tunnel mouths (`alpha=0.11..0.16`). |
| **Title / End Card Backdrop** | `make_procedural_backdrop()` (or custom PNG) + `render_title_card()` | Clean A24 obsidian-slate title cards and cliffhanger end cards. |
| **Steering Sway + Turn Signal** | `sway_x = 18*sin(ph)`, `angle = -0.65*sin(ph)` + amber ROI boost | Interior driving scenes synced to turn-signal audio clicks (`0.72s` period). |
| **Analog TV Static Glitch** | `apply_static_glitch_u8()` + `apply_rgb_split_u8()` | Apparition / supernatural static reveals (`1.5–2.2s` exponential decay synced to static surge SFX). |
| **Multi-Hit Impact Shockwave** | Damped `sin/cos` shake + `s_zoom` lunge + `apply_rgb_split_u8()` + `apply_vignette_u8(..., red_amt=...)` | Pixel-locked horror snap-cuts (`0.0s` crossfade), window slams, mirror shatters, jump shocks. |
| **Heartbeat Squeeze** | `hb_z = +0.014`, `dark_amt += 0.34` on 3 heartbeat timestamps | Climactic decision pauses (e.g., stopping at threshold/tunnel mouth). |
| **Live CB Radio Waveform HUD** | `render_cb_waveform_roi(t, label)` | Radio transmissions; renders pulsing green TX dot + 10 real-time animated EQ bars. |
| **Sweeping Overhead Tunnel Lights** | Gaussian vertical amber band scrolling top→bottom (`1.75s` cycle) + organic flicker | Subterranean driving / corridor progression shots. |
| **Perspective Screen UI Warp** | `warp_ui_onto_quad(plate_bgr, ui_bgr, dst_pts)` | Crisp email/chat/news screens on laptops, phones, or TVs without AI text artifacts. |

## 4. Subtitle & Transition Rules
- **Transitions**:
  - Reflective narrative beats: `0.35–0.55s` smooth `cv2.addWeighted` cross-dissolve.
  - Pixel-locked internal A→B reveals: `0.0s` cut with internal `smoothstep` blend (`1.5–3.5s`) for eerie slow materialization.
  - Shock reveals / face-snap beats: `0.0s` hard snap-cut (optionally preceded by downward look-away dip + rapid upward whip settle).
- **Pre-flight Subtitle Verification**:
  - Call `verify_all_zh_subtitles(segments, max_zh_w=976)` before rendering to assert every Chinese line is `<= 976px` wide and contains zero orphaned leading punctuation (`，。、；：？！”—…`) and zero split `——`/`……`.

## 5. Optional Google Drive Archival & Rate-Limit Pattern
When `gdrive` is connected and the user provides or attaches a target Drive folder (`<TARGET_DRIVE_FOLDER_ID>`):
- **Never** pass `--json` to `gdrive mutate` commands (`mkdir`, `upload`, `update`); use `--json` only with `gdrive readonly`.
- Always wrap Drive mutations in a retry helper (`sleep 1.3` on success; up to 5 attempts with `sleep 7` on `403 RATE_LIMIT_EXCEEDED`).
- For V2 revisions of an existing story, use `gdrive mutate update <file_id> <local_path> --mime-type <mime>` to replace MP4 / Master MP3 **in-place** (preserving Drive URLs and bookmarks) and only upload newly added PNGs to `assets/`.
- Always create/update actionable `.url.json` artifacts (`UserFacing: true`) for both the Drive MP4 and Drive story folder, and never use `attach_project_resource` for `.mp4` files.
