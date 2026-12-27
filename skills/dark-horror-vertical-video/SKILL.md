---
name: dark-horror-vertical-video
description: >-
  End-to-end production workflow for vertical (9:16, <=5 min) dark cinematic
  horror story videos adapted from Reddit (e.g. r/nosleep) with English
  multi-voice narration, synced English/Simplified Chinese bilingual subtitles,
  A/B differential scene assets generated via Codex/GPT, immersive uint8 screen
  VFX, visual QA, and optional Google Drive archival. Activate whenever the user
  asks to turn a horror story, Reddit post, or sequel part into a vertical
  narrated horror video, design Codex asset prompts for one, or revise/upgrade
  an existing horror video cut.
---

# Dark Cinematic Horror Vertical Video Workflow

Follow this standardized pipeline to produce consistent, high-retention `9:16`
narrated horror videos with minimal rework and token overhead.

## Locked Production Standards

| Dimension | Standard |
| :--- | :--- |
| **Format & Specs** | `1080×1920` (9:16 vertical), `24fps`, H.264 (`-preset veryfast -crf 21 -maxrate 4000k -pix_fmt yuv420p`), AAC `192k` `48kHz` stereo, native FFmpeg grain (`-vf "noise=alls=2:allf=t"`). |
| **Total Runtime** | **Strictly < 5 minutes** (`210–295s`). |
| **Shot Pacing** | **NO single scene may exceed 20 seconds** (target `8–18s` per shot; ~20–25 distinct visual beats per ~4.5 min video). Never hold one background across a 30–60s exposition block—split into establishing, detail, interior, rearview, reaction, and differential shots. |
| **Visual Aesthetic** | **Style 1 — Dark Cinematic Realism** (A24 / Denis Villeneuve mood): `#070A0D` obsidian shadows, `#1D2A30` cold slate-teal overcast mist, `#6A7578` damp fog grey, muted olive/charcoal; restrained sodium-vapor amber (`#C48238`) and dried-blood crimson (`#8E1C1A`) accents. Bottom 25% naturally dark for subtitle safe zone. **ZERO readable text/letters/numbers/UI** in generated image plates. |
| **Human Figures** | Low-saturation, muted, misty distant figures or shadowed silhouettes partially dissolved in fog—**never** solid flat black cutouts and **never** bright studio portraits/cartoon faces. Exception: climactic horror beats (e.g., car-window apparition) use grounded A24 realism obscured through wet glass/mist, paired as pixel-locked A→B differentials. |
| **Differential Scenes** | Design **pixel-locked A/B or A/B/C differential pairs** (empty street → misty crowd/convoy; empty path → ghostly figure; calm scene → apparition; frozen grin → sudden face-snap slam) with identical camera framing (`mean_diff ≈ 0` on static borders). |
| **Primary Narrator** | **`en-US-ChristopherNeural`** (deep, calm, authoritative default; switch only if the user specifies another voice). |
| **Supporting Cast (`edge-tts`)** | Female British: `en-GB-HollieNeural` (`en-GB-SoniaNeural` is unavailable); weathered older male: `en-US-SteffanNeural`; eerie/tense female: `en-US-AriaNeural`. |
| **Bilingual Subtitles** | Synced English (`LiberationSerif-Bold.ttf`, 40px) + Simplified Chinese (`NotoSerifCJK-Bold.ttc`, **`index=2`**, 35px) in bottom safe zone (`y=1320..1840`). Multi-line crimson keyword highlight (`#E83836`), subtle speaker color tinting, pixel-width verified Chinese wrap (`<= 976px`, never split `——`/`……`, never orphan leading punctuation). Always export synced `.srt`. |
| **Immersive Screen VFX** | Use fast `uint8` OpenCV SIMD helpers in [horror_video_lib.py](./scripts/horror_video_lib.py): organic handheld drift, zero-copy tiled rain streaks, drifting mist (uploaded PNG or procedural fallback), steering parallax sway + turn-signal glow, TV static glitch tear, multi-hit impact camera shake + RGB chromatic aberration split + dark crimson edge vignette, heartbeat pulse, live CB radio waveform HUD, and sweeping tunnel sodium lights. |
| **Optional Drive Archival** | If Google Drive (`gdrive`) is connected and a target Drive folder is attached to the project or specified by the user, archive `<Story_Slug>.mp4`, `<Story_Slug>_Bilingual.srt`, `<Story_Slug>_Master_Audio.mp3`, and `assets/` into `<Target_Drive_Folder>/<Story_Slug>/`. Otherwise deliver locally + preview artifact. |

---

## End-to-End 5-Phase Execution Runbook

