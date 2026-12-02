import os
import sys
import json
import time
import csv
import requests
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────
FAL_MODEL        = "fal-ai/nano-banana-2"
QUEUE_BASE_URL   = f"https://queue.fal.run/{FAL_MODEL}"
DEFAULT_RATIO    = "auto"
DEFAULT_RES      = "1K"
DEFAULT_FORMAT   = "jpeg"
POLL_INTERVAL    = 4      # seconds between status checks
MAX_POLLS        = 60     # ~4 minutes max wait
LOG_PATH         = os.path.join(os.path.dirname(__file__), '..', 'logs', 'generation_log.csv')
LOG_FIELDS       = ["timestamp", "request_id", "category", "keyword",
                    "prompt_file", "output_file", "image_url",
                    "aspect_ratio", "resolution", "status"]

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def load_api_key():
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    if not os.path.exists(env_path):
        print(f"ERROR: .env not found at {env_path}")
        sys.exit(1)
    with open(env_path, 'r') as f:
        for line in f:
            if line.startswith('FAL_API_KEY='):
                return line.strip().split('=', 1)[1].strip('"\'')
    print("ERROR: FAL_API_KEY not found in .env")
    sys.exit(1)

def get_headers(api_key):
    return {
        "Content-Type": "application/json",
        "Authorization": f"Key {api_key}"
    }

def parse_name_parts(output_file):
    """Extract category and keyword from filename using naming convention."""
    basename = os.path.splitext(os.path.basename(output_file))[0]
    parts = basename.split('_')
    category = parts[0] if len(parts) > 0 else "misc"
    keyword   = parts[1] if len(parts) > 1 else "unknown"
    return category, keyword

def write_log(row: dict):
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    file_exists = os.path.exists(LOG_PATH)
    with open(LOG_PATH, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)
    print(f"  Log entry saved to {LOG_PATH}")

def download_image(image_url, output_file):
    os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
    print(f"Downloading image from {image_url}")
    resp = requests.get(image_url, timeout=30)
    resp.raise_for_status()
    with open(output_file, 'wb') as f:
        f.write(resp.content)
    print(f"OK: Saved to {output_file}")

def poll_for_result(request_id, headers):
    """Poll Fal.ai queue until completion or failure."""
    status_url = f"{QUEUE_BASE_URL}/requests/{request_id}/status"
    result_url = f"{QUEUE_BASE_URL}/requests/{request_id}"

    for attempt in range(1, MAX_POLLS + 1):
        time.sleep(POLL_INTERVAL)
        try:
            resp = requests.get(status_url, headers=headers, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"  Poll {attempt} error: {e} — retrying...")
            continue

        status = data.get("status", "")
        print(f"  Poll {attempt}: status = {status}")

        if status == "COMPLETED":
            result_resp = requests.get(result_url, headers=headers, timeout=15)
            if result_resp.status_code != 200:
                print(f"ERROR: Failed to get result. Status: {result_resp.status_code}")
                print(result_resp.text)
            result_resp.raise_for_status()
            return result_resp.json()

        elif status in ("FAILED", "ERROR"):
            print("ERROR: Task failed on Fal.ai side.")
            print(json.dumps(data, indent=2))
            return None

    print("ERROR: Timed out waiting for job completion.")
    return None


# ─────────────────────────────────────────────
#  MODE 1 — GENERATE (full cycle)
# ─────────────────────────────────────────────

