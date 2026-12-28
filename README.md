# The Pig Picture: Ghana's pork story, 1961-2024

A Power BI dashboard asking one question: **can Ghana grow enough pork to replace what it imports?**

![Welcome page](docs/images/1-welcome.jpg)

## What the data says

- Ghana's herd grew **71%** between 2010 and 2023, to about **918,000 pigs**.
- About **14%** of the pork supply in 2023 was still imported.
- Each pig yields about **44 kg** of meat, against about 50 kg on average across Africa.
- At about **50.5 kg** per pig, the same number of pigs would have covered all 2023 imports.

The last point is a scenario, not a forecast. Many of these figures are estimates, and official sources disagree: for 2018, Ghana's herd is anywhere from 507,259 to 845,000 depending on the source. See [Read before publishing](#read-before-publishing).

## Pages

| | |
|---|---|
| **Ghana's herd** ![Herd](docs/images/2-herd.jpg) | **Pork on the plate** ![Pork](docs/images/3-plate.jpg) |
| **Ghana and its neighbours** ![Neighbours](docs/images/4-neighbours.jpg) | **What would it take?** ![Scenario](docs/images/5-scenario.jpg) |

## Open it

1. Download this repository to `C:\ghana-pig-dashboard`.
2. Open `dashboard/GhanaPigs.pbip` in Power BI Desktop (Windows).
3. Press **Refresh** to load the data.

Saved it somewhere else? Go to **Transform data > Edit parameters** and set `DataFolder` to your `data` folder. While editing, use **Ctrl+click** on the menu buttons. The map needs an internet connection.

## Related research

Feed is one way to get heavier pigs. I co-authored a study of corn-mill sweepings, a milling by-product used as animal feed:

> Boateng, M., Atuahene, P. Y., Amoah, K. O., Frimpong, Y. O., Okai, D. B., Agborson, S. M., & Amoo, D. N. D. (2020). [Assessment of the production, nutrient composition and some mineral elements levels in corn-mill sweepings (CMS) from various sources in the Kumasi Metropolis](https://www.ajol.info/index.php/gjansci/article/view/228114). *Ghanaian Journal of Animal Science*, 11(1), 27-38.

## Sources and credit

Data: FAOSTAT (FAO), Ghana's Ministry of Food and Agriculture, the Ghana Statistical Service census, and published swine fever reports. Every source and link is in `data/dim_source.csv`. The data stays under its publishers' own terms. The artwork is original; the idea was inspired by Gus Bavia's "World of Peaches".

## Tables (`data/`)

| File | One row is | Use it for |
|---|---|---|
| `ghana_annual.csv` | One year, 1961-2024 | Headline cards and trends |
| `fact_production.csv` | Country, item, year, measure (all countries) | World ranking, herd, slaughter, pork, carcass weight |
| `fact_trade_africa.csv` | African country, item, year, measure | Imports and exports by product |
| `fact_food_supply_africa.csv` | African country, year, measure (2010-2024) | Pork supply per person |
| `fact_prices_africa.csv` | African country, item, year, measure | Producer prices |
| `fact_ghana_official.csv` | Year, measure, source | Ministry and census figures |
| `fact_asf_events.csv` | One African swine fever event or total | Disease timeline |
| `dim_country.csv` | Country or country group | Filters and maps (`m49_code` is text) |
| `dim_item.csv` | Product | Product filter |
| `dim_source.csv` | Source | Citations |

## Power BI relationships (one-to-many)

- `dim_country[area_code]` to each FAOSTAT fact table
- `dim_item[item_code]` to each FAOSTAT fact table
- `dim_source[source_id]` to every fact table
- Create a year table and link it to `year` in each fact table and `ghana_annual`

Ghana is `area_code` 81. **Filter `is_aggregate` = "No" before summing or ranking countries**, or World, Africa and China are double counted. Always filter to one `measure` and `unit`; never sum across measures. Set `m49_code` to text on import.

## Flags

A = official, E = estimated, I = imputed by FAO, X = from international organizations.
"Official" means reported to FAO by the government; it does not mean the animals were counted.

## Calculated columns in `ghana_annual.csv`

- `herd_growth_pct`: change in herd from the previous year
- `import_share_of_supply_pct`: imports / (production + imports - exports). Blank exports count as zero.

All other columns are copied from the sources. Imports and exports use FAOSTAT's "Pigmeat (meat equivalent)".

## Read before publishing

1. **Herd size is disputed.** For 2018 the ministry says 845,000, FAOSTAT 792,000 and the 2017/18 census 507,259. The census leaves out 4,875 juridical holdings that had pigs but gave no count.
2. **Pork output is mostly a formula.** The ministry calculates herd x 80% slaughtered x 42 kg. Its printed 2000 and 2001 figures do not match that formula and are kept as printed.
3. **The 2005-2006 herd jump (+61%) looks like a change of method, not growth.** Avoid growth rates across it.
4. **Recorded slaughter is tiny next to estimated slaughter.** Veterinary Services recorded 15,648 pigs in 2018; FAOSTAT estimates 629,569.
5. **Treat 2024 imports with caution.** They jump from about 5,000 t to 20,211 t, driven by the sausage line (21,371 t product weight), and carry flag X. That trade category may include sausages from other meats.
6. **Swine fever events are not a complete series.** Some rows overlap; see `record_type` and `notes`. Do not sum them.
7. **2022-2024 herd and pork values are imputed by FAO.**

## Gaps

- **Pigs by region or district:** not found in any source read. Census microdata must be requested from the Ghana Statistical Service. The 2010 population census (livestock by region) is another lead.
- **Prices in cedis or dollars:** FAOSTAT stops at 1998; after that there is only an estimated index.
- **Farm-level data** (breeds, litter size, mortality, feed cost): only scattered studies, not included.
- **Unread sources:** FAO legal database copy of "Livestock Development in Ghana", a ModernGhana report of 600 pig deaths and a WattAgNet article all refused access.

## Rebuild the data

The original downloads are not included. To rebuild, download them from the links in `data/dim_source.csv`, then place them in `raw/` with the names used in `scripts/build_faostat.py`:

```powershell
python -I scripts/build_faostat.py .
python -I scripts/build_ghana.py .
python -I scripts/validate.py .
```

Ministry, census and swine fever values were transcribed by hand into `scripts/build_ghana.py`. The other scripts in `scripts/` build the report pages and artwork. The plan is in [DASHBOARD_PLAN.md](DASHBOARD_PLAN.md).
