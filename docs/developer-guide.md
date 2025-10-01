# Recon & Close Studio – Developer Guide

_Last updated: September 30, 2025_

## 1. Purpose & scope
Recon & Close Studio is a Vite-powered single-page application that demonstrates an integrated finance operations dashboard. It aggregates reconciliation KPIs, month-end close checklists, exception management, and a 13-week cash forecast. This guide documents the technical architecture, development workflow, and extension points to help engineers maintain and evolve the application.

## 2. System architecture

### 2.1 High-level overview
- **Frontend:** Vite + vanilla ES module (`src/main.js`) with Chart.js for visualization and JSZip for client-side export bundling.
- **Assets:** Static CSV/PNG assets hosted under `public/data`, exposed at runtime via the Vite dev server or production bundle.
- **Data model:** Demo dataset stored locally in `src/data/appData.json` and mirrored CSVs for download.
- **Tooling:** Optional Python scripts (`tools/python/`) generate or refresh seed data.

There is no backend service—data transformations and exports run entirely in the browser.

### 2.2 Module boundaries
```
src/
├── data/appData.json        # Canonical in-app dataset
├── main.js                  # Bootstraps UI, manages state, renders chart
├── style.css                # Design system, layout rules, design toggle palettes
└── utils/formatters.js      # Shared currency/date/status formatting utilities
```

## 3. Runtime flow
1. `index.html` loads `src/main.js` as an ES module and sets `body[data-design="design1"]` as the default theme.
2. `init()` (defined in `main.js`) runs on `DOMContentLoaded`, invoking:
   - `setupDesignSwitcher()` to apply the persisted theme and register toggle listeners.
   - `setupNavigationToggle()` to wire responsive navigation behavior.
   - `populateDashboardKpis()`, `loadReconciliationData()`, `loadCloseChecklistData()`, and `loadCashForecastData()` to hydrate the DOM from `appData.json`.
   - `renderCashForecastChart()` to draw the Chart.js line chart with the active design palette.
   - `initializeEventListeners()` plus helper functions (forecast scenario sliders, CSV exports, notifications).
3. User interactions (navigation tabs, filter buttons, scenario sliders, export buttons) are delegated via discrete handlers that manipulate DOM nodes and `currentForecast` state.
4. Chart updates reuse a singleton Chart.js instance. `refreshChartTheme()` rethemes the chart when the design toggle changes.

## 4. Styling & theming
- `src/style.css` defines a token-based design system (CSS custom properties) for colors, typography, spacing, and states.
- Responsive behavior: media queries at `1024px`, `768px`, and `600px` control grid layouts, navigation collapse, and mobile spacing.
- **Design toggle:**
  - `body[data-design]` switches between `design1` (original warm palette) and `design2` (glassmorphism neon palette).
  - Each design overrides CSS variables and component-specific styling (navigation, cards, status badges, controls).
  - Toggle buttons (`.design-switcher__button`) update `aria-pressed`; selection persists in `localStorage` under `recon-close-studio:design-style`.

## 5. Data model & state management
- `appData.json` contains:
  - `reconciliation_results`: deterministic/fuzzy match counts, table rows, and exception entries.
  - `close_checklist`: close task metadata (phase, owner, status, automation tagging).
  - `cash_forecast`: 13 weekly projections with `opening_cash`, `closing_cash`, `net_flow`, `status`.
  - `kpis`: top-level dashboard metrics.
- In-memory state:
  - `baseForecast` & `currentForecast` (cloned arrays) support scenario analysis adjustments.
  - `currentFilter` tracks close checklist filters.
  - `cashForecastChart` stores the Chart.js instance for reuse.
  - `activeDesign` caches the UI theme.

## 6. Key functions (developer reference)
- **Navigation & layout**
  - `setupNavigationToggle()` – syncs the nav drawer with media queries and the hamburger toggle.
  - `initializeNavigation()` – tabs between dashboard sections; collapses nav on mobile after selection.
- **Data rendering**
  - `populateDashboardKpis()` – maps `kpis` and reconciliation rollups to the dashboard tiles.
  - `loadReconciliationData()` – injects matches and exceptions into tables.
  - `loadCloseChecklistData()` – populates checklist rows, assigning status/priority CSS classes.
  - `updateCloseProgress()` – calculates bar widths per close phase.
  - `loadCashForecastData()` – hydrates the weekly forecast table.
- **Interactivity**
  - `initializeEventListeners()` – registers filter buttons, scenario sliders, CSV exports, and notifications.
  - `filterChecklist()` – applies row-level filtering (all, critical, in-progress, pending).
  - `updateForecast()` – recalculates `currentForecast` based on slider inputs.
  - `recalculateForecast()` – implements the scenario math (collection days, spend growth, one-offs).
- **Theming & charting**
  - `setupDesignSwitcher()` / `applyDesign()` – manage design toggling, persistence, and button state.
  - `getChartTheme()` / `refreshChartTheme()` – derive palette tokens for Chart.js.
  - `renderCashForecastChart()` – instantiate/update the chart and custom warning line plugin.
