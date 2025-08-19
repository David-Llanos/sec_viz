import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse
import time

def download_file(url, filename):
    """Download a file from URL"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    try:
        response = requests.get(url, stream=True, headers=headers)
        response.raise_for_status()
        
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Downloaded: {filename}")
        return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False

def get_all_links(base_url):
    """Get all links from the page and subpages"""
    links = set()
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    try:
        response = requests.get(base_url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all links
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            links.add(full_url)
            
    except Exception as e:
        print(f"Error fetching {base_url}: {e}")
    
    return links

def main():
    base_url = "https://www.sec.gov/data-research/statistics-data-visualizations"
    download_dir = "sec_downloads"
    
    # Create download directory
    os.makedirs(download_dir, exist_ok=True)
    
    # File extensions to download
    target_extensions = ['.csv', '.xlsx', '.pdf']
    
    print("Fetching all links from SEC data visualization pages...")
    
    # Get links from main page
    all_links = get_all_links(base_url)
    
    # Also check the data visualization gallery
    gallery_url = base_url + "/data-visualization-gallery"
    all_links.update(get_all_links(gallery_url))
    
    print(f"Found {len(all_links)} total links")
    
    downloaded_files = []
    
    for link in all_links:
        # Check if link points to a file with target extension
        parsed_url = urlparse(link)
        path = parsed_url.path.lower()
        
        if any(path.endswith(ext) for ext in target_extensions):
            filename = os.path.basename(parsed_url.path)
            if not filename:
                continue
                
            filepath = os.path.join(download_dir, filename)
            
            # Skip if already downloaded
            if os.path.exists(filepath):
                print(f"Already exists: {filename}")
                continue
            
            print(f"Downloading: {link}")
            if download_file(link, filepath):
                downloaded_files.append(filename)
            
            # Be respectful to the server
            time.sleep(1)
    
    print(f"\nDownload complete!")
    print(f"Downloaded {len(downloaded_files)} files:")
    for file in downloaded_files:
        print(f"  - {file}")

if __name__ == "__main__":
    main()