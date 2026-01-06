import requests
import trafilatura
from bs4 import BeautifulSoup


class WebLoader:
    def load(self, urls: list[str]) -> list[str]:
        documents = []

        for url in urls:
            try:
                # --------- 1️⃣ Try trafilatura (BEST) ----------
                downloaded = trafilatura.fetch_url(url)
                text = None

                if downloaded:
                    text = trafilatura.extract(
                        downloaded,
                        include_comments=False,
                        include_tables=False,
                        favor_recall=True
                    )

                # --------- 2️⃣ Fallback to BeautifulSoup ----------
                if not text or len(text) < 300:
                    response = requests.get(
                        url,
                        timeout=10,
                        headers={"User-Agent": "Mozilla/5.0"}
                    )

                    soup = BeautifulSoup(response.text, "html.parser")

                    # remove junk
                    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
                        tag.decompose()

                    text = soup.get_text(separator=" ", strip=True)

                # --------- 3️⃣ Final quality filter ----------
                if text and len(text) > 300:
                    documents.append(text)

            except Exception:
                continue

        return documents
