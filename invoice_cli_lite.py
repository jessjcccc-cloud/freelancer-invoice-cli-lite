#!/usr/bin/env python3
"""freelancer-invoice-cli-lite — Zero-dependency Python CLI invoice generator (MIT)."""

from __future__ import annotations

import argparse
import csv
import html
import json
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional

CENT = Decimal("0.01")
ZERO = Decimal("0")
HUNDRED = Decimal("100")


def dec(val: Any, fallback: Decimal = ZERO) -> Decimal:
    if val is None:
        return fallback
    s = str(val).strip().replace(",", "").replace("$", "")
    if not s:
        return fallback
    try:
        return Decimal(s)
    except InvalidOperation:
        raise ValueError(f"Invalid number: {val!r}")


def r2(val: Decimal) -> Decimal:
    return val.quantize(CENT, rounding=ROUND_HALF_UP)


def fmt_amt(val: Decimal, currency: str) -> str:
    cur = currency.upper()
    sym = {"USD": "$", "EUR": "€", "GBP": "£"}.get(cur, "")
    if sym:
        return f"{sym}{r2(val):,.2f} {cur}"
    return f"{r2(val):,.2f} {cur}"


def load_single_invoice(path: Path) -> Dict[str, Any]:
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8"))

    # Simple CSV format: description,qty,unit_price plus optional metadata in first row
    items: List[Dict[str, str]] = []
    meta: Dict[str, Any] = {
        "invoice_id": path.stem.upper(),
        "issue_date": "",
        "due_date": "",
        "currency": "USD",
        "sender": {"name": "Freelance Studio", "email": "", "address": ""},
        "client": {"name": "Client", "email": "", "address": ""},
        "discount": "0",
        "tax_rate_pct": "0",
        "payment": {"fiat": "", "crypto": ""},
        "notes": "",
    }
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f)):
            if idx == 0:
                for k in ("invoice_id", "issue_date", "due_date", "currency", "discount", "tax_rate_pct", "notes"):
                    if row.get(k):
                        meta[k] = row[k].strip()
                if row.get("sender_name"):
                    meta["sender"]["name"] = row["sender_name"].strip()
                if row.get("client_name"):
                    meta["client"]["name"] = row["client_name"].strip()
                if row.get("fiat_payment"):
                    meta["payment"]["fiat"] = row["fiat_payment"].strip()
                if row.get("crypto_payment"):
                    meta["payment"]["crypto"] = row["crypto_payment"].strip()
            desc = (row.get("description") or "").strip()
            if desc:
                items.append({
                    "description": desc,
                    "qty": (row.get("qty") or "1").strip(),
                    "unit_price": (row.get("unit_price") or row.get("rate") or "0").strip(),
                })
    meta["items"] = items
    return meta


def calculate_totals(inv: Dict[str, Any]) -> Dict[str, Any]:
    computed_items = []
    subtotal = ZERO
    for it in inv.get("items", []):
        qty = dec(it.get("qty", 1))
        unit_price = dec(it.get("unit_price", it.get("rate", 0)))
        line_total = r2(qty * unit_price)
        subtotal = r2(subtotal + line_total)
        computed_items.append({
            "description": str(it.get("description", "")).strip(),
            "qty": qty,
            "unit_price": unit_price,
            "amount": line_total,
        })
    discount = r2(dec(inv.get("discount", 0)))
    tax_rate = dec(inv.get("tax_rate_pct", 0))
    taxable = r2(max(ZERO, subtotal - discount))
    tax_amount = r2(taxable * tax_rate / HUNDRED)
    grand_total = r2(taxable + tax_amount)
    return {
        "invoice_id": str(inv.get("invoice_id", "INV-001")),
        "issue_date": str(inv.get("issue_date", "")),
        "due_date": str(inv.get("due_date", "")),
        "currency": str(inv.get("currency", "USD")).upper(),
        "sender": inv.get("sender", {}),
        "client": inv.get("client", {}),
        "payment": inv.get("payment", {}),
        "notes": str(inv.get("notes", "")),
        "items": computed_items,
        "subtotal": subtotal,
        "discount": discount,
        "tax_rate_pct": tax_rate,
        "tax_amount": tax_amount,
        "grand_total": grand_total,
    }


