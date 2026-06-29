import pandas as pd
from config import PROCESSED, METADATA


def build_metadata():
    print("Building metadata...")
    anime = pd.read_parquet(PROCESSED / "anime.parquet")

    anime["text"] = (
        anime["Name"].fillna("")
        + " " + anime["Genres"].fillna("")
        + " " + anime["Studios"].fillna("")
        + " " + anime.get("Themes", pd.Series("", index=anime.index)).fillna("")
    )

    anime_metadata = anime[["MAL_ID", "Name", "Genres", "Studios"]].copy()
    if "Themes" in anime.columns:
        anime_metadata["Themes"] = anime["Themes"]

    anime_metadata.to_parquet(METADATA / "anime_metadata.parquet", index=False)

    anime[["MAL_ID", "text"]].to_parquet(METADATA / "anime_text.parquet", index=False)
    print(f"Saved metadata for {len(anime_metadata)} anime.")
