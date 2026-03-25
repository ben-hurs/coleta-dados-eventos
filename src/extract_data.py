import requests
import json
from pathlib import Path
import os
from dotenv import load_dotenv

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# carrega o .env
load_dotenv()

API_KEY = os.getenv("TICKETMASTER_API_KEY")


def extract_ticketmaster_data(url: str, params: dict) -> list:
    response = requests.get(url, params=params)

    if response.status_code != 200:
        logging.error(f"Erro na requisição: {response.status_code}")
        return []

    data = response.json()

    if not data:
        logging.warning("Nenhum dado retornado")
        return []

    output_path = 'data/ticketmaster_data.json'
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    logging.info(f"Arquivo salvo em {output_path}")
    return data



