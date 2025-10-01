# Recon & Close Studio – Business User Guide

_Last updated: September 30, 2025_

## 1. What is Recon & Close Studio?
Recon & Close Studio is an interactive dashboard designed to help finance and accounting teams monitor reconciliation progress, manage close checklists, review exceptions, and forecast cash position. It is a demo environment populated with sample data so you can explore the end-to-end experience without connecting to live systems.

## 2. Getting started
1. **Open the application** using the URL or desktop shortcut provided by your administrator.
2. The page loads with the **Dashboard** tab visible and the **Design 1** visual style applied. You can switch to **Design 2** at any time using the design toggle in the upper-right corner.
3. Use the navigation buttons (Dashboard, Reconciliation, Close Management, Cash Forecast, Reports) to explore each workspace area.

## 3. Navigation essentials
- **Header actions**
  - **Export Controller Pack** – instantly download a ZIP folder containing the core CSV reports.
  - **Settings** – placeholder for future configuration (currently displays an informational message).
  - **Design 1 / Design 2 toggle** – switches between two visual styles; your selection is remembered for the next visit.
- **Navigation bar**
  - Click a section to reveal its content. On tablets and phones, use the "Menu" hamburger button to show or hide the navigation.

## 4. Feature overview by tab
### 4.1 Dashboard
- **Key Metrics** – Snapshot of match rate, close progress, current cash, and days remaining. These values update automatically from the sample dataset.
- **Recent Activity** – Highlights notable operational events (e.g., reconciliations completed, alerts).
- **Cash Forecast Preview** – Static preview image of the 13-week cash outlook.

### 4.2 Reconciliation
- **Upload Files** – Demonstrates where bank statements, GL exports, and chart of accounts mappings would be uploaded in production (inputs are read-only in the demo).
- **Matching Results** – Table listing confirmed deterministic matches with confidence percentages.
- **Exceptions Requiring Review** – Table summarizing unmatched items, the cause, and recommended next steps.
- **Quick actions** – Buttons along the top allow you to export matches or exceptions to CSV.

### 4.3 Close Management
- **Close Progress Overview** – Visual progress bars for each close phase (Pre-Close, Day 1-5, Final Review).
- **Close Checklist** – Filterable table showing current status, owner, priority, estimated hours, and automation level for each task.
- **Filters** – Focus on Critical, In Progress, Pending, or show All tasks.
- **Export Checklist** – Download the current checklist as CSV.

### 4.4 Cash Forecast
- **Interactive Chart** – 13-week cash flow chart. Hover to view weekly balances. A dotted warning line marks the $50K threshold.
- **Weekly Breakdown Table** – Detailed view of opening cash, net flow, closing cash, and status (Safe / Warning / Critical).
- **Scenario Analysis** – Adjust sliders/inputs for Collection Days, Spend Growth %, and One-off Amount, then click **Update Forecast** to see the impact on the chart and table.
- **Export Forecast** – Download the baseline forecast in CSV format.

### 4.5 Reports
- Curated list of downloadable artifacts:
  - **Reconciliation Summary**
  - **Journal Entry Proposals**
  - **Close Checklist**
  - **Cash Forecast**
- Use individual **Download CSV** buttons or the **Generate Complete Controller Pack** button for a ZIP bundle.

## 5. Switching designs
- Find the **Design 1 / Design 2** toggle in the header.
- Click to switch styles; the active design button appears highlighted.
- The selection is stored in your browser, so the app will reopen with your preferred design.

## 6. Working with exports
- All export buttons trigger immediate downloads. Files are generated on-the-fly in your browser with sample data.
- The controller pack ZIP includes: `reconciliation_matches.csv`, `reconciliation_exceptions.csv`, `financial_close_checklist.csv`, `13_week_cash_forecast.csv`, and `cash_forecast_summary.csv`.
- Files download to your browser’s default download folder. Move or rename them as needed.

## 7. Scenario tips (Cash Forecast)
- **Collection Days** – Lower values simulate faster customer payments (increase cash earlier).
- **Spend Growth %** – Negative values reduce spending; positive values increase it.
- **One-off Amount** – Apply an immediate adjustment (e.g., expected infusion or large payment).
- After adjusting controls, press **Update Forecast**; the chart and table refresh instantly, and a toast notification confirms the change.

## 8. Troubleshooting
| Issue | Possible cause | Resolution |
|-------|----------------|-----------|
| Navigation menu not visible on mobile | Menu collapsed | Tap the **Menu** button to expand | 
| Download did not start | Browser blocked pop-ups | Allow downloads/pop-ups for this site and try again |
| Design toggle didn’t change colors | Cached theme or disabled local storage | Refresh the page; ensure your browser allows local storage |
| Chart looks empty after scenario changes | Extreme input values | Reset sliders to default (Collection Days 35, Spend Growth 5%, One-off 0) and click **Update Forecast** |
| Toast notification stays on screen | Slow animation | It auto-hides in 3 seconds; refresh if it persists |

## 9. Frequently asked questions
- **Q:** Can I upload my own CSV files?
  - **A:** Not in this demo. Upload inputs show the intended workflow, but files are not processed.
- **Q:** Do scenario changes alter the files I download?
  - **A:** Downloads always include the baseline data. Scenario adjustments affect your on-screen analysis only.
- **Q:** Will my settings persist?
  - **A:** The design choice persists. Other settings (filters, sliders) reset when you reload the page.

## 10. Glossary
- **Deterministic match:** A transaction pair matched with 100% confidence (exact reference or amount).
- **Exception:** Unmatched bank or GL transaction requiring manual review.
- **Controller Pack:** Bundle of reconciliation, close checklist, and cash forecast reports supplied to the controller each close cycle.
- **Scenario analysis:** Testing “what-if” changes to cash flow assumptions.

## 11. Support contacts
- For product feedback, feature requests, or data updates, reach out to the finance systems team or the project owner listed in your internal directory.
- Share bug reports with screenshots, browser version, and steps to reproduce.

---
For deeper technical details or contribution guidelines, refer to the companion `docs/developer-guide.md`.
