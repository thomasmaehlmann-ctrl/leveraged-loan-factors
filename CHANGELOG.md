# Changelog

## v2026.12.6
- OpenDL Europe v2026.12.2 and OpenDL US BDC v2026.12.1 (data releases): returns for Q3 2026, PIK share in the barometers
- `direct_lending/eu_index.py`: stated coupons above zero but below 1.5% p.a. treated as missing (`--min-coupon`); missing coupons estimated as the 3-month base rate plus the position's median spread over the base rate before falling back to medians of the BDC or currency
- `direct_lending/eu_export.py`, `direct_lending/us_bdc_export.py`: release notes for the new versions; coupon specification in `metadata.json`
- `website/make_dl_web.py`: PIK share in the web data and barometer tables of OpenDL Europe and OpenDL US BDC
- `website/make_press_charts.py` (new): press charts, start-page credit health chart and social preview image from the releases
- v2026.12.5 was tagged before these files were uploaded and contains no changes; it is superseded by this release

## v2026.12.4
- OpenDL US BDC (BDC US Direct Lending Index): `us_bdc_export.py` (data release), `eu_index.py --region us --cdli` (comparison with the CDLI)
- `us_vehicles.py`: same borrowers in registered funds (N-PORT) and BDCs; position-level comparison with the median BDC of other managers (main measure); first quarter 2026 and decomposition; `--single-facility`, `--bdc-first-lien`
- `eu_loanlevel.py`: position-level manager deviations; `--single-facility`
- `eu_index.py`: `--no-collapse-filter`; `eu_robustness.py`: base specification with 10 loans per manager, variants without the collapse filter and with observed coupons only
- `website/make_dl_web.py`: OpenDL US BDC and the overview of the three indices; `website/loanfactors.org/`: page for OpenDL US BDC
- `papers/opendl_bdc_paper/`: sources and build scripts of the working paper on BDC filings
- `README.md`: section on OpenDL Europe and OpenDL US BDC, full run sequence for the three direct lending indices, further folders, concept DOIs in the citations; `CITATION.cff`: OpenDL US BDC

## v2026.12.3
- OpenDL Europe v2026.12.1 (data release): corrections of version 2026.12
  - `bdc_link.py`: a USD tag is replaced only if cost exceeds principal by more than 15% (version 2026.12 moved USD loans with low cost-to-principal ratios to other currencies)
  - `eu_index.py`: weights in US dollars (principal at the exchange rate of the first quarter-end of each position)
  - `bdc_link.py`: linking compares each BDC with its own previous filing; distinctive words per currency group; inverted index for candidate pairs (all currencies feasible)
- `eu_index.py --region us`: index of USD loans of BDCs, comparison with the CDLI (`--cdli`); incomplete last quarter-ends dropped
- `eu_export.py`: validation text from the metadata, release notes per version
- `website/loanfactors.org/`: static pages of the website

## v2026.12.2
- OpenDL Europe (BDC European Direct Lending Index): BDC holdings from the SEC Financial Statement and Notes data sets (`bdc_panel.py`, `bdc_link.py`), index, diagnostics, robustness, loan-level validation and release export (`eu_*.py`)
- `pipeline/nport_loans.py`: option `--europe` (non-USD loans and USD loans of European borrowers, with country and exchange rate)
- `website/make_dl_web.py`: data and charts for OpenDL Europe and the overview of both indices
- OpenDL US: short name in the release metadata
- Documentation: `docs/OPENDL_EUROPE.md`

## v2026.12.1
- New folder `direct_lending/`: Registered Fund Direct Lending Index (N-CEN advisers, position panel, index, robustness, loan-level validation, release export)
- `website/make_dl_web.py`: data and charts for the direct lending section of loanfactors.org
- Documentation: `docs/DIRECT_LENDING.md`
- Methods paper on SSRN added to README, CITATION.cff and the release README template
- New validation script `validation/momentum_by_price.py` (momentum among loans below and near par)
- `loan_characteristics.py`: pandas FutureWarnings removed (results unchanged)

## v2026.12
- Data: SEC data set 2026 Q3 added; sample extended to July 2026 (data release doi:10.5281/zenodo.24202315)
- `loan_characteristics.py`: options `--pd-file` (external default probability) and `--cer-stm-file` (external spread-to-maturity for the CER)
- `export_database.py`: README note on interpreting the low-risk factors; code checksums independent of the working directory
- New folder `validation/`: index comparison, comparison with IHS Markit dealer quotes, alpha by horizon, descriptive statistics
- New folder `website/`: scripts for the data, charts and release information of loanfactors.org

## v2026.11 (first release)
- Factors: Value (PD), Momentum, Illiquidity, Quality (PD), Low Risk, Carry, IVOL, BAB, Combi, plus market index
- Specifications: weighting ew / vw / vw_cap; holding 1, 3, 6, 12 months; implementation lag 0 / 1 month;
  excess and total returns
- Sample: 2019-10 to 2026-04
- Base rate: 90-day average SOFR (FRED SOFR90DAYAVG), +26.161 bp until 2023-06
