import requests
import re
from bs4 import BeautifulSoup

URL = "https://soreosu.com/projects/saori-birthday"

response = requests.get(URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")
text = soup.get_text(" ", strip=True)

match = re.search(
    r"(?:総支援額|支援総額|現在の支援額|集まった金額)\s*[:：]?\s*([0-9,]+)\s*円",
    text
)

if not match:
    raise RuntimeError("支援金額を取得できませんでした")

amount = int(match.group(1).replace(",", ""))
print(f"総支援額: {amount:,}円")
