from duckduckgo_search import DDGS
from config.settings import MAX_WEB_PAGES


class WebSearch:
    def search(self,query: str) -> list[str]:
        urls = []
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=MAX_WEB_PAGES)
            for r in results:
                if "href" in r:
                    urls.append(r["href"])
        return urls