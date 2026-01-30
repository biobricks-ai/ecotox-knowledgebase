import requests
import re
import os
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def download_file():
    base_url = "https://gaftp.epa.gov/ecotox/"
    response = requests.get(base_url)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch {base_url}")
    
    soup = BeautifulSoup(response.text, 'html.parser')
    links = soup.find_all('a')
    
    zip_files = []
    for link in links:
        href = link.get('href')
        if href and href.startswith('ecotox_ascii_') and href.endswith('.zip'):
            zip_files.append(href)
            
    if not zip_files:
        raise Exception("No zip files found")
    
    # Sort to get the latest. Format is ecotox_ascii_MM_DD_YYYY.zip
    # We can extract dates and sort.
    def parse_date(filename):
        # ecotox_ascii_12_11_2025.zip -> 12_11_2025
        match = re.search(r'(\d{2})_(\d{2})_(\d{4})', filename)
        if match:
            m, d, y = match.groups()
            return f"{y}-{m}-{d}"
        return ""

    zip_files.sort(key=parse_date)
    latest_file = zip_files[-1]
    
    print(f"Latest file identified: {latest_file}")
    
    download_url = urljoin(base_url, latest_file)
    output_path = os.path.join("download", "data.zip")
    
    print(f"Downloading {download_url} to {output_path}...")
    with requests.get(download_url, stream=True) as r:
        r.raise_for_status()
        with open(output_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    
    print("Download complete.")

if __name__ == "__main__":
    download_file()
