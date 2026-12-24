# Changelog

## 0.2.0

The page reads energy profiles from PERD's file manager. The three operations keep their names, parameters and answers. The page needs perd-worker 0.10.

### Changed

- **The page reads energy profiles**, PERD's shared data type with the time, the demand, the PV output and the EV charging, picked with the **Energy profile** button from the files its user may use. PERD asks for the columns and units on the upload, checks the file and converts the power to kW. The button replaces the upload of CSV and Excel files and the page's own column mapping.
- The time stamps set the resolution instead of the number of rows. Finer steps, quarter hours for example, are averaged.

### Added

- **Result pages.** An analysis and a sizing leave a page in the project's Results with their inputs, figures, charts and tables. It opens without a workspace and can be shared.
- **Save this profile as a file** writes the current profile in the form that the page reads.

## 0.1.0

The first version brings the PV-BESS Analysis and PV-BESS Sizing tabs of the PV-BESS Tool's web app to PERD, on its `pvbess` engine (2.0.0b1).

### Added

- `run_analysis` simulates a year of the battery with or without PV and EV charging, appraises it five ways (PV, BESS by warranty and by SoH-based lifetime, PV+BESS by both lifetimes) and optionally simulates the capacity fade year after year.
- `run_sizing` searches the PV and battery sizes of the largest NPV for a new system, a PV beside an installed battery or a battery beside an installed PV array, and streams its progress before the result.
- `optimize_night_charging` searches the seasonal night-charging shares of the largest BESS NPV.
- A two-tab app page with the web app's data generators, inputs and result views, in the PERD theme.
- The battery-only analysis sends a nominal PV size, because the web app's size of 0 fails in `pvbess` with a division by zero.
