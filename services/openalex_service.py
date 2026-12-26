from services.errors import report
import requests
from config import get_secret

BASE_URL = "https://api.openalex.org/works"

def reconstruct_abstract(inverted_index):
    if not inverted_index:
        return None
    words = []
    for word, positions in inverted_index.items():
        for position in positions:
            words.append((position, word))
    words.sort(key=lambda item: item[0])
    return " ".join(word for _, word in words)

def search_openalex(topic, limit=10):
    params = {"search": topic, "per_page": limit}
    api_key = get_secret("OPENALEX_API_KEY")
    if api_key:
        params["api_key"] = api_key
    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        if api_key and response.status_code in (401, 403):
            report("OpenAlex", f"Credential rejected (HTTP {response.status_code}); retried without it")
            params.pop("api_key")
            response = requests.get(BASE_URL, params=params, timeout=30)
        if response.status_code == 429:
            report("OpenAlex", "Rate limit exceeded (HTTP 429)")
            return []
        response.raise_for_status()
        papers = []
        for paper in response.json().get("results", []):
            doi = paper.get("doi")
            papers.append({
                "title": paper.get("title"),
                "authors": [a.get("author", {}).get("display_name") for a in paper.get("authorships", [])],
                "year": paper.get("publication_year"),
                "doi": doi,
                "abstract": reconstruct_abstract(paper.get("abstract_inverted_index")),
                "openalex_id": paper.get("id"),
                "is_open_access": paper.get("open_access", {}).get("is_oa"),
                "source_url": doi or paper.get("id"),
                "fulltext_available": paper.get("has_fulltext")
            })
        return papers
    except requests.RequestException as exc:
        report("OpenAlex", exc)
        return []
