# Image-Gen-Testing — Gemini Project Organizer

This document defines the behavior, structure, and execution rules for the Nano Banana 2 image generation project using Anti-Gravity and Fal.ai.

---

## Project Structure

Always keep prompts, images, and logs organized within the project directory.

```
/Image-Gen-Testing/
├── images/          → All generated images, organized by category
├── prompts/         → JSON prompt files mirroring the /images/ subfolder structure
├── logs/            → generation_log.csv (single file, always appended, never replaced)
├── scripts/         → Python execution scripts
├── gemini.md        → This file (system instructions)
└── skill.md         → Nano Banana 2 image generation skill + master prompt reference
```

---

## Naming Convention

Every generated image must follow this exact naming format:

```
{category}_{keyword}_{YYYYMMDD}_{HHMMSS}.jpg
```

**Examples:**
- `portrait_male-gym-selfie_20250411_143022.jpg`
- `product_sneaker-white-flatlay_20250411_150301.jpg`
- `collage_sports-2x2-outdoor_20250411_161540.jpg`
- `ugc_coffee-unboxing-desk_20250411_170812.jpg`

**Rules:**
- `category`: always lowercase (`portrait`, `product`, `collage`, `ugc`, `misc`)
- `keyword`: short hyphenated description of the image, max 4 words
- No spaces anywhere. Use hyphens within the keyword block only.

---

## Image Generation Workflow

When the user requests one or more images:

1. Use the **Nano Banana 2 Image Generation Skill** (`skill.md`) to construct the prompt.
2. Save the JSON prompt to `/prompts/{category}/` mirroring the image destination.
3. Execute the script:
```powershell
python .\scripts\generate_fal.py .\prompts\{category}\your_prompt.json .\images\{category}\{filename}.jpg "4:5"
```
4. The script will automatically append an entry to `/logs/generation_log.csv`.
5. **For multiple images:** run each generation command separately. The agent must call the script once per image.

---

## Scripts Reference

| Script | Purpose | Status |
|--------|---------|--------|
| `generate_fal.py` | Submit prompt to Fal.ai, poll for result, download image, log to CSV | Active |

**Recovery mode** — if a generation was interrupted and you have the `request_id`, run:
```powershell
python .\scripts\generate_fal.py --recover {request_id} .\images\{category}\{filename}.jpg
```

---

## Log File

A single CSV at `/logs/generation_log.csv` is maintained automatically by the script.

Columns: `timestamp`, `request_id`, `category`, `keyword`, `prompt_file`, `output_file`, `image_url`, `aspect_ratio`, `resolution`, `status`

**Never delete or replace this file.** The script always appends to it.
