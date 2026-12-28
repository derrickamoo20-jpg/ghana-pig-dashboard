# Dashboard plan: Ghana's pig sector

Working title: **The Pig Picture: Ghana's pork story, 1961-2024**

**Central question:** can Ghana grow enough pork to replace what it imports?

**The answer the data supports:** the herd has grown 78% since 2010, but each pig yields about 44 kg of meat, against 50 kg across Africa and 84 kg worldwide (2024). In 2023, about 50.5 kg per pig would have covered all pork imports with no extra animals slaughtered.

These weights are estimates, so the dashboard presents this as a scenario, not a forecast.

**Default year: 2023.** It is the last year with officially reported imports. 2024 imports are doubtful (see README).

## Page 1: Welcome

**Job:** set the tone and give the headline in five seconds.

- Full-bleed original artwork, title and one-sentence story
- Three cards for 2023: herd 917,783; pork output 31,785 t; import share 13.6%
- Buttons to the other pages, plus "About the data"

## Page 2: Ghana's herd

**Job:** show how the sector grew, and how certain we are.

- **Main chart:** herd size 1961-2024, with a marker at 2005-2006 reading "likely change of method" and a lighter line for FAO-imputed years (2022-2024)
- **Cards:** herd, pigs slaughtered, pork output, meat per pig, each with change from the previous year and a small trend line
- **"Which number is right?" panel:** 2018 herd by source: ministry 845,000; FAOSTAT 792,000; census 507,259
- **Swine fever timeline** under the main chart, on the same year axis. Events only, no summed deaths
- **Filter:** year range

## Page 3: Pork on the plate

**Job:** show where Ghana's pork comes from.

- **Main chart:** domestic production and imports by year, stacked
- **Line:** import share of supply
- **Donut:** imports by product, using product weight, with a note that the sausage category may include other meats
- **Card:** pork supply per person, 1.13 kg in 2023
- 2024 imports shown hatched or faded, with a tooltip explaining why

## Page 4: Ghana and its neighbours

**Job:** put Ghana in context.

- **Map** of Africa coloured by the selected measure
- **Measure switch:** herd, pork output, meat per pig, supply per person
- **Ranking bars** with Ghana highlighted (2024: 17th in herd, 12th in pork output)
- **Then-and-now chart,** 2010 to 2024, for eight countries:

| Country | Herd growth 2010-2024 | Meat per pig, 2024 |
|---|---|---|
| Benin | 3.0x | 28 kg |
| Togo | 2.1x | 24 kg |
| **Ghana** | **1.8x** | **44 kg** |
| Senegal | 1.4x | 55 kg |
| Côte d'Ivoire | 1.4x | 45 kg |
| Nigeria | 1.3x | 45 kg |
| Cameroon | 1.05x | 34 kg |
| Burkina Faso | 0.7x | 70 kg |

## Page 5: What would it take?

**Job:** turn the story into something people can try. This is the page to remember.

- **Three sliders:** herd change, share of herd slaughtered, meat per pig
- **Result:** pork output, extra tonnes, and share of 2023 imports replaced (4,991 t)
- **Preset buttons:** "Today" (44 kg), "Africa average" (50 kg), "Replace imports" (50.5 kg)
- **Formula shown on the page:** herd x share slaughtered x meat per pig

With slaughter unchanged, 50 kg per pig would add about 4,600 t, or 92% of 2023 imports.

## About the data (pop-up on every page)

Sources, the four flags in plain words, and the README warnings.

## Look and feel

- **Style:** warm and earthy, but with its own identity. Do not copy the World of Peaches artwork or layout
- **Colours:** clay pink for Ghana, muted neutrals for other countries, deep green for domestic pork, amber for imports, grey for uncertain values
- **Type:** one font family, four sizes
- **Uncertainty is part of the design:** solid for official values, lighter for estimated or imputed ones, everywhere
- **Accessibility:** alt text, logical tab order, strong contrast, never colour alone

## Core measures

| Measure | Definition |
|---|---|
| Herd, Slaughtered, Pork output, Meat per pig | `ghana_annual` value for the selected year |
| Change on previous year | Selected year against the year before; blank for 2006 herd |
| Import share | Imports / (production + imports - exports) |
| Country value and rank | `fact_production` filtered to one measure, `is_aggregate` = "No", `is_africa` = "Yes" |
| Scenario output | Herd x (1 + herd change) x share slaughtered x meat per pig / 1,000 |
| Imports replaced | (Scenario output - 2023 output) / 2023 imports |

The "Today" preset should use 2023 output directly: 44 kg is rounded, so the formula gives slightly more (32,025 t against 31,785 t).

## Build order

1. Load the tables, add the year table, relationships and measures
2. Check the cards against `ghana_annual.csv`
3. Build pages 2 and 5 with plain visuals to prove the story
4. Build pages 3 and 4
5. Add the welcome page, artwork, animation and accessibility work

## Left out until better data exists

- **Ghana regions map:** no pig counts by region yet
- **Farm economics:** no usable feed cost or recent price data
