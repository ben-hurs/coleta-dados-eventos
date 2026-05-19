from src.extract_data import extract_ticketmaster_data
from src.load_data import load_ticketmaster_data 
from src.transform_data import data_transformation

import os
from pathlib import Path
from dotenv import load_dotenv

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

env_path  = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)

API_KEY = os.getenv('TICKETMASTER_API_KEY')

url = "https://app.ticketmaster.com/discovery/v2/events.json"
params = {
    "apikey": API_KEY,
    "countryCode": "BR",
    "stateCode": "SP",
}
table_name = 'eventos_br'

def pipeline():
    try:
        logging.info("ETAPA 1: EXTRACT")
        extract_ticketmaster_data()
        
        logging.info("ETAPA 2: TRANSFORM")
        df = data_transformation()

        logging.info("ETAPA 3: LOAD")
        load_ticketmaster_data(table_name, df)

        print("\n" + "="*60)
        print("Pipeline concluído com  sucesso!")
        print("="*60)

    except Exception as e:
        logging.error(f"x ERRO no Pipeline: {e}")
        import traceback
        traceback.print_exc()

pipeline()