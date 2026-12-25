
import os
import requests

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


def test_update(slug, amount):
    response = requests.post(
        f"{API_URL}/api/update",
        headers=HEADERS,
        json={
            "slug": slug,
            "amount": amount,
            "dryRun": True
        },
        timeout=20
    )

    response.raise_for_status()
    return response.json()


def main():
    projects = get_projects()

    print(f"監視対象数: {len(projects)}件")

    for project in projects:
        slug = project["slug"]

        print(f"【{slug}】")

        previous = project.get("amount")

        if previous is None:
            amount = 100000
        else:
            amount = previous + 3000

        result = test_update(slug, amount)

        if not result.get("ok"):
            raise RuntimeError("API test failed")

        print("API連携成功")
        print(f"テスト金額: {amount:,}円")
        print("データベース書き込みなし")

    print("全プロジェクトのテスト完了")


if __name__ == "__main__":
    main()
