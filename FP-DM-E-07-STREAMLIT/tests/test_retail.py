"""Uji regresi paket E/07. Jalankan dari akar proyek dengan unittest discover."""

import csv
import io
import unittest
from hashlib import sha256
from pathlib import Path

import pandas as pd

from retail import ROOT, Filter, baca, desimal, ekspor, persen


class TestRetail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = baca("evaluasi_seluruh_kandidat")
        cls.example = baca("contoh_bundel_bab_iv")

    def test_berkas_asli(self):
        # Sidik berkas diambil dari tujuh CSV di ZIP sumber, sebelum perubahan UI.
        manifest = Path(__file__).with_name("data.sha256").read_text(encoding="utf8")
        files = {name: code for code, name in (s.split() for s in manifest.splitlines())}
        current = {
            file.name: sha256(file.read_bytes()).hexdigest() for file in (ROOT / "data").glob("*.csv")
        }
        self.assertEqual(current, files)

    def test_cakupan_eda(self):
        negara = baca("negara_global")
        self.assertEqual(len(negara), 38)
        self.assertEqual(negara.baris_mentah.sum(), 541909)
        self.assertEqual(negara.invoice_kandidat.sum(), 19773)
        self.assertEqual(negara.set_index("Country").loc["United Kingdom", "invoice_kandidat"], 17901)
        self.assertEqual(baca("bulanan_fokus").jumlah_invoice.sum(), 17901)
        self.assertEqual(baca("distribusi_keranjang_fokus").jumlah_invoice.sum(), 17901)
        self.assertEqual(len(baca("produk_menurut_invoice")), 3907)

    def test_periode_dan_metrik(self):
        d = baca("periode")
        self.assertEqual(d.faktur.tolist(), [12887, 5012])
        self.assertEqual(d.mulai.tolist(), ["01-12-2010", "02-10-2011"])
        self.assertEqual(d.akhir.tolist(), ["30-09-2011", "09-12-2011"])
        for p in self.pairs.to_dict("records"):
            for suffix, jumlah in (("latih", 12887), ("val", 5012)):
                a, b, ab = [p[f"faktur_{k}_{suffix}"] for k in ("A", "B", "AB")]
                for metric, num, den in [
                    ("support", ab, jumlah),
                    ("conf_A_B", ab, a),
                    ("conf_B_A", ab, b),
                    ("lift", jumlah * ab, a * b),
                ]:
                    v = p[f"{metric}_{suffix}"]
                    if not den:
                        self.assertTrue(pd.isna(v))
                    else:
                        self.assertAlmostEqual(v, num / den, places=10)

    def test_contoh_dan_label(self):
        self.assertEqual(
            self.example.tema.tolist(), ["Set teh Regency", "Jumbo bag dua motif", "Lunch bag dua motif"]
        )
        expected = self.pairs.set_index("peringkat_latih")
        for _, p in self.example.iterrows():
            other = expected.loc[p.peringkat_latih]
            pd.testing.assert_series_equal(p[other.index], other, check_names=False)
        self.assertEqual(persen(self.example.iloc[0].conf_A_B_val), "76,92%")
        self.assertEqual(desimal(self.example.iloc[0].lift_val), "19,67")
        self.assertEqual(desimal(float("nan")), "—")

    def test_status_tetap(self):
        e = self.pairs
        self.assertEqual(len(e), 229)
        self.assertEqual(e.peringkat_latih.nunique(), len(e))
        self.assertEqual(len({frozenset(x) for x in zip(e.sku_A, e.sku_B)}), 229)
        self.assertTrue(
            (
                e.support_latih.ge(0.01)
                & e.conf_A_B_latih.ge(0.3)
                & e.conf_B_A_latih.ge(0.3)
                & e.lift_latih.ge(2)
            ).all()
        )
        expected = Filter(status="Bertahan").terapkan(e)
        failed = Filter(status="Gugur").terapkan(e)
        self.assertEqual((len(expected), len(failed)), (137, 92))
        self.assertEqual(persen(len(expected) / len(e)), "59,83%")
        pd.testing.assert_frame_equal(Filter(support=1, confidence=30, lift=2).terapkan(e), expected)
        self.assertEqual(len(Filter(support=1).terapkan(e)), 150)
        self.assertEqual(len(Filter(lift=2).terapkan(e)), 226)
        self.assertEqual(len(Filter(status="Gugur", confidence=30, support=1, lift=2).terapkan(e)), 0)

    def test_pencarian(self):
        e = self.pairs
        p = Filter(status="Gugur", cari=" 85099c ").terapkan(e)
        self.assertEqual(len(p), 2)
        self.assertEqual(p.iloc[0].kriteria_belum_terpenuhi, "confidence A→B")
        self.assertEqual(persen(p.iloc[0].conf_A_B_val), "25,67%")
        self.assertEqual(
            Filter(cari="regency").terapkan(e).index.tolist(),
            Filter(cari="REGENCY").terapkan(e).index.tolist(),
        )
        self.assertTrue(Filter(cari="[").terapkan(e).empty)
        self.assertEqual(e.lift_val.isna().sum(), 3)
        self.assertTrue(Filter(cari="22502").terapkan(e).lift_val.isna().all())
        self.assertEqual(Filter().aktif, 0)
        self.assertEqual(Filter("Gugur", "A", 1, 30, 2).aktif, 5)

    def test_csv(self):
        e = self.pairs
        for opts in (Filter(), Filter("Gugur", "85099C"), Filter(support=1, confidence=30, lift=2)):
            f = opts.terapkan(e)
            raw = ekspor(f)
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
            rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
            self.assertEqual([int(r["peringkat_latih"]) for r in rows], f.peringkat_latih.tolist())
            self.assertEqual(list(rows[0]), e.columns.tolist())
            out = pd.read_csv(
                io.BytesIO(raw),
                dtype={"sku_A": "string", "sku_B": "string", "kriteria_belum_terpenuhi": object},
            )
            pd.testing.assert_frame_equal(out, f.reset_index(drop=True), check_exact=False, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