- **Exports**
  - `exportControllerPack()` – bundles selected CSV assets with JSZip and triggers browser download.
  - `exportData()` / `downloadReport()` – download helper wrappers.
  - `fetchTextAsset()` – fetches CSV strings before zipping.
  - `triggerDownload()` – unified anchor-based file download logic.
- **UX helpers**
  - `showNotification()` – transient toast banner (positioned top-right).
  - `preventTextSelection()` – disables accidental selection while dragging sliders.

## 7. Build & deployment
- Commands:
  - `npm install` – install dependencies.
  - `npm run dev` – development server with HMR at `http://localhost:5173`.
  - `npm run build` – production bundle in `dist/`.
  - `npm run preview` – serve built assets for smoke testing.
- Output: Vite bundles `index.html`, assets, and hashed JS/CSS in `dist/assets/`.
- Deployment: Any static hosting (e.g., Netlify, Vercel, S3 + CloudFront). Ensure `public/data` contents are included.

## 8. Dependencies & versions
- **Runtime:**
  - `chart.js@^4.4.4`
  - `jszip@^3.10.1`
- **Build tooling:**
  - `vite@^5.3.3`
- **Polyfills:** All modern evergreen browsers are supported; no IE11 support.

## 9. Testing & quality considerations
- Automated tests are not yet configured. Recommended next steps:
  - Add ESLint + Prettier for linting/formatting.
  - Introduce Vitest for unit tests (formatters, forecast recalculation).
  - Use Playwright or Cypress for end-to-end coverage (navigation, downloads, design toggle).
- Manual testing checklist:
  - Verify nav toggle across breakpoints.
  - Confirm design toggle persistence and chart retheme.
  - Test CSV downloads and controller pack zip contents.
  - Exercise scenario sliders (edge inputs, negative values).

## 10. Accessibility & internationalization
- Navigation toggle uses `aria-controls` and `aria-expanded` attributes.
- Toast notifications are visual only; consider adding `role="status"` and focus management for screen readers.
- Currency/date formatting is US-centric (`en-US` locale, USD). For internationalization, inject locale codes or extend formatter utilities.

## 11. Security & data privacy
- This is a client-only demo: no authentication, no external data transmission beyond fetching local assets.
- Ensure static hosting uses HTTPS; CSV downloads rely on same-origin policy.
- When enabling real uploads, sanitize input and restrict file types.

## 12. Extensibility guide
- **Data integration:** Replace `appData.json` with API calls; convert load functions to async fetches.
- **Design system:** Move CSS variables into a theming module or CSS-in-JS solution to scale beyond two designs.
- **State management:** For more complex workflows, adopt a formal state store (e.g., Redux Toolkit, Zustand).
- **Modularity:** Split `main.js` into feature modules (dashboard, reconciliation, close management, forecasting) to reduce file size and improve testability.
- **Exports:** Extend `DATA_PATHS` with API endpoints or signed URLs instead of static CSVs.

## 13. Tooling for data regeneration
- Python scripts in `tools/python/` can regenerate demo datasets.
  - Run with Python 3.10+ (virtual environment recommended).
  - Generated CSVs land in the project root; manually move or script copying into `public/data`.
- `chart_script.py` uses Plotly to export `cash_forecast.png`/`.svg` reference imagery.

## 14. Environment & configuration
- No environment variables are required.
- Design selection persists in `localStorage`; clear it via browser dev tools if styles become unsynced.
- To reset forecast scenario sliders programmatically, call `applyDesign()` followed by `loadCashForecastData()` and `renderCashForecastChart()`.

## 15. File tree (expanded)
```
├── index.html
├── package.json
├── package-lock.json
├── public/
│   └── data/
│       ├── 13_week_cash_forecast.csv
│       ├── cash_forecast.{png,svg}
│       ├── cash_forecast_summary.csv
│       ├── close_status_tracker.csv
│       ├── demo_bank_statement.csv
│       ├── demo_gl_export.csv
│       ├── demo_reconciliation_exceptions.csv
│       ├── demo_reconciliation_matches.csv
│       ├── financial_close_checklist.csv
│       ├── reconciliation_exceptions.csv
│       └── reconciliation_summary.csv
├── src/
│   ├── data/appData.json
│   ├── main.js
│   ├── style.css
│   └── utils/formatters.js
├── tools/
│   └── python/
│       ├── chart_script.py
│       └── script_*.py
├── dist/ (generated)
└── docs/
    └── developer-guide.md
```

## 16. Known limitations & backlog
- Single JS entry point (`main.js`) ~600 LOC—refactor into modules.
- Toasts lack focus management and do not expose ARIA live regions.
- Forecast recalculation is linear and simplistic; consider integrating real models.
- CSV downloads are static and do not reflect scenario adjustments.

## 17. Support & ownership
- Document primary maintainer(s) and escalation channel in your organization’s knowledge base.
- Track issues and enhancements in the corresponding GitHub repository or project board.

---
For business-facing guidance, refer to `docs/user-guide.md`.
