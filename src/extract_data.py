import requests
import json
import time
from pathlib import Path
import os
from dotenv import load_dotenv

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# carrega o .env
BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR.parent / "config" / ".env"
load_dotenv(env_path)

API_KEY  = os.getenv("TICKETMASTER_API_KEY")
BASE_URL = "https://app.ticketmaster.com/discovery/v2/events.json"
OUTPUT   = Path(__file__).parent.parent / "data" / "ticketmaster_data.json"


def extract_ticketmaster_data() -> list[dict]:
    all_events = []
    page = 0

    while True:
        params = {
            "apikey":      API_KEY,
            "countryCode": "BR",
            "stateCode":   "SP",
            "sort":        "date,asc",
            "size":        50,
            "page":        page,
            "includeTBA":  "no",
            "includeTBD":  "no",
            "includeTest": "no",
        }

        response = requests.get(BASE_URL, params=params, timeout=15)

        if response.status_code == 429:
            logging.warning("Rate limit atingido. Aguardando 10s...")
            time.sleep(10)
            continue

        if response.status_code != 200:
            logging.error(f"Erro na página {page}: {response.status_code}")
            break

        data = response.json()
        events = data.get("_embedded", {}).get("events", [])

        if not events:
            break

        all_events.extend(events)

        page_info   = data.get("page", {})
        total_pages = page_info.get("totalPages", 1)
        logging.info(f"Página {page + 1}/{total_pages} — {len(events)} eventos | Total: {len(all_events)}")

        # Limite da API: size * page < 1000
        if page + 1 >= total_pages or page >= 18:
            break

        page += 1
        time.sleep(0.3)  # respeita rate limit de 5 req/s

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump({"_embedded": {"events": all_events}}, f, indent=4, ensure_ascii=False)

    logging.info(f"{len(all_events)} eventos salvos em {OUTPUT}")
    return all_events




