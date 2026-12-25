
import os
import re
import unicodedata
import requests
from bs4 import BeautifulSoup

API_URL = "https://soreosu-watch.kentaxiaolin361.workers.dev"
API_KEY = os.environ["MONITOR_API_KEY"]

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}


def get_projects():
    response = requests.get(
        f"{API_URL}/api/projects",
        headers=HEADERS,
        timeout=20
    )
    response.raise_for_status()
    return response.json()["projects"]


def get_amount(slug):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", slug):
        raise ValueError("Invalid project slug")

    url = f"https://soreosu.com/projects/{slug}"

    response = requests.get(url, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(
        response.content, "html.parser"
    )

    text = unicodedata.normalize(
        "NFKC", soup.get_text(" ", strip=True)
    )

    match = re.search(
        r"総支援額\s*\(\s*目標金額\s*:\s*¥\s*[\d,]+\s*\)\s*¥\s*([\d,]+)",
        text
    )

    if not match:
        raise RuntimeError("支援金額を取得できませんでした")

    return int(match.group(1).replace(",", ""))


def update_project(slug, amount):
    response = requests.post(
        f"{API_URL}/api/update",
        headers=HEADERS,
        json={
            "slug": slug,
            "amount": amount,
            "dryRun": False
        },
        timeout=20
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError("API update failed")

    return result


def main():
    projects = get_projects()
    failed = False

    print(f"監視対象数: {len(projects)}件")

    for project in projects:
        slug = project["slug"]
        print(f"【{slug}】")

        try:
            amount = get_amount(slug)
            print(f"総支援額: {amount:,}円")

            result = update_project(slug, amount)

            print("データベース更新成功")
            print(f"増減額: {result.get('delta', 0):+,}円")
            print(f"カウント対象: {result.get('counted', False)}")

        except Exception as e:
            failed = True
            print(f"監視エラー: {type(e).__name__}: {e}")

    if failed:
        raise SystemExit(1)

    print("全プロジェクトの確認完了")


if __name__ == "__main__":
    main()
