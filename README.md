# Seoul Bike Share
Exploratory Data Analysis • Interactive Streamlit dashboard
**Live Dashboard:** https://eda-dashboard-project-43mgnvxxklknjyxvvvvypv.streamlit.app/
When should Seoul prepare for higher bike use? Explore hourly rental counts alongside weather, time of day and season. This is an offline historical analysis. No account, API key or internet connection is needed after installation.

## Run locally

Extract the ZIP, open a terminal in dashboard_project and use Python 3.12–3.14.

```sh
python -m venv .venv
```

Activate with `.venv\Scripts\activate.bat` in Windows Command Prompt or `source .venv/bin/activate` on macOS/Linux. Use python3 for the first command if needed.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address shown in the terminal, normally http://localhost:8501. Press Ctrl+C to stop. Open notebooks/analysis.ipynb in VS Code or Jupyter with this environment selected. To refresh its saved results from the project folder run

```sh
python -m jupyter nbconvert --execute --inplace notebooks/analysis.ipynb
```

## Explore

All panels use the intersection of the inclusive date and temperature ranges, season, service status, days and text. Empty weekday selection includes all days. Search is a literal case-insensitive substring across weather, weekday abbreviations, six-hour period, holiday status, season and service. Press Enter after typing. Try Open, Summer and Evening together, inspect the records, then reset. Export saves the filtered table with derived columns.

| Tab | Questions and methods |
|---|---|
| Daily patterns | How does the daily sum change? Which hour has the highest mean? Line and bar charts. |
| Rental totals | How quickly do rentals accumulate? What fraction comes from each season? Step area and pie charts. |
| Distribution | How common are high counts? How do seasonal medians differ? Histogram and box plot. |
| Weather links | How do weather measurements relate to rentals? Scatter plot and Pearson correlation heatmap. |
| Hour profiles | How frequent are the conditions? How does demand vary by six-hour period? Count and violin plots. |

## Source and preparation

Sathishkumar Veerappampalayam Easwaramoorthy, [Seoul Bike Sharing Demand](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand), UCI Machine Learning Repository (2020), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original [ZIP](https://archive.ics.uci.edu/static/public/560/seoul+bike+sharing+demand.zip) contains data/SeoulBikeData.csv, redistributed here unchanged. The analysis transforms a copy in memory.

The 8,760 rows and 14 source columns cover 1 December 2017 to 30 November 2018. filters.py reads Latin-1 headers, standardizes units in labels, parses day-first dates, trims categories, checks numeric fields and rejects conflicting timestamps. The source has no missing values or duplicate hours. Extra columns pass through to the table and CSV. A new schema requires updating the field mapping. Temp and Dew use °C, Humidity %, Wind m/s, Visibility tens of metres, Sun MJ/m², Rain mm and Snow cm. Rain takes priority over snow for the three-way weather label. Night, morning, afternoon and evening start at 00, 06, 12 and 18 respectively.

## Findings

- The system recorded 6,172,314 rentals. Including 295 closed hours lowers the hourly average from 729.2 to 704.6.
- Across operating hours, 18:00 had the highest mean at 1,554 rentals. Consider testing restocking before that peak.
- Summer averaged 1,034 rentals per open hour versus 226 in winter. Compare means because operating hours differ across seasons.
- Hours with rain averaged 167 rentals versus 766 without recorded rain, including snow-only hours. Season and time may confound this association.

Counts measure realized rentals. A single year of city totals cannot establish a causal weather effect, identify station shortages or measure unmet demand. Partial days include only matching hours. Very small selections may leave a single point, a flat distribution or undefined correlations.

## Project files

app.py manages layout, state and export. charts.py builds ten Matplotlib and Seaborn figures. filters.py handles data preparation and selection. notebooks/analysis.ipynb contains the reproducible analysis and saved outputs. The .streamlit directory sets the display theme.