### Phase 1: Story Intake, Shot Planning & Codex Prompt Pack
1. Read the source story (Reddit URL via `google:browse` + passive reference `.url.json` with `UserFacing: false`, or user-supplied text).
2. Break the adapted ~4–4.8 min bilingual script (~30–36 segments) into a **shot table where every single shot is `<= 20s`**, marking all **pixel-locked A/B differential pairs**.
3. Load [codex-prompt-template.md](./references/codex-prompt-template.md) and deliver a single copy-pasteable English prompt block to the user so they can generate `1080×1920` plates with Codex/GPT (or any image model).
4. **Wait** until all requested plates are uploaded before starting final rendering.

### Phase 2: Visual Asset Inspection
1. Inspect every uploaded PNG with `view_file` to confirm: `1080×1920` framing, A24 dark low-saturation consistency, dark bottom 25% safe zone, and zero unwanted text/watermarks.
2. For every pixel-locked A/B differential pair, verify static border alignment numerically (`mean_abs_diff < 5.0` on unchanged regions).
3. If an in-scene screen (e.g., laptop/monitor/TV) requires crisp text, measure its exact 4 corner pixels and overlay UI programmatically via `cv2.warpPerspective`.
4. If the user did not supply custom mist or title backdrop PNGs, use `make_procedural_mist_wide()` and `make_procedural_backdrop()` from [horror_video_lib.py](./scripts/horror_video_lib.py) automatically.

### Phase 3: Multi-Voice Narration & Soundscape Mixing
1. Ensure Python dependencies (`edge-tts`, `opencv-python-headless`, `pillow`, `numpy`, `scipy`) and `ffmpeg` + Liberation/Noto CJK fonts are installed before generating media.
2. Generate all voice segments with `edge-tts` (`48kHz` WAV), assemble `timeline.json`, and verify total duration `< 300s`.
3. Mix `master_audio.wav` (`48kHz` stereo): evolving dark thriller sub-bass drone + scene beds (wind, interior engine rumble, tunnel resonance) + smooth voice ducking + voice FX (CB radio `350–2900Hz` bandpass + squelch, exterior cold echo) + exact timestamp-locked horror SFX (chimes, static surges, turn-signal clicks, multi-hit window slams, glass shatter, heartbeats, dissonant A24 cliffhanger boom) + soft `tanh` limiter.
4. For V2 visual-only re-edits where narration stays unchanged, extract lossless PCM WAV directly from the V1 MP4 and layer only new SFX accents to guarantee bit-exact timing sync.

### Phase 4: Fast SIMD Rendering & Mandatory Visual QA
1. Read [render-vfx-specs.md](./references/render-vfx-specs.md) and import reusable utilities from [horror_video_lib.py](./scripts/horror_video_lib.py).
2. **Pre-flight subtitle assertion**: verify all Chinese subtitle lines render `<= 976px` with zero bad leading punctuation (`，。、；：？！”—…`) before launching the render.
3. Render `24fps` raw `bgr24` frames directly into FFmpeg (`-vf "noise=alls=2:allf=t" -c:v libx264 -preset veryfast -crf 21 -maxrate 4000k`), saving 9–15 representative `qa_*.jpg` frames (including all differential reveals, perspective overlays, HUD pills, and impact frames).
4. Verify MP4 streams with `ffprobe` and **visually inspect every QA JPEG via `view_file`** (plus opening/ending title cards). Fix any clipping, misaligned overlay, or subtitle wrapping defect and re-render before delivery.

### Phase 5: Preview Artifact, Optional Drive Archival & Cleanup
1. Export synced bilingual `.srt` from `timeline.json` and `256kbps` master `.mp3` from `master_audio.wav`.
2. Copy the final MP4 and QA JPEGs into `<Artifact Directory Path>` and write a user-facing Markdown preview artifact (`UserFacing: true`) embedding the MP4 (`![caption](/abs/path.mp4)`) and a QA keyframe `carousel`. (Never use `attach_project_resource` for MP4s.)
3. **If Google Drive is connected and a target folder is configured**:
   - Archive into `<Target_Drive_Folder>/<Story_Slug>/`: `<Story_Slug>.mp4`, `<Story_Slug>_Bilingual.srt`, `<Story_Slug>_Master_Audio.mp3`, plus `assets/` containing all used PNGs.
   - **Drive CLI rules**: never pass `--json` to `gdrive mutate`; add `sleep 1.2` between calls and a 4–5 attempt retry loop with `sleep 6–7` backoff for `403 RATE_LIMIT_EXCEEDED`; use `gdrive mutate update <fileID> <filepath>` for V2 in-place replacements (preserves IDs/links).
   - Verify final folder tree with `gdrive readonly tree <folder_id>` and create/update actionable `.url.json` bookmarks (`UserFacing: true`) for both the Drive MP4 and Drive folder.
4. Remove intermediate temp files (`seg_*.mp3`, `seg_*.wav`, `master_audio*.wav`, `qa_*.jpg`, `/tmp/*_stage`), keeping only final MP4, bilingual `.srt`, `timeline.json`, and production scripts.
