import requests
import re
import os
import unicodedata
from pathlib import Path
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup

PROJECTS = [
    {
        "name": "濱越さおり生誕祭応援プロジェクト",
        "url": "https://soreosu.com/projects/saori-birthday",
        "state": "last_amount.txt"
    },
    {
        "name": "arie-birthday 生誕祭応援プロジェクト",
        "url": "https://soreosu.com/projects/arie-birthday",
        "state": "last_amount_arie.txt"
    }
]

def check_project(project):
    url = project["url"]
    state = Path(project["state"])
    name = project["name"]

    response = requests.get(url, timeout=20)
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
    print(f"【{name}】")

    if not state.exists():
        state.write_text(str(amount))
        print(f"初回基準額: {amount:,}円")
        return

    previous = int(state.read_text().strip())

    print(f"前回: {previous:,}円")
    print(f"今回: {amount:,}円")

    if amount != previous:
        now = datetime.now(timezone(timedelta(hours=9)))

        message = (
            f"{name}\n"
            f"前回: {previous:,}円\n"
            f"最新: {amount:,}円\n"
            f"増減: {amount-previous:+,}円\n"
            f"確認: {now:%Y/%m/%d %H:%M:%S}\n"
            f"{url}"
        )

        topic = os.environ["NTFY_TOPIC"]

        result = requests.post(
            f"https://ntfy.sh/{topic}",
            data=message.encode("utf-8"),
            headers={
                "Title": "SOREOSU Update",
                "Priority": "high",
                "Click": url
            },
            timeout=20
        )

        result.raise_for_status()
        print("通知送信完了")
    else:
        print("金額変更なし・通知なし")

    state.write_text(str(amount))

failed = False

for project in PROJECTS:
    try:
        check_project(project)
    except Exception as e:
        failed = True
        print(f"監視エラー: {project['name']} ({type(e).__name__})")

if failed:
    raise SystemExit(1)
