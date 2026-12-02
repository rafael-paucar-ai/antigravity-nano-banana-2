# Nano Banana 2 — Image Generation Skill

**Model:** `fal-ai/nano-banana-2` via Fal.ai Queue API  
**Goal:** Generate hyper-realistic, highly-controlled images using structured JSON prompts serialized into dense narrative strings.

---

## Quick Parameter Reference

| Parameter | Options | Notes |
|-----------|---------|-------|
| `aspect_ratio` | `1:1` `4:5` `3:4` `16:9` `9:16` `auto` | Use `4:5` for Instagram, `9:16` for Reels/Stories |
| `resolution` | `1K` `2K` `4K` | Default `1K`. Use `2K` for detailed product shots |
| `output_format` | `jpg` `png` | `jpg` for photos, `png` if transparency needed |
| `num_images` | `1–4` | Keep at `1` for controlled generation |
| `safety_tolerance` | `1` (strict) → `6` (permissive) | Default `4` |

---

## Core Prompt Schema (Dense Narrative Format)

All prompts are compiled into a **single dense JSON string** sent to the `prompt` field. This is the only format compatible with the Fal.ai API.

```json
{
  "prompt": "Ultra-descriptive narrative merging subject, lighting, camera, environment, and flaws. Use camera math (85mm, f/1.8, ISO 200), explicit imperfections (visible pores, mild redness), lighting behavior (direct flash creating sharp highlights on skin), and embedded negative commands (Do not beautify. No skin smoothing. No makeup enhancement.).",

  "negative_prompt": "plastic skin, airbrushed texture, skin smoothing, anatomy normalization, body proportion averaging, beautification filters, studio lighting, CGI, cartoon, editorial fashion proportions, depth flattening, dataset-average anatomy, overexposed, oversaturated, low resolution, blurry",

  "api_parameters": {
    "aspect_ratio": "4:5",
    "resolution": "1K",
    "output_format": "jpg"
  }
}
```

---

## Full Schema Reference (Build Before Serializing)

Use this to build your prompt mentally or in a draft — then flatten everything into the `prompt` string above.

```json
{
  "task": "string — e.g., 'single_portrait', 'product_flatlay', 'ugc_unboxing', '2x2_collage'",

  "output": {
    "aspect_ratio": "string — e.g., '4:5', '9:16', '1:1'",
    "resolution": "string — '1K' | '2K' | '4K'",
    "camera_style": "string — e.g., 'smartphone_front_camera', 'professional_dslr'"
  },

  "image_quality_simulation": {
    "sharpness": "string — e.g., 'tack_sharp', 'slightly_soft_edges'",
    "noise": "string — e.g., 'clean_digital', 'unfiltered_sensor_grain'",
    "compression_artifacts": "boolean — true to simulate UGC/uploaded content",
    "white_balance": "string — e.g., 'slightly_warm', 'cool_fluorescent'",
    "lens_imperfections": ["subtle chromatic aberration", "minor vignetting"]
  },

  "subject": {
    "type": "string — 'human_portrait' | 'product' | 'nature_macro' | 'infographic'",
    "appearance": {
      "skin_texture": "string — e.g., 'visible pores, natural imperfections, mild redness'",
      "hair": "string — e.g., 'natural, slightly disheveled, no styling product'",
      "expression": "string — e.g., 'candid smile, relaxed, not posing'"
    },
    "outfit": {
      "top": "string",
      "bottom": "string",
      "colors": "string"
    }
  },

  "environment": {
    "location": "string — e.g., 'urban street', 'home kitchen', 'gym'",
    "background": "string — e.g., 'blurred gym equipment, shallow depth of field'",
    "lighting": {
      "type": "string — e.g., 'direct on-camera flash', 'golden hour natural light'",
      "quality": "string — e.g., 'uneven, realistic, non-studio'"
    }
  },

  "multi_panel_layout": {
    "grid_panels": [
      {
        "panel": "string — 'top_left' | 'top_right' | 'bottom_left' | 'bottom_right'",
        "pose": "string",
        "action": "string"
      }
    ]
  },

  "explicit_restrictions": {
    "no_professional_retouching": true,
    "no_studio_lighting": true,
    "no_ai_beauty_filters": true,
    "no_high_end_camera_look": true
  },

  "negative_prompt": {
    "forbidden_elements": [
      "anatomy normalization", "body proportion averaging", "beautification filters",
      "skin smoothing", "plastic skin", "airbrushed texture", "stylized realism",
      "editorial fashion proportions", "depth flattening", "mirror selfies",
      "dataset-average anatomy", "wide-angle distortion", "lens compression not in reference"
    ]
  }
}
```

---

## Best Practices

1. **Camera math is mandatory:** Always include focal length, aperture, and ISO (`85mm, f/2.0, ISO 200`). Forces optical physics, not digital rendering.
2. **Name the imperfections explicitly:** "realistic skin" is not enough. Write `mild redness, subtle freckles, visible pores, unguided grooming`.
3. **Describe what the light does, not just what it is:** `direct on-camera flash creating sharp highlights on skin and a slightly darkened background`.
4. **Embed negative commands inside the positive prompt:** `Do not beautify. No makeup enhancement. No skin smoothing.`
5. **ISO discipline:** Keep below `ISO 800`. High grain in complex scenes triggers the model's illustration bias. Use physical imperfections instead of camera noise to sell realism.
6. **Omit unused blocks:** If generating a product, remove all human appearance fields. Keep the JSON lean.

