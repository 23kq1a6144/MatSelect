"""Run:  python check_apis.py  - shows which external APIs are reachable."""
from services.errors import current_errors
from services.openalex_service import search_openalex
from services.crossref_service import crossref_lookup
from services.jarvis_service import search_jarvis
from services.gemini_service import ask_gemini

checks = {
    "OpenAlex": lambda: search_openalex("silicon carbide thermal conductivity", limit=1),
    "Crossref": lambda: crossref_lookup("10.1038/nature14539"),
    "NIST JARVIS": lambda: search_jarvis("SiC", limit=1),
    "Gemini": lambda: ask_gemini("Reply with exactly: OK"),
}

for name, call in checks.items():
    before = len(current_errors())
    result = call()
    new = current_errors()[before:]
    print(f"{name:12} {'OK' if result else 'FAILED'}  {' '.join(new)}")
