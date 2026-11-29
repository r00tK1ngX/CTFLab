#!/usr/bin/env python3
"""
Challenge: Something Handmade (UIUCTF 2026 - OSINT / 421 pts)
Author: Emma
Technique:
  1. Pivot on unaltered DeviantArt handle (@miphamakes) inside fictional Zelda wedding page
  2. Extract 3 helper names from posts: ["Carl", "Tessa", "Nolan"]
  3. Query Zola public RSVP API endpoints (read-only):
     - Metadata: /web-api/v1/publicwedding/slug/beldaandbink
     - Search groups: POST /web-api/v1/publicwedding/rsvp/guest/wedding-account/uuid/{uuid}/search-groups
     - Event retrieval: GET /web-api/v2/publicwedding/rsvp/guest-group/uuid/{group_uuid}/wedding-account/uuid/{uuid}
  4. Flag leaked in Carl's 4th event meal_options: uiuctf{handmade_with_a_hidden_detail_7c4e1d}
"""

import json
import urllib.request
import re

SLUG = "beldaandbink"
BASE_URL = "https://www.zola.com"
NAMES = ["Carl", "Tessa", "Nolan"]

def solve():
    # 1. Fetch wedding account UUID
    slug_url = f"{BASE_URL}/web-api/v1/publicwedding/slug/{SLUG}"
    req = urllib.request.Request(slug_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        meta = json.loads(resp.read().decode())
    wedding_uuid = meta["wedding_account_uuid"]
    print(f"[*] Wedding Account UUID: {wedding_uuid}")

    # 2. Search guest groups for helpers
    search_url = f"{BASE_URL}/web-api/v1/publicwedding/rsvp/guest/wedding-account/uuid/{wedding_uuid}/search-groups"
    flag = None

    for name in NAMES:
        payload = json.dumps({"guest_name": name}).encode()
        s_req = urllib.request.Request(
            search_url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
        )
        try:
            with urllib.request.urlopen(s_req) as s_resp:
                groups = json.loads(s_resp.read().decode())
        except Exception as e:
            continue

        for group in groups:
            group_uuid = group.get("uuid") or group.get("guest_group_uuid")
            if not group_uuid:
                continue

            # 3. Query events for this guest group
            event_url = f"{BASE_URL}/web-api/v2/publicwedding/rsvp/guest-group/uuid/{group_uuid}/wedding-account/uuid/{wedding_uuid}"
            e_req = urllib.request.Request(event_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(e_req) as e_resp:
                event_data = json.loads(e_resp.read().decode())

            # 4. Search for flag pattern in events
            raw_text = json.dumps(event_data)
            match = re.search(r"uiuctf\{[^}]+\}", raw_text)
            if match:
                flag = match.group(0)
                print(f"[+] Found Flag via guest '{name}': {flag}")
                return flag

    return flag

if __name__ == "__main__":
    solve()
