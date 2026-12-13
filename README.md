# DeltaRain — complete VS Code project

A beginner-friendly prototype for monitoring qualifying rainfall records for four Cauvery delta districts: Thanjavur, Tiruvarur, Mayiladuthurai and Nagapattinam.

## QUICK START (Windows + VS Code)

1. Extract this ZIP to a normal folder (for example Desktop\DeltaRain).
2. Open VS Code → File → Open Folder → select the extracted `DeltaRain_GitHub_Ready` folder.
3. Open the VS Code terminal: Terminal → New Terminal.
4. Run `setup_windows.bat` once. It creates a virtual environment and installs the Python dependency.
5. Run `run_tests.bat` to run the parser tests.
6. Run `run_dashboard.bat` to launch the website. It opens at http://localhost:8000. Keep the terminal window running while you show the dashboard. Press Ctrl+C to stop the server.

You can also double-click `run_dashboard.bat` from File Explorer after setup.

## What each part does

- `extract_rainfall.py` — extracts station observations from an IMD Chennai weekly rainfall PDF into CSV.
- `test_parser.py` — unit tests for the parser.
- `requirements.txt` — Python dependency list (`pdfplumber`).
- `data/` — current CSV archive scaffold, district summary scaffold, and 10-row manual-check template.
- `dashboard/index.html` — browser dashboard.
- `dashboard/delta_rain_by_station.csv` — CSV loaded by the dashboard by default.
- `DeltaRain_Excel_Workbook.xlsx` — Excel workbook with START_HERE, Raw_Rainfall_Data, District_Gap_Summary, Manual_10_Row_Check, and Column_Guide sheets.

## Extract rainfall from an official PDF

Download the correct official IMD Chennai weekly rainfall PDF and save it in the `data` folder. Check that the report dates and pages are correct. Then run this command in the VS Code terminal from the project root (replace the filename):

```powershell
.venv\Scripts\python.exe extract_rainfall.py "data\YOUR_IMD_WEEKLY_REPORT.pdf" --out "dashboard\delta_rain_by_station.csv"
```

The script may print warnings if the PDF text layout is not parsed cleanly. Open the output CSV in Excel and manually compare at least 10 extracted rows against the original PDF. Record the audit in `data/manual_check_10_rows.csv` or the Excel workbook's `Manual_10_Row_Check` sheet before presenting the values as verified.

## Excel workflow

Open `DeltaRain_Excel_Workbook.xlsx` in Microsoft Excel. Start with `START_HERE`. Use `Raw_Rainfall_Data` for records, `Manual_10_Row_Check` for the 10-row source audit, and `District_Gap_Summary` for district/day summary work. The included workbook is a working template, not a completed verified analysis.

## IMPORTANT: current data is not verified

The included 7-day CSV contains 28 district/date scaffold rows with blank rainfall values. They are not real measured rainfall observations. A blank `rain_mm` means unknown/not verified; it does NOT mean zero rainfall or less than 10 mm. No 10-row manual audit has been completed yet. Do not use this scaffold to make irrigation decisions or claim that the project has verified current rainfall.

The dashboard may therefore show no qualifying rainfall observations. That is expected until you load verified records. Do not invent or fill rainfall values just to make the dashboard look populated.

## Rainfall interpretation and limitations

- Project threshold: `rain_mm >= 10` (1 cm).
- The threshold is an operational display threshold from the project brief, not universal irrigation advice.
- A station reading does not represent every field in a district.
- Absence of a listed station is not proof of zero rainfall.
- Use public weather data only; do not add farmers' personal information.
