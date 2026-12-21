"""Akses data agregat dan filter tampilan. Tidak menjalankan Apriori ulang."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
UCI = "https://doi.org/10.24432/C5BW33"
BULAN = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des")
KOLOM_CARI = ["sku_A", "sku_B", "nama_A", "nama_B"]


@st.cache_data(show_spinner=False)
def _baca(path: Path, versi: int):
    # versi adalah waktu modifikasi file, agar cache ikut diperbarui jika CSV diganti.
    return pd.read_csv(path, dtype={"sku_A": "string", "sku_B": "string", "StockCode": "string"})


def baca(nama):
    path = ROOT / "data" / (nama + ".csv")
    return _baca(path, path.stat().st_mtime_ns)


def angka(n):
    return f"{n:,.0f}".replace(",", ".")


def desimal(n, persen=False):
    if pd.isna(n):
        return "—"
    return f"{n * (100 if persen else 1):.2f}".replace(".", ",") + ("%" if persen else "")


def persen(n):
    return desimal(n, True)


def tanggal(s):
    d = datetime.strptime(s, "%d-%m-%Y")
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"


def rentang(p):
    return f"{tanggal(p.mulai)} – {tanggal(p.akhir)}"


@dataclass(frozen=True)
class Filter:
    status: str = "Semua"
    cari: str = ""
    support: float = 0.0
    confidence: float = 0.0
    lift: float = 0.0

    @property
    def aktif(self):
        return sum(
            (
                self.status != "Semua",
                bool(self.cari.strip()),
                self.support > 0,
                self.confidence > 0,
                self.lift > 0,
            )
        )

    def terapkan(self, e):
        """Semantik versi awal. Nol menonaktifkan filter, termasuk untuk nilai kosong."""
        f = e
        if self.status != "Semua":
            f = f.loc[f.bertahan.eq(self.status == "Bertahan")]
        if self.cari.strip():
            cocok = (
                f[KOLOM_CARI]
                .apply(lambda s: s.str.contains(self.cari.strip(), case=False, regex=False, na=False))
                .any(axis=1)
            )
            f = f.loc[cocok]
        for col, minimum in [
            ("support_val", self.support / 100),
            ("conf_A_B_val", self.confidence / 100),
            ("conf_B_A_val", self.confidence / 100),
            ("lift_val", self.lift),
        ]:
            if minimum > 0:
                f = f.loc[f[col].ge(minimum)]
        return f


def ekspor(f):
    # Pertahankan urutan, kolom, satuan proporsi, dan enkode dari aplikasi awal.
    return f.to_csv(index=False).encode("utf-8-sig")
