import csv
import time
import requests
from bs4 import BeautifulSoup

BASE = "https://www.waralabaku.com/kategori_franchise.php"
HEADERS = {"User-Agent": "Mozilla/5.0 (penelitian skripsi; kontak@email.com)"}

KATEGORI = {
    1: "Otomotif",
    2: "Bisnis Jasa",
    3: "Furniture, Konstruksi, Properti",
    4: "Pendidikan, Kursus, Pelatihan",
    5: "Hiburan & Hobi",
    6: "Penginapan & Agen Travel",
    7: "Komputer & Teknologi",
    8: "Makanan & Minuman",
    9: "Laundry & Jasa Kebersihan",
    10: "Kesehatan & Kecantikan",
    11: "Anak & Balita",
    12: "Retail & Minimarket",
    13: "Lainnya",  # cek id aslinya di browser
}


def scrape_kategori(cid, nama_kat, max_page=100):
    hasil = []
    seen = set()

    for page in range(1, max_page + 1):
        params = {"k": nama_kat, "cid": cid, "page": page}  # cek nama param halaman di situs
        res = requests.get(BASE, params=params, headers=HEADERS, timeout=15)
        res.encoding = res.apparent_encoding  # jaga karakter Indonesia tetap benar
        soup = BeautifulSoup(res.text, "html.parser")

        titles = soup.select("td.direktori_title")
        if not titles:
            break  # sudah tidak ada data

        baru = 0
        for t in titles:
            a = t.find("a")
            nama = a.get_text(strip=True) if a else t.get_text(strip=True)
            if nama in seen:
                continue
            seen.add(nama)
            baru += 1

            # deskripsi ada di baris <tr> setelah judul
            baris_ket = t.find_parent("tr").find_next_sibling("tr")
            ket = baris_ket.select_one("td.direktori_keterangan") if baris_ket else None
            deskripsi = ket.get_text(" ", strip=True) if ket else ""

            hasil.append({
                "kategori_id": cid,
                "kategori": nama_kat,
                "nama": nama,
                "deskripsi": deskripsi,
            })

        if baru == 0:
            break  # halaman berulang, kemungkinan param page tidak dikenali

        time.sleep(2)  # jeda supaya tidak membebani server

    return hasil


if __name__ == "__main__":
    semua = []
    for cid, nama_kat in KATEGORI.items():
        print(f"Scraping {cid} - {nama_kat}")
        semua += scrape_kategori(cid, nama_kat)

    with open("waralaba_waralabaku.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["kategori_id", "kategori", "nama", "deskripsi"])
        writer.writeheader()
        writer.writerows(semua)

    print(f"Total data: {len(semua)}")