---

## Pre-Built Prompt Examples

### Portrait — Male Gym Selfie
```json
{
  "prompt": "Ultra-realistic selfie of a man in his late 20s at a gym. Slight upward camera angle, arm extended holding phone. Natural male skin with visible pores, mild redness on cheeks, subtle stubble, no grooming enhancement. Wearing a plain grey athletic t-shirt. Background: blurred gym equipment, overhead fluorescent lighting creating uneven skin shadows. 35mm equivalent lens, f/2.2, ISO 400. Candid energy, not posed. Do not beautify or alter facial features. No skin smoothing. No studio lighting.",
  "negative_prompt": "plastic skin, airbrushed texture, studio lighting, anatomy normalization, beautification filters, editorial proportions, CGI, cartoon",
  "api_parameters": { "aspect_ratio": "4:5", "resolution": "1K", "output_format": "jpg" }
}
```

### Product — Sneaker White Flatlay
```json
{
  "prompt": "Top-down flatlay product photograph of a white low-top sneaker on a clean matte white surface. Natural diffused daylight from the left side creating soft shadows. Slight surface micro-texture visible on the shoe material. Minor dust particles on sole visible at macro level. 90mm macro lens, f/5.6, ISO 100. Hyper-detailed material rendering. No excessive highlight blowout. Clean sans-serif label 'NEW ARRIVAL' in bottom right corner, perfectly legible. Do not oversaturate. No CGI rendering look.",
  "negative_prompt": "CGI, plastic look, oversaturated colors, heavy post-processing, studio strobe flash, cartoon, low resolution",
  "api_parameters": { "aspect_ratio": "1:1", "resolution": "2K", "output_format": "jpg" }
}
```

### Collage — Sports 2x2 Grid
```json
{
  "prompt": "A 2x2 grid collage of four different candid sports moments of the same young woman in her mid-20s. Top-left: outdoor run, motion blur on legs, morning golden light. Top-right: gym cable machine, focused expression, overhead fluorescent. Bottom-left: yoga mat stretch, home environment, warm window light. Bottom-right: post-workout selfie, sweaty skin, slight upward angle. Consistent identity across all panels: natural skin texture, visible pores, athletic build. All panels feel candid and unretouched. 35mm, f/2.0, ISO 640. No beauty filters. No anatomy normalization.",
  "negative_prompt": "plastic skin, studio lighting, posed look, inconsistent identity, airbrushed texture, editorial proportions, CGI",
  "api_parameters": { "aspect_ratio": "4:5", "resolution": "2K", "output_format": "jpg" }
}
```

### UGC — Coffee Unboxing Desk
```json
{
  "prompt": "Authentic UGC-style photo of a coffee subscription box unboxing on a real home desk. Slightly messy desk environment: notebook, phone, laptop corner visible. Hands opening a kraft paper box revealing 3 coffee bags. Warm indoor tungsten lighting slightly overexposed on the box surface. Slight compression artifacts as if uploaded from a smartphone. Visible hand skin texture, no manicure. 28mm equivalent, f/2.8, ISO 800. Authentic, unsponsored feel. No professional photography setup. No perfect symmetry. Do not clean up the background.",
  "negative_prompt": "studio lighting, professional photography, clean background, CGI, oversaturated, airbrushed, anatomy normalization, plastic look",
  "api_parameters": { "aspect_ratio": "9:16", "resolution": "1K", "output_format": "jpg" }
}
```

---

## Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| **Plastic/waxy skin** | No negative prompt or too vague | Add full negative stack + `no_ai_beauty_filters: true` |
| **Over-smoothed features** | Missing explicit imperfections | Add `visible pores, mild redness, light acne marks` to prompt |
| **Illustration/art look** | ISO too high in complex scene | Reduce to ISO 400–800, remove heavy grain instructions |
| **Wrong body proportions** | Model averaging dataset proportions | Add `anatomy normalization` and `body proportion averaging` to negatives |
| **Inconsistent identity in collage** | No identity anchors across panels | Use `structural_preservation` + repeat key physical descriptors in each panel |
| **Text not legible** | Text instruction too vague | Specify exact string, font style, and position explicitly |
| **Flat/lifeless lighting** | Named light source without behavior | Describe what the light does: `casting sharp shadows on left cheekbone` |

---

## Execution via Fal.ai (Python Workflow)

**Prerequisites:**
1. `.env` file in project root containing: `FAL_API_KEY="your_key_here"`
2. JSON prompt file saved in `/prompts/{category}/`

**Generate image:**
```powershell
python .\scripts\generate_fal.py .\prompts\portrait\my_prompt.json .\images\portrait\portrait_male-gym-selfie_20250411_143022.jpg "4:5"
```

**Recover interrupted generation:**
```powershell
python .\scripts\generate_fal.py --recover {request_id} .\images\portrait\portrait_male-gym-selfie_20250411_143022.jpg
```