def render_markdown(calc: Dict[str, Any]) -> str:
    cur = calc["currency"]
    lines = [
        f"# INVOICE {calc['invoice_id']}",
        "",
        f"**From:** {calc['sender'].get('name', '')} ({calc['sender'].get('email', '')})  ",
        f"**Bill To:** {calc['client'].get('name', '')} ({calc['client'].get('email', '')})  ",
        f"**Issue Date:** {calc['issue_date']} | **Due Date:** {calc['due_date']} | **Currency:** {cur}",
        "",
        "| Description | Qty | Unit Price | Amount |",
        "|---|---:|---:|---:|",
    ]
    for it in calc["items"]:
        lines.append(
            f"| {it['description']} | {it['qty'].normalize():f} | {fmt_amt(it['unit_price'], cur)} | {fmt_amt(it['amount'], cur)} |"
        )
    lines.extend([
        "",
        f"- **Subtotal:** {fmt_amt(calc['subtotal'], cur)}",
        f"- **Discount:** -{fmt_amt(calc['discount'], cur)}",
        f"- **Tax ({calc['tax_rate_pct'].normalize():f}%):** {fmt_amt(calc['tax_amount'], cur)}",
        f"- **Grand Total:** **{fmt_amt(calc['grand_total'], cur)}**",
        "",
        "## Payment Instructions",
    ])
    if calc["payment"].get("fiat"):
        lines.append(f"- **Fiat:** {calc['payment']['fiat']}")
    if calc["payment"].get("crypto"):
        lines.append(f"- **Crypto:** `{calc['payment']['crypto']}`")
    if calc["notes"]:
        lines.extend(["", f"**Notes:** {calc['notes']}"])
    return "\n".join(lines) + "\n"


