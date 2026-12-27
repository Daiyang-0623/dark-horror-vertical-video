# Codex / GPT Visual Asset Prompt Template (Style 1: Dark Cinematic Realism)

Use this template whenever designing a new story's shot pack or V2 expansion pack.
Fill in `<STORY_TITLE>`, `<COUNT>`, and the numbered shot list, then hand the
entire fenced block to the user for direct copy-paste to Codex/GPT.

---

```text
Please generate <COUNT> vertical (9:16, 1080x1920) cinematic dark horror still frames for "<STORY_TITLE>". All images MUST strictly share one unified visual language, color grading, film grain, and atmospheric restraint.

=== GLOBAL STYLE BIBLE (APPLY STRICTLY TO ALL IMAGES) ===
- Aspect Ratio & Size: 9:16 vertical portrait (1080x1920).
- Aesthetic: Dark Cinematic Realism inspired by A24 horror and Denis Villeneuve (Arrival, Prisoners, Hereditary). Photorealistic moody 35mm cinema still, subtle natural film grain, heavy overcast fog, wet asphalt/glass reflections, deep atmospheric shadows.
- Color Palette: Obsidian shadow black (#070A0D), cold overcast slate-teal (#1D2A30), damp misty grey (#6A7578), weathered olive/charcoal. Accents strictly restrained to dim sodium-vapor amber (#C48238) and dark dried-blood crimson (#8E1C1A). Never neon, never vibrant, never cartoon or glossy CGI.
- Subtitle Safe Zone: Keep the bottom 25% of every frame naturally dark, shadowed, or visually quiet (dark table, dark wet asphalt, dark dashboard, deep foreground shadow) for clean subtitle legibility.
- Human Figure Rule: Any people (unless explicitly specified as a misty close-up glass encounter) must be low-saturation, muted, shadowed silhouettes or distant figures partially dissolved in mist—NOT flat solid black cutouts and NOT bright front studio portraits or exaggerated cartoon faces.
- STRICT NEGATIVE CONSTRAINTS: ZERO readable text, ZERO letters, ZERO numbers, ZERO road signs with words, ZERO watermarks, ZERO UI frames or logos anywhere in any image. (If a laptop/TV/monitor appears, keep its screen a dim glowing blank slate-teal surface so UI can be composited cleanly later.)

=== SHOT LIST & PIXEL-LOCKED DIFFERENTIALS ===

1. Filename: 01A_<Scene_Name>.png
Scene: <Establishing/interior shot description, camera angle, lighting, bottom 25% dark zone, zero text.>

--- PIXEL-MATCHED A/B DIFFERENTIAL PAIR (CRITICAL: IDENTICAL CAMERA, FRAMING & BACKGROUND) ---

2. Filename: 02A_<Base_State>.png (Frame A)
Scene: <Calm / empty base state with exact composition and landmarks. Zero text.>

3. Filename: 02B_<Altered_State>.png (Frame B — MUST BE PIXEL-LOCKED TO 02A)
Scene: EXACT SAME camera angle, lighting, framing, foreground edges, and background landmarks as 02A_<Base_State>.png so they can crossfade or snap-cut seamlessly in video editing. ONLY <describe exact change: e.g., muted misty figures appear in the fog / apparition materializes / expression snaps from frozen smile to hollow-eyed fury slamming both hands against the wet glass>. Zero text.

--- END OF DIFFERENTIAL PAIR ---
```

---

## Asset Planning Checklist (Before Sending Prompt to User)

1. **<= 20s Rule**: Verify total shots cover the planned ~4–4.8 min audio with **no single shot held > 20s** (target 16–24 total shots, reusing 2–3 key locations from different angles/differentials when natural).
2. **Differential Variety**: Include at least **3–5 A/B or A/B/C differential progressions** (empty → populated, normal → anomalous, calm → shock).
3. **Optional Reusable Overlays**:
   - If the user has reusable mist (`Mist-Overlay.png`) or dark title-backdrop (`Title-Backdrop.png`) plates, reuse them across stories; otherwise the renderer automatically generates procedural dark obsidian backdrop and drifting fog via `make_procedural_backdrop()` and `make_procedural_mist_wide()`.
4. **Delivery Grouping**: Remind the user they can send generated PNGs back in batches of 5–6 preserving exact filenames.
