import re
from typing import Any, Iterable


def clean_text(value: Any) -> str:
    if value is None:
        return ""

    value = str(value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def build_umkm_text(kategori: str, nama: str, deskripsi: str) -> str:
    return clean_text(
        f"Kategori: {kategori}. "
        f"Nama usaha: {nama}. "
        f"Deskripsi: {deskripsi}"
    )


def build_event_text(kategori: str, nama_event: str, deskripsi: str) -> str:
    return clean_text(
        f"Kategori: {kategori}. "
        f"Nama event: {nama_event}. "
        f"Deskripsi: {deskripsi}"
    )


def preprocess_umkm(items: Iterable[Any]) -> list[dict]:
    rows = []

    for item in items:
        nama_asli = item.msme_name
        kategori_asli = item.category
        deskripsi_asli = item.description
        
        kategori = clean_text(kategori_asli)
        nama = clean_text(nama_asli)
        deskripsi = clean_text(deskripsi_asli)

        rows.append({
            "id": item.id,
            "nama_asli": nama_asli,
            "kategori_asli": kategori_asli,
            "deskripsi_asli": deskripsi_asli,
            "teks_model": build_umkm_text(
                kategori, nama, deskripsi
            ),
        })

    return rows


def preprocess_events(items: Iterable[Any]) -> list[dict]:
    rows = []

    for item in items:
 
        nama_asli = item.event_name
        kategori_asli = item.theme
        deskripsi_asli = item.description

        kategori = clean_text(kategori_asli)
        nama_event = clean_text(nama_asli)
        deskripsi = clean_text(deskripsi_asli)

        rows.append({
            "id": item.id,
            "nama_event_asli": nama_asli,
            "kategori_asli": kategori_asli,
            "deskripsi_asli": deskripsi_asli,
            "teks_model": build_event_text(
                kategori, nama_event, deskripsi
            ),
        })

    return rows