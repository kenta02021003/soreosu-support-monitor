import requests
import re
import unicodedata
from bs4 import BeautifulSoup

URL = "https://soreosu.com/projects/saori-birthday"

response = requests.get(URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.content, "html.parser")
text = soup.get_text(" ", strip=True)
text = unicodedata.normalize("NFKC", text)

match = re.search(
    r"総支援額\s*\(\s*目標金額\s*:\s*¥\s*[\d,]+\s*\)\s*¥\s*([\d,]+)",
    text
)

if not match:
    print(text[:10000])
    raise RuntimeError("支援金額を取得できませんでした")

amount = int(match.group(1).replace(",", ""))
print(f"総支援額: {amount:,}円")
