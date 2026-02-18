import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse


def jpgFetch(url, modifier="", base_folder="images"):
    try:
        response = requests.get(url)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")

        domain = urlparse(url).netloc.replace("www.", "")
        folder = os.path.join(base_folder, domain, modifier)

        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"Created folder: {folder}")

        # -------- SAVE TEXT --------
        text_content = soup.get_text(separator="\n", strip=True)

        with open(os.path.join(folder, "transcript.txt"), "w", encoding="utf-8") as f:
            f.write(text_content)

        print("Saved page text.")

        # -------- DOWNLOAD IMAGES --------
        img_tags = soup.find_all("img")

        for img in img_tags:
            parent = img.find_parent("a")

            if not parent:
                continue

            img_url = parent.get("href")
            if not img_url:
                continue

            absolute_url = urljoin(url, img_url)

            try:
                img_response = requests.get(absolute_url)
                img_response.raise_for_status()

                img_name = os.path.basename(urlparse(absolute_url).path)

                if not img_name:
                    continue

                with open(os.path.join(folder, img_name), "wb") as f:
                    f.write(img_response.content)

                print(f"Downloaded: {img_name}")

            except requests.exceptions.RequestException as e:
                print(f"Download error {absolute_url}: {e}")

    except requests.exceptions.RequestException as e:
        print(f"Error accessing page {url}: {e}")


def interface():
    url = input("Please enter desired url: ")
    modChoice = input("Folder Name Modifier? y/N: ")

    modifier = ""
    if modChoice.lower() == "y":
        modifier = input("Enter Modifier: ")

    print("Fetching images and text...")
    jpgFetch(url, modifier)


if __name__ == "__main__":
    interface()
