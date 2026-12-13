DeltaRain full project CSV archive
Coverage scaffold: 2026-12-07 through 2026-12-13
Districts: Thanjavur, Tiruvarur, Mayiladuthurai, Nagapattinam

Files:
1) delta_rain_full_archive_2026-12-07_to_2026-12-13.csv
   - Starts with the required project columns: date, station, district, rain_mm.
   - Adds source/provenance and verification fields.
   - Contains one district-day row for each of the 4 districts × 7 dates.
   - Empty rain_mm means no verified measurement is currently available.
   - Do not convert empty values to zero or treat them as under 10 mm.

2) district_rain_gap_summary_2026-12-07_to_2026-12-13.csv
   - One row per district per date.
   - Rain-gap values are intentionally blank because a verified seven-day station archive
     and a verified latest >=10 mm observation are not yet available.

Important data-integrity note:
The weekly IMD PDF available in the previous work had conflicting extracted-text and
rendered-page dates. The dated daily PDF binary was also not successfully archived.
Therefore, this package is a complete 28-row archive scaffold, not a verified rainfall
dataset. Populate station and rain_mm only after reading the original IMD PDF and
checking at least 10 extracted rows by hand. For a district-day with no station >=1 cm
in a valid report, use a separate explicit status such as "no_station_ge_10mm_listed";
do not enter numeric zero.

Rainfall unit:
The project's rain_mm field is millimetres. Convert reported centimetres using:
rain_mm = rain_cm * 10.

Useful-rain threshold:
>= 10 mm (1 cm), as an operational project threshold based on the brief's report.
The reported farmer statement about rain every 10 days is not a universal scientific
irrigation rule.