def generate(prompt_file, output_file, aspect_ratio):
    api_key = load_api_key()
    headers = get_headers(api_key)
    category, keyword = parse_name_parts(output_file)

    # Load prompt JSON
    with open(prompt_file, 'r', encoding='utf-8') as f:
        prompt_json = json.load(f)

    api_params   = prompt_json.pop("api_parameters", {})
    image_input  = prompt_json.pop("image_input", None)
    prompt_string = json.dumps(prompt_json)

    payload = {
        "prompt": prompt_string,
        "aspect_ratio": api_params.get("aspect_ratio", aspect_ratio),
        "resolution":   api_params.get("resolution", DEFAULT_RES),
        "output_format": api_params.get("output_format", DEFAULT_FORMAT),
        "num_images": 1
    }
    if image_input:
        payload["image_input"] = image_input

    # Submit task
    print(f"Submitting task to Fal.ai ({FAL_MODEL})...")
    try:
        resp = requests.post(QUEUE_BASE_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        result = resp.json()
    except Exception as e:
        print(f"ERROR submitting task: {e}")
        if 'resp' in locals():
            print(resp.text)
        sys.exit(1)

    request_id = result.get("request_id")
    if not request_id:
        print("ERROR: No request_id returned.")
        print(result)
        sys.exit(1)

    print(f"Task submitted. Request ID: {request_id}. Polling...")

    # Poll
    final = poll_for_result(request_id, headers)
    _finalize(final, request_id, output_file, category, keyword,
              prompt_file, payload["aspect_ratio"], payload["resolution"])


# ─────────────────────────────────────────────
#  MODE 2 — RECOVER (by request_id)
# ─────────────────────────────────────────────

def recover(request_id, output_file):
    api_key = load_api_key()
    headers = get_headers(api_key)
    category, keyword = parse_name_parts(output_file)

    print(f"Recovering request ID: {request_id}")
    result_url = f"{QUEUE_BASE_URL}/requests/{request_id}"

    try:
        resp = requests.get(result_url, headers=headers, timeout=15)
        if resp.status_code != 200:
            print(f"ERROR: Failed to get result. Status: {resp.status_code}")
            print(resp.text)
        resp.raise_for_status()
        final = resp.json()
    except Exception as e:
        print(f"ERROR fetching result: {e}")
        sys.exit(1)

    _finalize(final, request_id, output_file, category, keyword,
              prompt_file=None, aspect_ratio="unknown", resolution="unknown")


# ─────────────────────────────────────────────
#  SHARED FINALIZATION
# ─────────────────────────────────────────────

def _finalize(result, request_id, output_file, category, keyword,
              prompt_file, aspect_ratio, resolution):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not result:
        write_log({
            "timestamp": timestamp, "request_id": request_id,
            "category": category, "keyword": keyword,
            "prompt_file": prompt_file or "", "output_file": output_file,
            "image_url": "", "aspect_ratio": aspect_ratio,
            "resolution": resolution, "status": "FAILED"
        })
        sys.exit(1)

    images = result.get("images", [])
    if not images:
        print("ERROR: No images in result.")
        print(json.dumps(result, indent=2))
        sys.exit(1)

    image_url = images[0].get("url", "")
    try:
        download_image(image_url, output_file)
        status = "SUCCESS"
    except Exception as e:
        print(f"ERROR downloading image: {e}")
        status = "DOWNLOAD_FAILED"

    write_log({
        "timestamp": timestamp, "request_id": request_id,
        "category": category, "keyword": keyword,
        "prompt_file": prompt_file or "",
        "output_file": output_file,
        "image_url": image_url,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "status": status
    })

    if status != "SUCCESS":
        sys.exit(1)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

def run():
    if len(sys.argv) < 3:
        print("Usage:")
        print("  Generate:  python generate_fal.py <prompt.json> <output.jpg> [aspect_ratio]")
        print("  Recover:   python generate_fal.py --recover <request_id> <output.jpg>")
        sys.exit(1)

    if sys.argv[1] == "--recover":
        if len(sys.argv) < 4:
            print("Usage: python generate_fal.py --recover <request_id> <output.jpg>")
            sys.exit(1)
        recover(request_id=sys.argv[2], output_file=sys.argv[3])
    else:
        prompt_file  = sys.argv[1]
        output_file  = sys.argv[2]
        aspect_ratio = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_RATIO
        generate(prompt_file, output_file, aspect_ratio)

if __name__ == "__main__":
    run()
