"""Automated tests for freelancer-invoice-cli-lite (stdlib only)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import invoice_cli_lite as cli


class TestInvoiceCliLite(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.sample = ROOT / "sample_invoice.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_01_decimal_totals(self) -> None:
        raw = cli.load_single_invoice(self.sample)
        calc = cli.calculate_totals(raw)
        self.assertEqual(calc["subtotal"], Decimal("3240.00"))
        self.assertEqual(calc["discount"], Decimal("100.00"))
        self.assertEqual(calc["tax_amount"], Decimal("0.00"))
        self.assertEqual(calc["grand_total"], Decimal("3140.00"))

    def test_02_html_and_md_outputs_zero_external_cdn(self) -> None:
        html_out = self.tmp_path / "inv.html"
        md_out = self.tmp_path / "inv.md"
        r1 = subprocess.run(
            [sys.executable, str(ROOT / "invoice_cli_lite.py"), "--input", str(self.sample), "--out", str(html_out), "--format", "html"],
            capture_output=True, text=True,
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)
        h = html_out.read_text(encoding="utf-8")
        self.assertIn("INV-2026-101", h)
        self.assertIn("USDT (TRC20)", h)
        self.assertNotIn("http://", h.lower())
        self.assertNotIn("https://", h.lower())

        r2 = subprocess.run(
            [sys.executable, str(ROOT / "invoice_cli_lite.py"), "--input", str(self.sample), "--out", str(md_out), "--format", "md"],
            capture_output=True, text=True,
        )
        self.assertEqual(r2.returncode, 0, r2.stderr)
        m = md_out.read_text(encoding="utf-8")
        self.assertIn("# INVOICE INV-2026-101", m)
        self.assertIn("$3,140.00 USD", m)

    def test_03_csv_input_and_json_flag(self) -> None:
        csv_path = self.tmp_path / "quick.csv"
        csv_path.write_text(
            "invoice_id,issue_date,due_date,currency,sender_name,client_name,description,qty,unit_price,discount,tax_rate_pct\n"
            "INV-CSV-9,2026-12-20,2027-01-03,EUR,Studio A,Client B,Consulting,10,100.00,50,10\n",
            encoding="utf-8",
        )
        res = subprocess.run(
            [sys.executable, str(ROOT / "invoice_cli_lite.py"), "--input", str(csv_path), "--json"],
            capture_output=True, text=True,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["subtotal"], "1000.00")
        self.assertEqual(data["discount"], "50.00")
        self.assertEqual(data["tax_amount"], "95.00")
        self.assertEqual(data["grand_total"], "1045.00")


if __name__ == "__main__":
    unittest.main(verbosity=2)
