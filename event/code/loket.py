
import time
import pandas as pd

from urllib.parse import urlencode
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

BASE = "https://www.loket.com"
SEARCH = BASE + "/search"

DELAY = 2

# ID kategori lokal, bukan ID internal Loket.
KATEGORI = [
    "Anak & Keluarga",
    "Bisnis",
    "Desain, Foto, & Video",
    "Fashion & Kecantikan",
    "Film & Sinema",
    "Hobi & Kerajinan Tangan",
    "Game & E-sports",
    "Investasi & Saham",
    "Karir & Pengembangan Diri",
    "Keagamaan",
    "Kesehatan & Kebugaran",
    "Lingkungan Hidup",
    "Makanan & Minuman",
    "Marketing",
    "Musik",
    "Olahraga",
    "Otomotif",
    "Sains & Teknologi",
    "Seni & Budaya",
    "Sosial, Hukum & Politik",
    "Standup Comedy",
    "Pendidikan & Beasiswa",
    "Tech & Start-Up",
    "Wisata & Liburan",
    "Lainnya",
]


def get_event_links(page, kategori):
    """Mengambil URL event dari halaman pencarian."""

    params = {"d_s_n": "asc"}

    if kategori != "Semua Kategori":
        params["keyword"] = kategori

    url = SEARCH + "?" + urlencode(params)

    page.goto(
        url,
        wait_until="domcontentloaded",
        timeout=60000
    )

    page.wait_for_timeout(3000)

    # Scroll untuk memuat konten lazy-loaded.
    for _ in range(3):
        page.evaluate(
            "window.scrollTo(0, document.body.scrollHeight)"
        )
        page.wait_for_timeout(1000)

    links = page.locator(
        'a[href*="/event/"]'
    ).evaluate_all(
        "elements => elements.map(a => a.href)"
    )

    # Hilangkan URL duplikat dalam satu halaman pencarian.
    links = list(dict.fromkeys(
        link.split("?")[0].rstrip("/")
        for link in links
    ))

    return links


def get_event_detail(page, url):
    """Mengambil nama dan deskripsi event."""

    try:
        page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        page.wait_for_timeout(2000)

        soup = BeautifulSoup(
            page.content(),
            "html.parser"
        )

        # Nama event.
        h1 = soup.select_one("h1")

        nama_event = (
            h1.get_text(" ", strip=True)
            if h1 else ""
        )

        # Deskripsi event.
        deskripsi = ""

        selectors = [
            "section#description .prose-content",
            "section#description",
            "#description .prose-content",
            "#description",
            ".prose-content"
        ]

        for selector in selectors:
            element = soup.select_one(selector)

            if element:
                deskripsi = element.get_text(
                    " ",
                    strip=True
                )

                if deskripsi:
                    break

        return nama_event, deskripsi

    except Exception as e:
        print(f"Error detail {url}: {e}")
        return "", ""


def main():

    rows = []

    # Cache hasil scraping detail event.
    cache = {}

    # Validasi URL event agar tidak tersimpan berulang.
    seen_urls = set()

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=True
        )

        page = browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
            )
        )

        for kategori_id, kategori in enumerate(
            KATEGORI,
            start=1
        ):

            try:
                links = get_event_links(
                    page,
                    kategori
                )

                jumlah_baru = 0
                jumlah_duplikat = 0

                for url in links:

                    # Lewati event yang sudah pernah ditemukan.
                    if url in seen_urls:
                        jumlah_duplikat += 1
                        continue

                    # Tandai URL sebagai sudah diproses.
                    seen_urls.add(url)

                    # Scraping detail event.
                    if url not in cache:

                        cache[url] = get_event_detail(
                            page,
                            url
                        )

                        time.sleep(DELAY)

                    nama_event, deskripsi = cache[url]

                    rows.append({
                        "kategori_id": kategori_id,
                        "kategori": kategori,
                        "nama_event": nama_event,
                        "deskripsi": deskripsi,
                    })

                    jumlah_baru += 1

                print(
                    f"{kategori_id}. {kategori} | "
                    f"Ditemukan: {len(links)} | "
                    f"Event baru: {jumlah_baru} | "
                    f"Duplikat: {jumlah_duplikat}"
                )

            except Exception as e:
                print(
                    f"Error kategori {kategori}: {e}"
                )

        browser.close()

    # Simpan hasil ke CSV.
    df = pd.DataFrame(
        rows,
        columns=[
            "kategori_id",
            "kategori",
            "nama_event",
            "deskripsi"
        ]
    )

    df.to_csv(
        "event_loket.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\n========== HASIL SCRAPING ==========")
    print(f"Total event unik : {len(seen_urls)}")
    print(f"Total baris CSV  : {len(df)}")
    print("File tersimpan   : event_loket.csv")


if __name__ == "__main__":
    main()
