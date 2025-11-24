import requests
import pandas as pd
from tqdm import tqdm
import os
from PIL import Image
from io import BytesIO

# ============================
#  CURATED OBJECT IDs
# ============================

# African traditional sculpture (already verified open-access)
AFRICAN_SCULPTURE_IDS = [
    307460, 312471, 313460, 309736, 316315,
    501825, 313473, 502116, 502115, 502114,
    318566, 318567, 314285, 315813, 503650
]

# Modern African paintings (open access, modern African modernists)
AFRICAN_MODERN_PAINTING_IDS = [
    207867, 207868, 247690, 252297, 255827, 203965
]

# European paintings (original curated set)
EUROPEAN_PAINTING_IDS = [
    436737, 437430, 437853, 436121, 437869,
    436535, 436451, 436840, 436839, 435886,
    436105, 337496, 436106, 436839, 436528
]

# European sculpture (verified open access)
EUROPEAN_SCULPTURE_IDS = [
    2039, 2040, 2042, 2043,
    2098, 247228, 247229, 249228
]

# Final combined curated lists
CURATED_AFRICAN_IDS = AFRICAN_SCULPTURE_IDS + AFRICAN_MODERN_PAINTING_IDS
CURATED_EUROPEAN_IDS = EUROPEAN_PAINTING_IDS + EUROPEAN_SCULPTURE_IDS

# ============================
#  PROJECT ROOT DIR
# ============================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ============================
#  HELPERS
# ============================

def fetch_object_data(object_id):
    url = f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{object_id}"
    try:
        resp = requests.get(url, timeout=10)
        return resp.json()
    except:
        return None


def download_image(url, path):
    try:
        img_data = requests.get(url, timeout=10).content
        img = Image.open(BytesIO(img_data)).convert("RGB")
        img.save(path)
        return True
    except:
        return False


def collect_curated(ids, group_name, folder_name, prefix):
    records = []

    folder_path = os.path.join(ROOT, folder_name)
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

    for i, oid in enumerate(tqdm(ids, desc=f"Collecting {group_name}")):

        data = fetch_object_data(oid)
        if data is None:
            continue

        img_url = data.get("primaryImageSmall")
        if not img_url:
            continue

        filename = f"{prefix}{i+1}.jpg"
        save_path = os.path.join(folder_path, filename)

        if not download_image(img_url, save_path):
            continue

        records.append({
            "id": f"{prefix}{i+1}",
            "filename": filename,
            "group": group_name,
            "title": data.get("title", "Unknown Title"),
            "description":
                data.get("creditLine")
                or data.get("culture")
                or data.get("artistDisplayBio")
                or "No description available."
        })

    return records


# ============================
#  MAIN
# ============================

def main():
    african_records = collect_curated(
        CURATED_AFRICAN_IDS, "African", "images_african", "af"
    )

    european_records = collect_curated(
        CURATED_EUROPEAN_IDS, "European", "images_european", "eu"
    )

    all_rows = african_records + european_records
    df = pd.DataFrame(all_rows)

    csv_path = os.path.join(ROOT, "data", "art.csv")
    df.to_csv(csv_path, index=False)

    print("\nDataset created at:", csv_path)
    print("African artworks downloaded:", len(african_records))
    print("European artworks downloaded:", len(european_records))
    print("Total artworks:", len(all_rows))


if __name__ == "__main__":
    main()
