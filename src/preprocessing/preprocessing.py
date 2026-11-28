# from typing import Any, Iterable


# def clean_text(value: Any) -> str:
#     if value is None:
#         return ""
#     return str(value).strip()


# def build_umkm_text(kategori: str, nama: str, deskripsi: str) -> str:
#     return (
#         f"Kategori: {kategori}. "
#         f"Nama usaha: {nama}. "
#         f"Deskripsi: {deskripsi}"
#     ).strip()


# def build_event_text(kategori: str, nama_event: str, deskripsi: str) -> str:
#     return (
#         f"Kategori: {kategori}. "
#         f"Nama event: {nama_event}. "
#         f"Deskripsi: {deskripsi}"
#     ).strip()


# def preprocess_umkm(items: Iterable[Any]) -> list[dict]:
#     rows: list[dict] = []
#     for item in items:
#         kategori = clean_text(item.category)
#         nama = clean_text(item.msme_name)
#         deskripsi = clean_text(item.description)
#         rows.append({
#             "id": item.id,
#             "kategori": kategori,
#             "nama": nama,
#             "deskripsi": deskripsi,
#             "teks_model": build_umkm_text(kategori, nama, deskripsi),
#         })
#     return rows


# def preprocess_events(items: Iterable[Any]) -> list[dict]:
#     rows: list[dict] = []
#     for item in items:
#         kategori = clean_text(item.theme)
#         nama_event = clean_text(item.event_name)
#         deskripsi = clean_text(item.description)
#         rows.append({
#             "id": item.id,
#             "kategori": kategori,
#             "nama_event": nama_event,
#             "deskripsi": deskripsi,
#             "teks_model": build_event_text(kategori, nama_event, deskripsi),
#         })
#     return rows


import re
from typing import Any, Iterable


def clean_text(value: Any) -> str:
    if value is None:
        return ""

    text = str(value)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def build_umkm_text(kategori: str, nama: str, deskripsi: str) -> str:
    return (
        f"Kategori: {kategori}. "
        f"Nama usaha: {nama}. "
        f"Deskripsi: {deskripsi}"
    ).strip()


def build_event_text(kategori: str, nama_event: str, deskripsi: str) -> str:
    return (
        f"Kategori: {kategori}. "
        f"Nama event: {nama_event}. "
        f"Deskripsi: {deskripsi}"
    ).strip()


def preprocess_umkm(items: Iterable[Any]) -> list[dict]:
    rows = []

    for item in items:
        kategori = clean_text(item.category)
        nama = clean_text(item.msme_name)
        deskripsi = clean_text(item.description)

        rows.append({
            "id": item.id,
            "kategori": kategori,
            "nama": nama,
            "deskripsi": deskripsi,
            "teks_model": build_umkm_text(
                kategori, nama, deskripsi
            ),
        })

    return rows


def preprocess_events(items: Iterable[Any]) -> list[dict]:
    rows = []

    for item in items:
        kategori = clean_text(item.theme)
        nama_event = clean_text(item.event_name)
        deskripsi = clean_text(item.description)

        rows.append({
            "id": item.id,
            "kategori": kategori,
            "nama_event": nama_event,
            "deskripsi": deskripsi,
            "teks_model": build_event_text(
                kategori, nama_event, deskripsi
            ),
        })

    return rows