def render_html(calc: Dict[str, Any]) -> str:
    cur = calc["currency"]
    e = html.escape
    rows_html = []
    for it in calc["items"]:
        rows_html.append(
            f"<tr><td>{e(it['description'])}</td><td class='r'>{it['qty'].normalize():f}</td>"
            f"<td class='r'>{e(fmt_amt(it['unit_price'], cur))}</td>"
            f"<td class='r'>{e(fmt_amt(it['amount'], cur))}</td></tr>"
        )
    pay_lines = []
    if calc["payment"].get("fiat"):
        pay_lines.append(f"<div><b>Fiat:</b> {e(calc['payment']['fiat'])}</div>")
    if calc["payment"].get("crypto"):
        pay_lines.append(f"<div><b>Crypto:</b> <code>{e(calc['payment']['crypto'])}</code></div>")

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Invoice {e(calc['invoice_id'])}</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;color:#0f172a;max-width:780px;margin:32px auto;padding:24px;line-height:1.5}}
.hdr{{display:flex;justify-content:space-between;border-bottom:3px solid #0b1f3f;padding-bottom:16px;margin-bottom:20px}}
.hdr h1{{margin:0;color:#0b1f3f;font-size:26px}} .meta{{text-align:right;font-size:14px;color:#475569}}
.parties{{display:flex;justify-content:space-between;gap:24px;margin-bottom:24px;font-size:14px}}
table{{width:100%;border-collapse:collapse;margin-bottom:18px}} th{{background:#0b1f3f;color:#fff;text-align:left;padding:9px 10px;font-size:13px}}
td{{padding:9px 10px;border-bottom:1px solid #e2e8f0;font-size:14px}} .r{{text-align:right;font-variant-numeric:tabular-nums}}
.totals{{margin-left:auto;width:300px;font-size:14px}} .totals div{{display:flex;justify-content:space-between;padding:4px 0}}
.grand{{font-size:17px;font-weight:800;border-top:2px solid #0b1f3f;padding-top:8px!important;margin-top:4px}}
.pay{{background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;padding:14px;margin-top:22px;font-size:13.5px}}
code{{background:#e2e8f0;padding:2px 6px;border-radius:4px;font-size:12.5px}}
@media print{{body{{margin:0;padding:12px}}}}
</style></head><body>
<div class='hdr'><div><h1>INVOICE</h1><div>{e(calc['sender'].get('name',''))}</div></div>
<div class='meta'><b>{e(calc['invoice_id'])}</b><br>Issue: {e(calc['issue_date'])}<br>Due: {e(calc['due_date'])}</div></div>
<div class='parties'><div><b>From</b><br>{e(calc['sender'].get('name',''))}<br>{e(calc['sender'].get('address',''))}<br>{e(calc['sender'].get('email',''))}</div>
<div><b>Bill To</b><br>{e(calc['client'].get('name',''))}<br>{e(calc['client'].get('address',''))}<br>{e(calc['client'].get('email',''))}</div></div>
<table><thead><tr><th>Description</th><th class='r'>Qty</th><th class='r'>Unit Price</th><th class='r'>Amount</th></tr></thead>
<tbody>{''.join(rows_html)}</tbody></table>
<div class='totals'>
<div><span>Subtotal</span><span>{e(fmt_amt(calc['subtotal'], cur))}</span></div>
<div><span>Discount</span><span>-{e(fmt_amt(calc['discount'], cur))}</span></div>
<div><span>Tax ({calc['tax_rate_pct'].normalize():f}%)</span><span>{e(fmt_amt(calc['tax_amount'], cur))}</span></div>
<div class='grand'><span>Total Due</span><span>{e(fmt_amt(calc['grand_total'], cur))}</span></div></div>
<div class='pay'><b>Payment Instructions</b>{''.join(pay_lines)}</div>
<p style='font-size:13px;color:#475569;margin-top:16px'>{e(calc['notes'])}</p>
</body></html>\n"""


def print_summary(calc: Dict[str, Any]) -> None:
    cur = calc["currency"]
    print("=" * 58)
    print(f"INVOICE {calc['invoice_id']}  |  {calc['client'].get('name', '')}")
    print(f"Issue: {calc['issue_date']}  |  Due: {calc['due_date']}  |  Currency: {cur}")
    print("-" * 58)
    for it in calc["items"]:
        print(f"  - {it['description']:<34} {it['qty'].normalize():>4f} x {r2(it['unit_price']):>8,.2f} = {r2(it['amount']):>9,.2f}")
    print("-" * 58)
    print(f"  Subtotal     : {fmt_amt(calc['subtotal'], cur)}")
    print(f"  Discount     : -{fmt_amt(calc['discount'], cur)}")
    print(f"  Tax ({calc['tax_rate_pct'].normalize():f}%)     : {fmt_amt(calc['tax_amount'], cur)}")
    print(f"  GRAND TOTAL  : {fmt_amt(calc['grand_total'], cur)}")
    if calc["payment"].get("crypto"):
        print(f"  Crypto Pay   : {calc['payment']['crypto']}")
    print("=" * 58)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        prog="invoice_cli_lite.py",
        description="Zero-dependency offline CLI invoice generator (HTML/Markdown) with fiat & crypto payment lines.",
    )
    p.add_argument("--input", "-i", type=Path, required=True, help="Path to single invoice JSON or CSV file")
    p.add_argument("--out", "-o", type=Path, default=None, help="Optional output file path (.html or .md)")
    p.add_argument("--format", "-f", choices=("html", "md"), default="html", help="Output format (default: html)")
    p.add_argument("--json", action="store_true", dest="as_json", help="Print computed invoice totals as JSON")
    args = p.parse_args(argv)

    raw = load_single_invoice(args.input)
    calc = calculate_totals(raw)

    if args.as_json:
        out_obj = {
            "invoice_id": calc["invoice_id"],
            "currency": calc["currency"],
            "subtotal": str(calc["subtotal"]),
            "discount": str(calc["discount"]),
            "tax_amount": str(calc["tax_amount"]),
            "grand_total": str(calc["grand_total"]),
        }
        print(json.dumps(out_obj, indent=2))
    else:
        print_summary(calc)

    if args.out:
        rendered = render_html(calc) if args.format == "html" else render_markdown(calc)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
        print(f"[OK] Saved {args.format.upper()} invoice -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
