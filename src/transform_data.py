import pandas as pd
from pathlib import Path
import json

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

PATH_JSON = Path(__file__).parent.parent / "data" / "ticketmaster_data.json"


def load_events(path: Path = PATH_JSON) -> list:
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    events = data.get("_embedded", {}).get("events", [])
    logging.info(f"{len(events)} evento(s) carregado(s)")
    return events


def parse_event(event: dict) -> dict:
    venue          = event.get("_embedded", {}).get("venues", [{}])[0]
    classification = event.get("classifications", [{}])[0]
    price_ranges   = event.get("priceRanges", [])
    location       = venue.get("location", {})

    # Melhor imagem 16:9 disponível
    images = event.get("images", [])
    image_url = next(
        (
            img["url"]
            for img in sorted(images, key=lambda i: i.get("width", 0), reverse=True)
            if img.get("ratio") == "16_9" and not img.get("fallback", True)
        ),
        images[0]["url"] if images else None,
    )

    return {
        # Identificação
        "id":            event.get("id"),
        "nome_evento":   event.get("name"),
        "status":        event.get("dates", {}).get("status", {}).get("code"),

        # Data e hora
        "data":          event.get("dates", {}).get("start", {}).get("localDate"),
        "hora_inicio":   event.get("dates", {}).get("start", {}).get("localTime"),
        "hora_fim":      event.get("dates", {}).get("end",   {}).get("localTime"),

        # Venue
        "venue_nome":    venue.get("name"),
        "venue_endereco":venue.get("address", {}).get("line1"),
        "venue_cidade":  venue.get("city",    {}).get("name"),
        "venue_lat":     location.get("latitude"),
        "venue_lng":     location.get("longitude"),

        # Classificação
        "segmento":      classification.get("segment",  {}).get("name"),
        "genero":        classification.get("genre",    {}).get("name"),

        # Preço
        "preco_min":     price_ranges[0].get("min")      if price_ranges else None,
        "preco_max":     price_ranges[0].get("max")      if price_ranges else None,
        "moeda":         price_ranges[0].get("currency") if price_ranges else None,

        # Mídia
        "imagem_url":    image_url,
        "url":           event.get("url"),
    }


def build_dataframe(events: list) -> pd.DataFrame:
    df = pd.DataFrame([parse_event(e) for e in events])

    # Tipagem
    df["data"]       = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
    df["hora_inicio"]= pd.to_timedelta(df["hora_inicio"], errors="coerce")
    df["hora_fim"]   = pd.to_timedelta(df["hora_fim"],    errors="coerce")
    df["venue_lat"]  = pd.to_numeric(df["venue_lat"],     errors="coerce")
    df["venue_lng"]  = pd.to_numeric(df["venue_lng"],     errors="coerce")
    df["preco_min"]  = pd.to_numeric(df["preco_min"],     errors="coerce")
    df["preco_max"]  = pd.to_numeric(df["preco_max"],     errors="coerce")

    antes = len(df)

    # Remove sem coordenadas (não dá para plotar no mapa)
    df = df[df["venue_lat"].notna() & df["venue_lng"].notna()].copy()

    # Remove cancelados e adiados
    df = df[~df["status"].isin(["canceled", "postponed"])].copy()

    logging.info(f"Removidos {antes - len(df)} eventos (sem coordenadas ou status inválido)")

    df = df.sort_values(["data", "hora_inicio"]).reset_index(drop=True)
    logging.info(f"DataFrame final: {len(df)} eventos em {df['data'].nunique()} dia(s)")
    return df


def data_transformation() -> pd.DataFrame:
    events = load_events()
    return build_dataframe(events)
