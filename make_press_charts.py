#!/usr/bin/env python3
"""
make_press_charts.py

Charts of loanfactors.org that are built from the OpenDL releases but not by make_dl_web.py:
    press/1_opendl_europe.png, press/2_opendl_us_bdc_vs_benchmark.png, press/3_credit_barometer.png (1600 x 900)
    img/credit_health.svg (start page), og-image.png (social preview, 1200 x 627)
Chart 4 of the press page (valuation differences between managers) comes from the paper and is not rebuilt.

Usage
    python make_press_charts.py --eu-release "...\\releases\\opendl_europe_v2026.12.2"
        --us-bdc-release "...\\releases\\opendl_us_bdc_v2026.12.1" --cdli cdli_quarterly_clean.csv --site loanfactors.org
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as md
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK, GOLD, BLUE, GREY = "#1f3a5f", "#b08d2f", "#4a7fb0", "#8a94a3"
SITE_INK, SITE_GOLD, SLATE, RULE = "#1A2E4A", "#B8972A", "#586273", "#D9DFE7"


def qlab(d):
    return f"Q{(d.month - 1) // 3 + 1} {d.year}"


def ann(s):
    return ((1 + s).prod() ** (4 / len(s)) - 1) * 100


def cum(s):
    s = s.sort_index()
    return pd.concat([pd.Series([100.0], index=[s.index[0] - pd.offsets.QuarterEnd(1)]), 100 * (1 + s).cumprod()])


def finish(fig, ax, title, sub, src, fn):
    fig.text(0.06, 0.94, title, fontsize=20, fontweight="bold", color=INK, ha="left")
    fig.text(0.06, 0.885, sub, fontsize=13, color="#4a5568", ha="left")
    fig.text(0.06, 0.03, src, fontsize=10, color=GREY, ha="left")
    ax.grid(axis="y", color="#e2e8f0")
    fig.subplots_adjust(left=0.08, right=0.96, top=0.8, bottom=0.14)
    fig.savefig(fn, dpi=100)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eu-release", required=True)
    ap.add_argument("--us-bdc-release", required=True)
    ap.add_argument("--cdli", required=True, help="CSV with quarter, total (%) of the CDLI")
    ap.add_argument("--site", default="loanfactors.org")
    a = ap.parse_args()
    site = Path(a.site)
    (site / "press").mkdir(parents=True, exist_ok=True)
    (site / "img").mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.spines.top": False,
                         "axes.spines.right": False})
    eu_rel, us_rel = Path(a.eu_release), Path(a.us_bdc_release)
    em, um = (json.loads((r / "metadata.json").read_text(encoding="utf-8")) for r in (eu_rel, us_rel))
    er = pd.read_csv(eu_rel / "opendl_europe_returns.csv", parse_dates=["date"])
    ur = pd.read_csv(us_rel / "opendl_us_bdc_returns.csv", parse_dates=["date"])
    eb = pd.read_csv(eu_rel / "opendl_europe_barometer.csv", parse_dates=["date"]).set_index("date").sort_index()
    ub = pd.read_csv(us_rel / "opendl_us_bdc_barometer.csv", parse_dates=["date"]).set_index("date").sort_index()
    s = lambda r, c: r[r["index"] == c].set_index("date")["total"].sort_index()
    ew, vw, uvw = s(er, "ew_managers"), s(er, "vw_all"), s(ur, "vw_all")
    first, last = qlab(ew.index.min()), qlab(ew.index.max())
    eu_src = f"OpenDL Europe v{em['version']} (doi:{em['doi']})"
    us_src = f"OpenDL US BDC v{um['version']} (doi:{um['doi']})"

    # 1 Europe cumulative
    fig, ax = plt.subplots(figsize=(16, 9))
    for ser, lab, c, lw in [(ew, f"Main index (equal-weighted managers): {ann(ew):.1f}% p.a.", INK, 3.2),
                            (vw, f"Value-weighted: {ann(vw):.1f}% p.a.", GOLD, 2.4)]:
        cc = cum(ser)
        ax.plot(cc.index, cc.values, color=c, lw=lw, label=lab)
    ax.xaxis.set_major_locator(md.YearLocator()); ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    ax.set_ylabel("Value of 100 invested"); ax.legend(frameon=False, loc="upper left")
    finish(fig, ax, "European direct lending: OpenDL Europe",
           f"Cumulative return, {first} to {last}, in loan currency, gross of fees",
           f"Source: loanfactors.org, {eu_src}. Built from loan-level valuations in SEC filings of US business "
           "development companies.", site / "press" / "1_opendl_europe.png")

    # 2 US BDC vs CDLI
    c = pd.read_csv(a.cdli)
    c[c.columns[0]] = pd.to_datetime(c[c.columns[0]]) + pd.offsets.QuarterEnd(0)
    c = c.set_index(c.columns[0])["total"]
    j = pd.concat([uvw * 100, c], axis=1, sort=True).dropna()
    j.columns = ["us", "cdli"]
    corr = j["us"].corr(j["cdli"])
    fig, ax = plt.subplots(figsize=(16, 9)); i = np.arange(len(j)); w = 0.38
    ax.bar(i - w / 2, j["us"], w, color=INK, label="OpenDL US BDC (value-weighted, public data only)")
    ax.bar(i + w / 2, j["cdli"], w, color=GREY, label="Cliffwater Direct Lending Index (CDLI)")
    ax.set_xticks(i); ax.set_xticklabels([f"Q{(d.month - 1) // 3 + 1}\n{d.year}" for d in j.index], fontsize=11)
    ax.set_ylabel("Quarterly total return, %"); ax.legend(frameon=False, loc="upper right")
    finish(fig, ax, "Open data track the established US benchmark",
           f"Quarterly returns, {qlab(j.index.min())} to {qlab(j.index.max())}: correlation {corr:.2f}; "
           "price returns nearly identical, income lower (coupons only)",
           f"Source: loanfactors.org, {us_src}; CDLI returns compiled from Cliffwater public reports. CDLI is a "
           "trademark of Cliffwater LLC; OpenDL is independent of Cliffwater.",
           site / "press" / "2_opendl_us_bdc_vs_benchmark.png")

    # 3 barometer (press) and credit_health.svg (start page)
    fig, ax = plt.subplots(figsize=(16, 9))
    ax.plot(eb.index, eb["marked_below_90_pct"], color=INK, lw=3, marker="o", label="European loans (OpenDL Europe)")
    ax.plot(ub.index, ub["marked_below_90_pct"], color=GOLD, lw=3, marker="o", label="US dollar loans (OpenDL US BDC)")
    ax.set_ylim(0, 12); ax.set_ylabel("% of loans (by cost)")
    ax.xaxis.set_major_locator(md.YearLocator()); ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    ax.legend(frameon=False, loc="upper left")
    finish(fig, ax, "Stress came earlier in Europe", "Share of direct loans valued below 90% of cost, by quarter-end",
           f"Source: loanfactors.org, OpenDL Europe v{em['version']} and OpenDL US BDC v{um['version']}; valuations "
           "reported by business development companies to the SEC.", site / "press" / "3_credit_barometer.png")
    with plt.rc_context({"font.size": 11, "svg.fonttype": "none"}):
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.plot(eb.index, eb["marked_below_90_pct"], color=SITE_INK, lw=2.2, marker="o", ms=4,
                label="European loans (OpenDL Europe)")
        ax.plot(ub.index, ub["marked_below_90_pct"], color=SITE_GOLD, lw=2.2, marker="o", ms=4,
                label="US dollar loans (OpenDL US BDC)")
        ax.set_ylim(0, 12); ax.set_ylabel("% of loans (by cost)", color=SLATE)
        ax.xaxis.set_major_locator(md.YearLocator()); ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
        ax.grid(axis="y", color="#e2e8f0"); ax.tick_params(colors=SLATE)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#cbd5e1")
        ax.legend(frameon=False, loc="upper left")
        fig.tight_layout(); fig.savefig(site / "img" / "credit_health.svg", format="svg"); plt.close(fig)

    # social preview image
    us_ew = s(ur, "ew_managers")
    fig = plt.figure(figsize=(12, 6.27), dpi=100)
    fig.patches.append(plt.Rectangle((0, 0.975), 1, 0.025, color=SITE_INK, transform=fig.transFigure, figure=fig))
    fig.text(0.06, 0.76, "loanfactors.org", fontsize=46, color=SITE_INK, family="DejaVu Serif", fontweight="bold", va="bottom")
    fig.patches.append(plt.Rectangle((0.06, 0.715), 0.07, 0.008, color=SITE_GOLD, transform=fig.transFigure, figure=fig))
    fig.text(0.06, 0.64, "Open data for leveraged loans\nand direct lending", fontsize=25, color=SITE_INK,
             family="DejaVu Serif", va="top", linespacing=1.25)
    fig.text(0.06, 0.42, "Built from public SEC filings\nFree to use and cite", fontsize=17, color=SLATE, va="top",
             linespacing=1.5)
    fig.text(0.06, 0.09, "Leveraged loan factors  ·  OpenDL Europe  ·  OpenDL US BDC  ·  OpenDL US", fontsize=13.5,
             color=SLATE)
    ax = fig.add_axes([0.585, 0.25, 0.24, 0.42])
    ce, cu = cum(ew), cum(us_ew[us_ew.index >= ew.index.min()])
    ax.plot(ce.index, ce.values, color=SITE_INK, lw=3.2); ax.plot(cu.index, cu.values, color=SITE_GOLD, lw=3.2)
    hi = ce.iloc[-1] >= cu.iloc[-1]
    off = 1.2 if abs(ce.iloc[-1] - cu.iloc[-1]) < 3 else 0
    ax.text(ce.index[-1] + pd.Timedelta(days=45), ce.iloc[-1] + (off if hi else -off), "OpenDL Europe", color=SITE_INK,
            fontsize=13, va="center", fontweight="bold")
    ax.text(cu.index[-1] + pd.Timedelta(days=45), cu.iloc[-1] - (off if hi else -off), "OpenDL US BDC", color=SITE_GOLD,
            fontsize=13, va="center", fontweight="bold")
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(RULE); ax.tick_params(colors=SLATE, labelsize=12, length=0); ax.set_yticks([])
    ax.xaxis.set_major_locator(md.YearLocator()); ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    fig.text(0.585, 0.72, "Direct lending, value of 100 invested", fontsize=12.5, color=SLATE)
    fig.savefig(site / "og-image.png", dpi=100); plt.close(fig)

    print(json.dumps({"europe_main_pa": round(ann(ew), 2), "europe_vw_pa": round(ann(vw), 2),
                      "us_bdc_vs_cdli_corr": round(corr, 4), "quarters": len(j), "period": f"{first} to {last}",
                      "eu_below90_last": round(eb['marked_below_90_pct'].iloc[-1], 2),
                      "eu_below90_peak": [str(eb['marked_below_90_pct'].idxmax().date()), round(eb['marked_below_90_pct'].max(), 2)],
                      "us_below90_last": round(ub['marked_below_90_pct'].iloc[-1], 2),
                      "us_below90_peak": [str(ub['marked_below_90_pct'].idxmax().date()), round(ub['marked_below_90_pct'].max(), 2)]}, indent=1))


if __name__ == "__main__":
    main()
