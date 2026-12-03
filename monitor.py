import requests
import re
import os
import unicodedata
from pathlib import Path
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup

URL = "https://soreosu.com/projects/saori-birthday"
STATE = Path("last_amount.txt")

response = requests.get(URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.content, "html.parser")
text = unicodedata.normalize(
    "NFKC", soup.get_text(" ", strip=True)
)

match = re.search(
    r"総支援額\s*\(\s*目標金額\s*:\s*¥\s*[\d,]+\s*\)\s*¥\s*([\d,]+)",
    text
)

if not match:
    raise RuntimeError("支援金額を取得できませんでした")

amount = int(match.group(1).replace(",", ""))
previous = int(STATE.read_text().strip()) if STATE.exists() else 1513000

print(f"前回: {previous:,}円")
print(f"今回: {amount:,}円")

if amount != previous:
    now = datetime.now(timezone(timedelta(hours=9)))
    message = (
        "濱越さおり生誕祭応援プロジェクト\n"
        f"前回: {previous:,}円\n"
        f"最新: {amount:,}円\n"
        f"増減: {amount-previous:+,}円\n"
        f"確認: {now:%Y/%m/%d %H:%M:%S}\n"
        f"{URL}"
    )

    topic = os.environ["NTFY_TOPIC"]

    result = requests.post(
        f"https://ntfy.sh/{topic}",
        json=None,
        data=message.encode("utf-8"),
        headers={
            "Title": "SOREOSU Update",
            "Priority": "high",
            "Click": URL
        },
        timeout=30
    )
    result.raise_for_status()
    print("通知送信完了")
else:
    print("金額変更なし・通知なし")

STATE.write_text(str(amount))
