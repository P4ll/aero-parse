import requests
from bs4 import BeautifulSoup


URL = "https://www.ulk.aero/table.php?fact_time=asc"


def fetch_arrivals_html() -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/129.0 Safari/537.36"
        )
    }
    resp = requests.get(URL, headers=headers, timeout=15)
    resp.raise_for_status()
    return resp.text


def parse_arrivals(html: str) -> list[dict]:
    """
    Парсит таблицу прилёта из HTML.

    На странице https://www.ulk.aero/ табличка рейсов
    рендерится на отдельном урле вида
    https://www.ulk.aero/table.php?fact_time=asc
    (см. пример разбора в поисковой выдаче по сайту [ulk.aero](https://www.ulk.aero/)).
    """
    soup = BeautifulSoup(html, "html.parser")

    table = soup.find("table")
    if table is None:
        raise RuntimeError("Не удалось найти таблицу рейсов на странице")

    flights: list[dict] = []

    rows = table.find_all("tr")
    for row in rows[1:]:
        cols = row.find_all("td")
        if len(cols) < 6:
            continue

        if not cols[0].get_text(strip=True):
            continue

        flight = {
            "flight": cols[0].get_text(strip=True),
            "airline": cols[1].get_text(strip=True),
            "departure": cols[2].get_text(strip=True),
            "destination": cols[3].get_text(strip=True),
            "scheduled_time": cols[4].get_text(strip=True),
            "status": cols[5].get_text(strip=True),
        }

        if len(cols) > 6:
            flight["actual_time"] = cols[6].get_text(strip=True)

        flights.append(flight)

    return flights


def print_arrivals(flights: list[dict]) -> None:
    for f in flights:
        line = (
            f"{f.get('flight',''):<10} "
            f"{f.get('airline',''):<20} "
            f"{f.get('departure',''):<16} -> "
            f"{f.get('destination',''):<16} | "
            f"расписание: {f.get('scheduled_time',''):>8} | "
            f"статус: {f.get('status','')}"
        )
        if "actual_time" in f and f["actual_time"]:
            line += f" | факт: {f['actual_time']}"
        print(line)


def main() -> None:
    html = fetch_arrivals_html()
    flights = parse_arrivals(html)
    print_arrivals(flights)


if __name__ == "__main__":
    main()
