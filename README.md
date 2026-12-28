# freelancer-invoice-cli-lite

**Stop paying $15–$30/month for cloud invoicing SaaS just to bill freelance clients in fiat or USDT/USDC.**

`freelancer-invoice-cli-lite` is a **100% offline, zero-dependency Python CLI** (standard library only — zero `pip install`) that turns a single JSON or CSV invoice into a clean terminal summary plus a print-ready standalone **HTML** or **Markdown** invoice with both **Bank Wire** and **Crypto Wallet** payment lines.

---

## Quick Start (Zero Dependencies)

Requires Python 3.8+. No `pip install`, no API keys, no internet.

```bash
git clone https://github.com/jessjcccc-cloud/freelancer-invoice-cli-lite.git
cd freelancer-invoice-cli-lite

# Print exact Decimal summary to terminal
python3 invoice_cli_lite.py --input sample_invoice.json

# Export a print-ready standalone HTML invoice (Ctrl+P -> Save as PDF)
python3 invoice_cli_lite.py --input sample_invoice.json --out invoice.html --format html

# Export a clean Markdown invoice
python3 invoice_cli_lite.py --input sample_invoice.json --out invoice.md --format md

# Machine-readable JSON totals
python3 invoice_cli_lite.py --input sample_invoice.json --json
```

### Real CLI Output (`sample_invoice.json`)

```text
==========================================================
INVOICE INV-2026-101  |  Harborline SaaS Inc
Issue: 2026-12-15  |  Due: 2026-12-29  |  Currency: USD
----------------------------------------------------------
  - API Performance Audit & Profiling    16 x   135.00 =  2,160.00
  - Automated CI Benchmark Scripts        8 x   135.00 =  1,080.00
----------------------------------------------------------
  Subtotal     : $3,240.00 USD
  Discount     : -$100.00 USD
  Tax (0%)     : $0.00 USD
  GRAND TOTAL  : $3,140.00 USD
  Crypto Pay   : USDT (TRC20): TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE
==========================================================
```

### Run Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Free Lite vs. Full Pro Studio ($22 One-Time)

| Feature | Free Lite (This Repo) | Indie Freelancer & Crypto-Billing Studio v1.0 (Pro) |
|---|---|---|
| 100% Offline Local Python (Zero API Keys) | Yes (stdlib only) | Yes (`openpyxl` + `reportlab`) |
| Exact `Decimal` Arithmetic (No Float Drift) | Yes | Yes |
| Output Format | Single HTML / Markdown invoice | Batch **Branded PDF Invoices** (`reportlab`) |
| Crypto Wallet Payment Rails (USDT/USDC) | Single text line | Multi-network wallet block (TRC20, Solana, Base/ERC20) + Bank Wire |
| Multi-Currency FX Normalization | Single currency | Full FX table (`USD/EUR/GBP/MYR/USDT/USDC`) normalized to base currency |
| Accounts Receivable (AR) Aging Tracker | — | Automatic `Current`, `1-30d`, `31-60d`, `60+d Overdue` buckets |
| Client Revenue & Effective Hourly Rate | — | Per-client billed, collected, avg days to pay, effective $/hr |
| Expense Deductions & Quarterly Tax Reserve | — | Q1–Q4 Net Taxable Profit, Estimated Tax Reserve & Safe-to-Spend |
| 5-Sheet Styled Excel Financial Workbook | — | Yes (`freelancer_finance_report.xlsx`) |
| Offline Interactive HTML Dashboard | — | Yes (dark fintech UI, SVG charts, overdue alerts, live ledger search) |
| One-Click Windows / macOS / Linux Launchers | CLI only | `run_windows.bat` + `run_mac_linux.sh` + interactive menu |

---

## Upgrade to the Full Studio ($22 One-Time)

Need batch branded PDF invoices, overdue AR aging alerts, expense deduction tracking, quarterly estimated tax reserves, a 5-sheet Excel report, and a dark-mode offline HTML dashboard?

Get **Indie Freelancer & Crypto-Billing Studio v1.0** for **$22 USD one-time** (no subscription, lifetime use, free v1.x updates) at **[Jess Dev Tools on Shoppex](https://jess-dev-tools.myshoppex.io/product/indie-freelancer-crypto-billing-studio-v1-0)** — supports **BTC, LTC, SOL, and USDT** with **no-KYC instant download**.

---

## License

MIT License © 2026 Jess Dev Tools

---

## Free Web Calculators, Guides & Full Offline Suite (30 Tools)

| Tier | What You Get | Link |
|---|---|---|
| **Free Lite (MIT)** | Core zero-dependency offline Python CLI in this repo | Included here |
| **Pro Edition** | Full offline automation, HTML/CSV/JSON executive reports & edge-case checks | [Pro Freelancer Invoice & Billing CLI](https://jess-dev-tools.myshoppex.io/) |
| **All-Access Mega Bundle v2.2 ($129, Save 68%)** | All **30 offline Python CLIs, n8n packs & vaults** (15 unified modules, one-time download) | [Get All 30 Tools ($129)](https://jess-dev-tools.myshoppex.io/product/all-access-complete-mega-bundle-v2-0-every-offline-tool-n8n-workflow-129-value-397-save-68) |

- **Free Interactive Calculator (Zero Backend)**: [Free Agency Project Margin & Scope-Creep Calculator](https://jessjcccc-cloud.github.io/tools/agency-margin-calculator.html)
- **In-Depth Offline Guide**: [12 Free Offline Engineering & Finance Guides](https://jessjcccc-cloud.github.io/guides/)
- **Full 30-Tool Catalog & 4 Free Calculators**: [Jess Dev Tools](https://jessjcccc-cloud.github.io/)
