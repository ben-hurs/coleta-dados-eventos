import pandas as pd
from pathlib import Path
import json

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

path_name = Path(__file__).parent.parent / 'data' / 'tickemaster_data.json'

def create_dataframe(path_name:str) -> pd.DataFrame:
    logging.info("-> Criando DataFrame do arquivo JSON...")
    path = path_name

    if not path.exists():
        raise FileNotFoundError(f"Arquivoo não encontrado: {path}")
    
    with open(path) as f:
        data = json.load(f)

    events = data["_embedded"]["events"]

    df = pd.json_normalize(data)
    logging.info(f"\n DataFrame criado coom {len(df)} linha(s)")
    return df

def nomalize_ticketmaster_columns(df : pd.DataFrame) -> pd.DataFrame:
    logging.info("-> Normaliznado colunas...")

    df_clean = pd.DataFrame({
        "nome_evento": df["name"],
        "data": df["dates.start.lcalDate"],
        "hora": df["dates.start.localTime"],
        "categoria": df["classifications"].apply(lambda x: x[0]["segment"]["name"] if isinstance(x, list) else None),
        "genero": df["_embedded.venues"].apply(lambda x: x[0]["genre"]["name"] if isinstance(x,list) else None),
        "local": df["_embedded.venues"].apply(lambda x: x[0]["name"] if isinstance(x, list) else None ),
        "cidade": df["_embedded.venues"].apply(lambda x :x[0].get("name", {}) if isinstance(x, list) else None),
        "estado": df["_embeddedd.venues"].apply(lambda x: x[0]["state"]["stateCode"] if isinstance(x, list) else None),
        "imagem": df["images"].apply(lambda x: x[0]["url"] if isinstance(x, list) else None),
        "url": df["url"]
    })

    return df_clean