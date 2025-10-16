import os
import requests
import unicodedata
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "https://sistemas.anac.gov.br/dadosabertos/"
DEST_DIR = "datasets"  # directory to save all CSV files
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; DataMirrorBot/1.0; +https://sistemas.anac.gov.br)"
}
MAX_WORKERS = 100

def create_dir(path):
    """Create directory if it doesn't exist."""
    if not os.path.exists(path):
        os.makedirs(path)

def normalize_filename(name):
    """Remove accents and replace spaces with underscores."""
    name = unquote(name)
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")
    name = name.replace(" ", "_")
    return name

def get_links(url):
    """Return all links (files and folders) from a webpage."""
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

def download_csv(url):
    """Download CSV file to DEST_DIR."""
    if not url.lower().endswith(".csv"):
        return

    filename = normalize_filename(os.path.basename(urlparse(url).path))
    dest_path = os.path.join(DEST_DIR, filename)

    if os.path.exists(dest_path):
        return

    try:
        resp = requests.get(url, stream=True, headers=HEADERS, timeout=60)
        resp.raise_for_status()
        total = int(resp.headers.get("Content-Length", 0))
        with open(dest_path, "wb") as f, tqdm(
            total=total, unit="B", unit_scale=True, desc=filename, ncols=100
        ) as pbar:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))
        print(f"✅ Downloaded: {dest_path}")
    except Exception as e:
        print(f"⚠️ Error downloading {url}: {e}")

def crawl_and_download(url, executor):
    """Recursively crawl site and submit CSV downloads immediately."""
    try:
        links = get_links(url)
    except Exception as e:
        print(f"⚠️ Error scanning {url}: {e}")
        return

    for link in links:
        if link.endswith("/"):  # folder
            crawl_and_download(link, executor)
        elif link.lower().endswith(".csv"):  # file
            executor.submit(download_csv, link)  # submit download immediately

if __name__ == "__main__":
    print("=== ANAC Open Data CSV Downloader (Immediate Download) ===")
    create_dir(DEST_DIR)

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        crawl_and_download(BASE_URL, executor)

    print("\n✅ All CSV downloads submitted (downloads may still be in progress).")