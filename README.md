# Protein landscape — 3D nutrient explorer

A self-contained, dependency-free HTML web app for exploring the composition of 7,756 USDA FoodData Central SR Legacy foods. Open `index.html` (including from disk, offline) in a browser. No server, API keys, external runtime assets or network requests are needed. The dataset, HTML, CSS and JavaScript are embedded in that single file; clicking an optional USDA reference opens its public source in a new tab.

## Interactive controls

- Drag the chart to orbit in 3D. Shift-drag, right-drag or switch to Pan to move the camera. Scroll or pinch to zoom; reset the view at any time. Arrow keys rotate the focused canvas.
- Click a point to select it and show its complete nutrient record in the side panel and a persistent plot tooltip with its name and all three ratios. Control-click or Command-click adds/removes selections. Enable Multi-select for touch devices. Selections persist while rotating, panning, zooming, changing axis scaling and filtering; clear them explicitly or click their remove buttons. Search results and the Front list are also selectable with keyboard or mouse.
- Search by names and category, choose a food category and minimum protein density, change the ratio units or toggle logarithmic positioning. The orange points are the Pareto front in the filtered comparison set. Front only hides dominated points without changing the comparison set. A point may be selected even when later filters hide it.

## Definitions and methodology

All USDA values are per 100 g of edible food in the specified preparation state.

- X = 100 × protein (g) / energy (kcal), i.e. protein grams per 100 kcal.
- Y = protein (g) per 100 g of food, equivalent to protein g/g × 100.
- Z = protein kcal / fat kcal = 4P/(9F) by default, or P/F in grams. A positive protein value with zero recorded fat has an infinite ratio. It is compared mathematically as infinity and displayed at a distinct top tick. An undefined 0/0 ratio is not plotted. Logarithmic positioning uses log(1+Z) for finite ratios; it is a visual transform only.
- A food is Pareto-optimal in three objectives if no other currently filtered food has all three metrics greater than or equal to it and at least one strictly greater. The algorithm sorts in descending X, then Y, then Z, and checks against the previously retained frontier; tied vectors remain on the frontier. It does not use a weighted score or interpolate a fictitious surface. The front represents **observed points**, not a dietary recommendation. All metrics are computed from source values without rounding before dominance checks.

Data: U.S. Department of Agriculture Agricultural Research Service, *FoodData Central*, SR Legacy April 2018 release. [Official downloads](https://fdc.nal.usda.gov/download-datasets/). CC0/public domain. The archive contains 7,793 food records; 7,756 have nonnegative protein and fat and positive usable energy. The rest are excluded; absent optional nutrients stay null. Generic foods/ingredients and prepared/branded-name records present in SR Legacy are retained, not conflated with personal consumption. Atwater factors, measurement variation and rounding can cause nutrient energy to differ from the reported energy. Each selected record links to its precise FDC identifier. No personal health or food-tracker data is included.

## Rebuild (optional)

```sh
python build_data.py    # downloads the official 2018 SR Legacy ZIP if missing
python build.py         # creates self-contained index.html
```

A local archive can be supplied with `python build_data.py --zip path/to/archive.zip`. The data pack is embedded directly into the generated page; `dataset.json` is an intermediate file. `template.html` contains the app source without the large JSON. The white interface uses Arial, charcoal and orange. The plot uses the built-in Canvas API. No packages are needed to view the result.

## Tests

`test_site.py` is an optional local smoke test with Playwright. Install Python Playwright and its Chromium browser first. It checks Pareto membership against exhaustive dominance, click and Control-click selection, persistence across rotation/zoom/filtering, removal, mobile viewport, and offline operation. 

`node test_core.js` runs a dependency-free DOM/canvas mock against the actual embedded script. It checks all plottable records and the exact Pareto calculation (exhaustive comparison), multiple filter categories, selected-card persistence, point picking, infinity handling, and no script dependencies. This passes for the current dataset. A full browser smoke test is included but was not executable in the build environment because its browser installation and local preview were unavailable.
