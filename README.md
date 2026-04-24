# Scientific Rock Dashboard: XRF + XRD + Images

This project contains a ready-to-run Streamlit dashboard for 19 rock samples. It combines rock images, XRF elemental reports, XRD peak reports, scientific visualizations and automatic interpretation notes.

## Included samples

02, 03, 04, 06, 07, 08, 10, 11, 13, 14, 18, 21, 22, 23, 24, 25, 26, 28, 29

## Included data

- 19 rock images
- 19 XRF PDF reports
- 5 XRD Word reports: samples 04, 06, 10, 14 and 24
- Extracted XRF database in long and wide CSV format
- Extracted XRD peak list database
- Streamlit dashboard with report viewer, graphs, heatmaps, 3D plots and interpretation engine

## Folder structure

```text
Rock_Dashboard_Project/
├── app.py
├── requirements.txt
├── README.md
├── RockDashboard_Colab.ipynb
├── assets/images/
├── reports/xrf/
├── reports/xrd/
└── data/processed/
    ├── samples.csv
    ├── xrf_long.csv
    ├── xrf_wide.csv
    ├── xrd_peaks.csv
    └── xrd_summary.csv
```

## Run locally in VS Code

```bash
cd Rock_Dashboard_Project
pip install -r requirements.txt
streamlit run app.py
```

## Run in Google Colab

1. Open `RockDashboard_Colab.ipynb` in Google Colab.
2. Upload `Rock_Dashboard_Project.zip` when the notebook asks for it.
3. Run all cells.
4. The notebook will start Streamlit and create a public temporary link using localtunnel.

## Important scientific note

The dashboard uses values extracted from the supplied XRF reports and displays them as reported elemental percentages. Some high-value signals such as Au, Ta, Pt, As and rare-earth elements should be treated as screening values until verified through calibrated laboratory geochemistry and mineralogical confirmation. The supplied XRD reports contain peak lists but no filled phase-identification table, so the dashboard visualizes peaks and does not claim definitive mineral phase identification.
