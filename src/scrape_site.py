import requests
from pathlib import Path
from bs4 import BeautifulSoup
from markitdown import MarkItDown
import tempfile

URL = "https://my.clevelandclinic.org/health/diseases/22497-pterygium-surfers-eye"

SECTIONS = {
    "overview": "Overview",
    "symptoms-causes": "Symptoms and Causes",
    "diagnosis-tests": "Diagnosis and Tests",
    "management-treatment": "Management and Treatment",
    "outlook-prognosis": "Outlook / Prognosis",
    "prevention": "Prevention",
}

SECTION_TAG = "h2"
def get_page(url: str) -> BeautifulSoup:
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    for t in soup.select(
        "nav, header, footer, script, style, figure, figcaption, "
        ".ad-reset, .ad-policy, [data-identity='billboard-ad'], [data-identity='native-ad-slot']"
    ):
        t.decompose()

    return soup


def get_sections(soup: BeautifulSoup, section_tag: str = SECTION_TAG) -> dict[str, str]:

    out: dict[str, str] = {}
    headings = soup.find_all(section_tag)

    for fname, title in SECTIONS.items():
        parts: list[str] = []

        # Find the heading with matching text
        for h in headings:
            if h.get_text(strip=True) == title:
                parts.append(str(h))
                # Collect siblings until the next same-level heading
                for sib in h.find_next_siblings():
                    if sib.name == section_tag:
                        break
                    parts.append(str(sib))
                break

        out[fname] = "\n".join(parts) if parts else ""

    return out


def clean_text(text: str) -> str:
    skip_phrases = ("Advertisement", "Cleveland Clinic is a non-profit", "Policy")

    kept = []
    for line in text.splitlines():
        if any(p in line for p in skip_phrases):
            continue
        kept.append(line)

    s = "\n".join(kept)

    s = (
        s.replace("“", '"').replace("”", '"')
         .replace("‘", "'").replace("’", "'")
         .replace("–", "-").replace("—", "-")
         .replace("ŌĆ£", '"').replace("ŌĆØ", '"').replace("ŌĆÖ", "'")
         .replace("Ā", " ")
    )

    while "\n\n\n" in s:
        s = s.replace("\n\n\n", "\n\n")

    return s.strip()

if __name__ == "__main__":
    data_dir = Path(__file__).parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    print(f"Fetching: {URL}")
    soup = get_page(URL)

    html_sections = get_sections(soup, section_tag=SECTION_TAG)
    md = MarkItDown()

    for fname, html in html_sections.items():
        if not html.strip():
            print(f"[No content] {SECTIONS[fname]}")
            continue

        with tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8") as tmp:
            tmp.write(html)
            tmp_path = tmp.name

        md_text = md.convert(tmp_path).text_content
        md_text = clean_text(md_text)

        out_path = data_dir / f"{fname}.md"
        out_path.write_text(md_text, encoding="utf-8")
        print(f"Saved: {out_path}")


