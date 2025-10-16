import os
import time
import requests
import unicodedata
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from tqdm import tqdm

BASE_URL = "https://sistemas.anac.gov.br/dadosabertos/"
DEST_DIR = "dados_abertos_anac"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; DataMirrorBot/1.0; +https://sistemas.anac.gov.br)"
}

def create_local_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def normalize_name(name):
    """
    Replace spaces with underscores and remove accents.
    Example: 'Aeródromos Públicos' -> 'Aerodromos_Publicos'
    """
    name = unquote(name)
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")
    name = name.replace(" ", "_")
    return name

def get_links(url):
    """Return all file and folder links found on the page."""
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href in ("../", "#"):
            continue
        full_url = urljoin(url, href)
        links.append(full_url)
    return links

def download_file(url, dest):
    """Download file with progress bar."""
    resp = requests.get(url, stream=True, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    total = int(resp.headers.get("Content-Length", 0))
    with open(dest, "wb") as f, tqdm(
        total=total, unit="B", unit_scale=True, desc=os.path.basename(dest), ncols=100
    ) as pbar:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                pbar.update(len(chunk))

def mirror_site(url, base_dir):
    """Recursively crawl and mirror the directory structure."""
    print(f"\n🔍 Scanning: {url}")
    links = get_links(url)

    for link in links:
        parsed_path = urlparse(link).path.replace("/dadosabertos/", "")
        decoded_path = unquote(parsed_path)
        clean_path_parts = [
            normalize_name(part) for part in decoded_path.split("/") if part
        ]
        clean_path = os.path.join(base_dir, *clean_path_parts)

        if link.endswith("/"):  # folder
            create_local_dir(clean_path)
            mirror_site(link, base_dir)
        else:  # file
            if not os.path.exists(clean_path):
                print(f"⬇️  Downloading: {clean_path}")
                try:
                    download_file(link, clean_path)
                    time.sleep(0.5)
                except Exception as e:
                    print(f"⚠️ Error downloading {link}: {e}")

if __name__ == "__main__":
    print("=== ANAC Open Data Mirror (Clean Names) ===")
    create_local_dir(DEST_DIR)
    mirror_site(BASE_URL, DEST_DIR)
    print("\n✅ All downloads completed successfully.")
