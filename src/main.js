/**
 * Recon & Close Studio application entry point.
 * This module wires data-driven UI components, handles responsive behavior,
 * and orchestrates exports for the controller pack demo experience.
 */

import './style.css';
import Chart from 'chart.js/auto';
import JSZip from 'jszip';
import appData from './data/appData.json';
import {
  formatCurrency,
  formatDate,
  getStatusClass,
  getPriorityClass,
  getAutomationIcon,
  getCashStatusClass
} from './utils/formatters.js';

let cashForecastChart = null;
let currentFilter = 'all';
const baseForecast = appData.cash_forecast.map((week) => ({ ...week }));
let currentForecast = baseForecast.map((week) => ({ ...week }));

/**
 * Maps export identifiers to the static assets served from /public/data.
 * @type {Record<string, string>}
 */
const DATA_PATHS = {
  matches: '/data/demo_reconciliation_matches.csv',
  exceptions: '/data/demo_reconciliation_exceptions.csv',
  checklist: '/data/financial_close_checklist.csv',
  forecast: '/data/13_week_cash_forecast.csv',
  reconciliation: '/data/reconciliation_summary.csv',
  'journal-entries': '/data/demo_reconciliation_exceptions.csv',
  'close-checklist': '/data/financial_close_checklist.csv',
  'cash-forecast': '/data/cash_forecast_summary.csv'
};

/** Breakpoint (in px) used to switch between desktop and mobile navigation states. */
const NAV_BREAKPOINT = 768;

/** Media query reference for the navigation breakpoint (null in non-browser contexts). */
const navBreakpoint = typeof window !== 'undefined' && window.matchMedia
  ? window.matchMedia(`(min-width: ${NAV_BREAKPOINT}px)`)
  : null;

const DEFAULT_DESIGN = 'design1';
const DESIGN_STORAGE_KEY = 'recon-close-studio:design-style';
const DESIGN_THEMES = {
  design1: {
    chart: {
      lineColor: '#1FB8CD',
      fillColor: 'rgba(31, 184, 205, 0.1)',
      textColor: '#134252',
      legendColor: '#134252',
      gridColor: 'rgba(134, 134, 134, 0.2)',
      tickColor: '#134252',
      warningColor: '#C0152F'
    }
  },
  design2: {
    chart: {
      lineColor: '#7c5cff',
      fillColor: 'rgba(124, 92, 255, 0.28)',
      textColor: '#cbd5f5',
      legendColor: '#cbd5f5',
      gridColor: 'rgba(148, 163, 184, 0.35)',
      tickColor: '#e2e8f0',
      warningColor: '#f97316'
    }
  }
};

let activeDesign = DEFAULT_DESIGN;
let designButtons = [];

/**
 * Update the navigation container and toggle button to reflect an expanded or
 * collapsed state.
 *
 * @param {boolean} expanded - Whether the navigation should be displayed.
 */
function setNavExpanded(expanded) {
  const nav = document.getElementById('appNav');
  const toggle = document.getElementById('navToggle');

  if (!nav || !toggle) {
    return;
  }

  nav.dataset.open = expanded ? 'true' : 'false';
  toggle.setAttribute('aria-expanded', String(expanded));
  toggle.setAttribute(
    'aria-label',
    expanded ? 'Collapse navigation menu' : 'Expand navigation menu'
  );
}

/**
 * Configure the responsive navigation toggle, including resize listeners
 * tied to the desktop/mobile breakpoint.
 */
function setupNavigationToggle() {
  const nav = document.getElementById('appNav');
  const toggle = document.getElementById('navToggle');

  if (!nav || !toggle) {
    return;
  }

  const syncToBreakpoint = (matches) => {
    setNavExpanded(matches);
  };

  if (navBreakpoint) {
    const handleBreakpointChange = (event) => syncToBreakpoint(event.matches);

    if (typeof navBreakpoint.addEventListener === 'function') {
      navBreakpoint.addEventListener('change', handleBreakpointChange);
    } else if (typeof navBreakpoint.addListener === 'function') {
      navBreakpoint.addListener(handleBreakpointChange);
    }

    syncToBreakpoint(navBreakpoint.matches);
  } else {
    setNavExpanded(true);
  }

  toggle.addEventListener('click', () => {
    const isExpanded = nav.dataset.open === 'true';
    setNavExpanded(!isExpanded);
  });
}

function getChartTheme(design = activeDesign) {
  return DESIGN_THEMES[design]?.chart ?? DESIGN_THEMES[DEFAULT_DESIGN].chart;
}

function refreshChartTheme() {
  if (!cashForecastChart) {
    return;
  }

  const theme = getChartTheme();
  const [dataset] = cashForecastChart.data.datasets;
  if (dataset) {
    dataset.borderColor = theme.lineColor;
    dataset.backgroundColor = theme.fillColor;
    dataset.pointBackgroundColor = theme.lineColor;
    dataset.pointBorderColor = theme.lineColor;
  }

  const { options } = cashForecastChart;
  if (options?.plugins) {
    options.plugins.title = {
      ...(options.plugins.title ?? {}),
      color: theme.textColor
    };

    if (options.plugins.legend?.labels) {
      options.plugins.legend.labels.color = theme.legendColor;
    }

    options.plugins.warningLine = {
      value: options.plugins.warningLine?.value ?? 50,
      label: options.plugins.warningLine?.label ?? '$50k Warning Threshold',
      color: theme.warningColor,
      labelColor: theme.warningColor
    };
  }

  if (options?.scales) {
    if (options.scales.y) {
      options.scales.y.title = {
        ...(options.scales.y.title ?? {}),
        color: theme.textColor
      };
      options.scales.y.grid = {
        ...(options.scales.y.grid ?? {}),
        color: theme.gridColor
      };
      options.scales.y.ticks = {
        ...(options.scales.y.ticks ?? {}),
        color: theme.tickColor
      };
    }

    if (options.scales.x) {
      options.scales.x.title = {
        ...(options.scales.x.title ?? {}),
        color: theme.textColor
      };
      options.scales.x.grid = {
        ...(options.scales.x.grid ?? {}),
        color: theme.gridColor
      };
      options.scales.x.ticks = {
        ...(options.scales.x.ticks ?? {}),
        color: theme.tickColor
      };
    }
  }

  cashForecastChart.update('none');
}

function setupDesignSwitcher() {
  if (typeof document === 'undefined') {
    return;
  }

  designButtons = Array.from(document.querySelectorAll('[data-design-option]'));
  const initialDesign = getStoredDesign();

  applyDesign(initialDesign, { persist: false });

  if (!designButtons.length) {
    return;
  }

  designButtons.forEach((button) => {
    button.addEventListener('click', () => {
      const nextDesign = button.getAttribute('data-design-option');
      applyDesign(nextDesign);
    });
  });
}

function applyDesign(design, { updateControls = true, persist = true } = {}) {
  const normalizedDesign = DESIGN_THEMES[design] ? design : DEFAULT_DESIGN;
  activeDesign = normalizedDesign;

  if (typeof document !== 'undefined' && document.body) {
    document.body.setAttribute('data-design', normalizedDesign);
  }

  if (persist && typeof window !== 'undefined' && window.localStorage) {
    window.localStorage.setItem(DESIGN_STORAGE_KEY, normalizedDesign);
  }

  if (updateControls) {
    syncDesignButtons(normalizedDesign);
  }

  refreshChartTheme();
}

function getStoredDesign() {
  if (typeof window === 'undefined' || !window.localStorage) {
    return DEFAULT_DESIGN;
  }

  const stored = window.localStorage.getItem(DESIGN_STORAGE_KEY);
  return stored && DESIGN_THEMES[stored] ? stored : DEFAULT_DESIGN;
}

function syncDesignButtons(design) {
  if (!designButtons.length) {
    designButtons = Array.from(document.querySelectorAll('[data-design-option]'));
  }

  designButtons.forEach((button) => {
    const option = button.getAttribute('data-design-option');
    const isActive = option === design;
    button.setAttribute('aria-pressed', String(isActive));
  });
}

/**
 * Bootstraps the application once the DOM is interactive.
 */
function init() {
  setupDesignSwitcher();
  setupNavigationToggle();
  populateDashboardKpis();
  initializeNavigation();
  loadReconciliationData();
  loadCloseChecklistData();
  loadCashForecastData();
  renderCashForecastChart();
  initializeEventListeners();
  preventTextSelection();
}

document.readyState === 'loading'
  ? document.addEventListener('DOMContentLoaded', init)
  : init();

/**
 * Wire navigation buttons to tab content panels and manage active state.
 */
function initializeNavigation() {
  const navItems = document.querySelectorAll('.nav-item');
  const tabContents = document.querySelectorAll('.tab-content');

  navItems.forEach((item) => {
    item.addEventListener('click', function navigate() {
      const targetTab = this.getAttribute('data-tab');
      if (!targetTab) return;

      navItems.forEach((nav) => nav.classList.remove('active'));
      this.classList.add('active');

      tabContents.forEach((tab) => tab.classList.remove('active'));
      const target = document.getElementById(targetTab);
      target?.classList.add('active');

      if (targetTab === 'cash-forecast') {
        renderCashForecastChart();
      }

      const shouldCollapseNav = navBreakpoint
        ? !navBreakpoint.matches
        : typeof window !== 'undefined' && window.innerWidth < NAV_BREAKPOINT;

      if (shouldCollapseNav) {
        setNavExpanded(false);
      }
    });
  });
}

function populateDashboardKpis() {
  const { reconciliation_results, kpis } = appData;
  const deterministicCount = document.getElementById('match-count-deterministic');
  const fuzzyCount = document.getElementById('match-count-fuzzy');
  const exceptionCount = document.getElementById('match-count-exceptions');

  deterministicCount && (deterministicCount.textContent = reconciliation_results.deterministic_matches);
  fuzzyCount && (fuzzyCount.textContent = reconciliation_results.fuzzy_matches);
  exceptionCount && (exceptionCount.textContent = reconciliation_results.exception_count ?? reconciliation_results.exceptions?.length ?? 0);

  const matchRateLabel = document.getElementById('kpi-match-rate-label');
  const matchRateValue = document.getElementById('kpi-match-rate-value');
  const matchExceptions = document.getElementById('kpi-exceptions');

  if (matchRateLabel) matchRateLabel.textContent = `${kpis.match_rate.toFixed(1)}%`;
  if (matchRateValue) matchRateValue.textContent = `${reconciliation_results.deterministic_matches} of ${reconciliation_results.total_transactions} transactions`;
  if (matchExceptions) matchExceptions.textContent = `${kpis.exceptions_pending} exceptions pending`;

  const closeProgressLabel = document.getElementById('kpi-close-progress-label');
  const closeProgressValue = document.getElementById('kpi-close-progress-value');
  const closeProgressSubtitle = document.getElementById('kpi-close-progress-subtitle');

  if (closeProgressLabel) closeProgressLabel.textContent = `${kpis.close_progress}%`;
  if (closeProgressValue) closeProgressValue.textContent = `${Math.round(kpis.close_progress / 100 * appData.close_checklist.length)} of ${appData.close_checklist.length} tasks`;
  if (closeProgressSubtitle) closeProgressSubtitle.textContent = `${appData.close_checklist.length - Math.round(kpis.close_progress / 100 * appData.close_checklist.length)} tasks remaining`;

  const currentCashLabel = document.getElementById('kpi-current-cash-label');
  const currentCashValue = document.getElementById('kpi-current-cash-value');
  const liquidityWarnings = document.getElementById('kpi-liquidity-warnings');

  if (currentCashLabel) currentCashLabel.textContent = formatCurrency(kpis.current_cash);
  if (currentCashValue) currentCashValue.textContent = 'Operating Account';
  if (liquidityWarnings) liquidityWarnings.textContent = `${kpis.liquidity_warnings} liquidity warnings`;

  const daysToCloseLabel = document.getElementById('kpi-days-to-close-label');
  const daysToCloseValue = document.getElementById('kpi-days-to-close-value');
  const daysToCloseSubtitle = document.getElementById('kpi-days-to-close-subtitle');

  if (daysToCloseLabel) daysToCloseLabel.textContent = `${kpis.days_to_close} days`;
  if (daysToCloseValue) daysToCloseValue.textContent = kpis.days_to_close <= 2 ? 'On Track' : 'Behind Schedule';
  if (daysToCloseSubtitle) daysToCloseSubtitle.textContent = 'Target: Day 5';
}

function loadReconciliationData() {
  const matchesTableBody = document.getElementById('matchesTableBody');
  const exceptionsTableBody = document.getElementById('exceptionsTableBody');
  if (!matchesTableBody || !exceptionsTableBody) return;

  matchesTableBody.innerHTML = '';
  exceptionsTableBody.innerHTML = '';

  appData.reconciliation_results.matches.forEach((match) => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td>${formatDate(match.date)}</td>
      <td>${formatCurrency(match.amount)}</td>
      <td>${match.bank_desc}</td>
      <td>${match.gl_desc}</td>
      <td><span class="status status--success">${match.confidence}%</span></td>
    `;
    matchesTableBody.appendChild(row);
  });

  appData.reconciliation_results.exceptions.forEach((exception) => {
    const row = document.createElement('tr');
    const typeClass = exception.type === 'bank_unmatched' ? 'status--warning' : 'status--info';
    const typeText = exception.type === 'bank_unmatched' ? 'Bank Only' : 'GL Only';

    row.innerHTML = `
      <td><span class="status ${typeClass}">${typeText}</span></td>
      <td>${formatCurrency(exception.amount)}</td>
      <td>${exception.description}</td>
      <td>${exception.reason}</td>
      <td>${exception.action}</td>
    `;
    exceptionsTableBody.appendChild(row);
  });
}

function loadCloseChecklistData() {
  const checklistTableBody = document.getElementById('checklistTableBody');
  if (!checklistTableBody) return;

  checklistTableBody.innerHTML = '';

  appData.close_checklist.forEach((task) => {
    const row = document.createElement('tr');
    const statusClass = getStatusClass(task.status);
    const priorityClass = getPriorityClass(task.priority);
    const automationIcon = getAutomationIcon(task.automation);

    row.innerHTML = `
      <td><span class="status-badge ${statusClass}">${task.status}</span></td>
      <td>${task.task}</td>
      <td>${task.owner}</td>
      <td>${task.phase}</td>
      <td><span class="status ${priorityClass}">${task.priority}</span></td>
      <td>${task.hours}h</td>
      <td><span class="automation-icon ${automationIcon.className}">${automationIcon.icon} ${task.automation}</span></td>
    `;

    row.dataset.status = task.status.toLowerCase().replace(' ', '-');
    row.dataset.priority = task.priority.toLowerCase();
    row.dataset.phase = task.phase.toLowerCase();

    checklistTableBody.appendChild(row);
  });

  updateCloseProgress();
}

function updateCloseProgress() {
  const checklist = appData.close_checklist;
  const phaseBuckets = {
    'pre-close': (task) => task.phase.toLowerCase().includes('pre-close'),
    'day-1-5': (task) => task.phase.toLowerCase().startsWith('day'),
    'final-review': (task) => task.phase.toLowerCase().includes('final review')
  };

  Object.entries(phaseBuckets).forEach(([key, predicate]) => {
    const tasks = checklist.filter(predicate);
    const completed = tasks.filter((task) => task.status.toLowerCase() === 'complete').length;
    const total = tasks.length || 1;
    const percentage = Math.round((completed / total) * 100);

    const bar = document.querySelector(`[data-progress-bar="${key}"]`);
    const text = document.querySelector(`[data-progress-text="${key}"]`);

    if (bar) bar.style.width = `${percentage}%`;
    if (text) text.textContent = `${completed}/${total} tasks`;
  });
}

function loadCashForecastData() {
  const forecastTableBody = document.getElementById('forecastTableBody');
  if (!forecastTableBody) return;

  forecastTableBody.innerHTML = '';

  currentForecast.forEach((week) => {
    const row = document.createElement('tr');
    const netFlowClass = week.net_flow >= 0 ? 'text-success' : 'text-error';
    const statusClass = getCashStatusClass(week.status);

    row.innerHTML = `
      <td>Week ${week.week}</td>
      <td>${week.period}</td>
      <td>${formatCurrency(week.opening_cash)}</td>
      <td class="${netFlowClass}">${formatCurrency(week.net_flow)}</td>
      <td>${formatCurrency(week.closing_cash)}</td>
      <td><span class="status ${statusClass}">${week.status.toUpperCase()}</span></td>
    `;

    forecastTableBody.appendChild(row);
  });
}

function renderCashForecastChart() {
  const canvas = document.getElementById('cashForecastChart');
  if (!canvas) return;

  const weeks = currentForecast.map((week) => `Week ${week.week}`);
  const cashData = currentForecast.map((week) => week.closing_cash / 1000);
  const theme = getChartTheme();

  if (cashForecastChart) {
    cashForecastChart.data.labels = weeks;
    cashForecastChart.data.datasets[0].data = cashData;
    refreshChartTheme();
    cashForecastChart.update();
    return;
  }

  const warningLinePlugin = {
    id: 'warningLine',
    beforeDraw: (chart) => {
      const pluginOptions = chart.options.plugins?.warningLine ?? {};
      const warningValue = pluginOptions.value ?? 50;
      if (!Number.isFinite(warningValue)) {
        return;
      }

      const yScale = chart.scales.y;
      if (!yScale) {
        return;
      }

      const y = yScale.getPixelForValue(warningValue);
      const { top, bottom, left, right } = chart.chartArea ?? {};
      if (!Number.isFinite(y) || y < top || y > bottom) {
        return;
      }

      const strokeColor = pluginOptions.color ?? '#C0152F';
      const label = pluginOptions.label ?? '$50k Warning Threshold';
      const labelColor = pluginOptions.labelColor ?? strokeColor;

      const ctx = chart.ctx;
      ctx.save();
      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = 2;
      ctx.setLineDash(pluginOptions.lineDash ?? [5, 5]);
      ctx.beginPath();
      ctx.moveTo(left, y);
      ctx.lineTo(right, y);
      ctx.stroke();

      ctx.fillStyle = labelColor;
      ctx.font = pluginOptions.labelFont ?? '12px sans-serif';
      ctx.fillText(label, left + 10, y - 5);
      ctx.restore();
    }
  };

  cashForecastChart = new Chart(canvas, {
    type: 'line',
    data: {
      labels: weeks,
      datasets: [
        {
          label: 'Cash Balance ($k)',
          data: cashData,
          borderColor: theme.lineColor,
          backgroundColor: theme.fillColor,
          borderWidth: 3,
          pointBackgroundColor: theme.lineColor,
          pointBorderColor: theme.lineColor,
          pointRadius: 6,
          pointHoverRadius: 8,
          fill: true,
          tension: 0.1
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        title: {
          display: true,
          text: '13-Week Cash Flow Forecast',
          color: theme.textColor,
          font: {
            size: 16,
            weight: 'bold'
          }
        },
        legend: {
          display: true,
          position: 'top',
          labels: {
            color: theme.legendColor
          }
        },
        warningLine: {
          value: 50,
          color: theme.warningColor,
          labelColor: theme.warningColor,
          label: '$50k Warning Threshold'
        }
      },
      scales: {
        y: {
          title: {
            display: true,
            text: 'Cash Balance ($k)',
            color: theme.textColor
          },
          grid: {
            color: theme.gridColor
          },
          ticks: {
            color: theme.tickColor,
            callback: (value) => `$${value}k`
          }
        },
        x: {
          title: {
            display: true,
            text: 'Week',
            color: theme.textColor
          },
          grid: {
            color: theme.gridColor
          },
          ticks: {
            color: theme.tickColor
          }
        }
      }
    },
    plugins: [warningLinePlugin]
  });
}

function initializeEventListeners() {
  const filterButtons = document.querySelectorAll('.filter-btn');
  filterButtons.forEach((btn) => {
    btn.addEventListener('click', function handleFilter() {
      filterButtons.forEach((b) => b.classList.remove('active'));
      this.classList.add('active');
      currentFilter = this.getAttribute('data-filter') ?? 'all';
      filterChecklist();
    });
  });

  const sliders = document.querySelectorAll('.scenario-slider');
  sliders.forEach((slider) => {
    const valueTag = document.querySelector(`[data-slider-value="${slider.id}"]`);
    slider.addEventListener('input', () => {
      if (!valueTag) return;
      valueTag.textContent = slider.id === 'spendGrowth' ? `${slider.value}%` : `${slider.value} days`;
    });
  });

  const controllerButtons = [
    document.getElementById('exportBtn'),
    document.getElementById('generateControllerPack')
  ].filter(Boolean);
  controllerButtons.forEach((button) => button.addEventListener('click', exportControllerPack));

  document.getElementById('settingsBtn')?.addEventListener('click', showSettings);
  document.getElementById('processFiles')?.addEventListener('click', processFiles);
  document.getElementById('loadDemo')?.addEventListener('click', loadDemoData);
  document.getElementById('updateForecast')?.addEventListener('click', updateForecast);

  document.getElementById('exportMatches')?.addEventListener('click', () => exportData('matches'));
  document.getElementById('exportExceptions')?.addEventListener('click', () => exportData('exceptions'));
  document.getElementById('exportChecklist')?.addEventListener('click', () => exportData('checklist'));
  document.getElementById('exportForecast')?.addEventListener('click', () => exportData('forecast'));

  const reportButtons = document.querySelectorAll('[data-report]');
  reportButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const reportType = btn.getAttribute('data-report');
      downloadReport(reportType);
    });
  });
}

function filterChecklist() {
  const rows = document.querySelectorAll('#checklistTableBody tr');
  rows.forEach((row) => {
    if (currentFilter === 'all') {
      row.style.display = '';
      return;
    }

    if (currentFilter === 'critical') {
      row.style.display = row.dataset.priority === 'critical' ? '' : 'none';
      return;
    }

    if (currentFilter === 'in-progress') {
      row.style.display = row.dataset.status === 'in-progress' ? '' : 'none';
      return;
    }

    if (currentFilter === 'pending') {
      row.style.display = row.dataset.status === 'not-started' ? '' : 'none';
    }
  });
}

function showSettings() {
  showNotification('Settings panel will be available in the next version. Current configuration is optimized for demo use.');
}

async function exportControllerPack(event) {
  const trigger = event?.currentTarget;
  const buttons = [document.getElementById('exportBtn'), document.getElementById('generateControllerPack')].filter(Boolean);
  buttons.forEach((btn) => {
    btn.textContent = 'Generating...';
    btn.disabled = true;
  });

  try {
    const zip = new JSZip();
    const assets = [
      { path: DATA_PATHS.matches, name: 'reconciliation_matches.csv' },
      { path: DATA_PATHS.exceptions, name: 'reconciliation_exceptions.csv' },
      { path: DATA_PATHS.checklist, name: 'financial_close_checklist.csv' },
      { path: DATA_PATHS.forecast, name: '13_week_cash_forecast.csv' },
      { path: DATA_PATHS['cash-forecast'], name: 'cash_forecast_summary.csv' }
    ];

    await Promise.all(
      assets.map(async ({ path, name }) => {
        const data = await fetchTextAsset(path);
        zip.file(name, data);
      })
    );

    const blob = await zip.generateAsync({ type: 'blob' });
    triggerDownload(blob, 'controller-pack.zip');
    showNotification('Controller Pack exported successfully!');
  } catch (error) {
    console.error('Export failed', error);
    showNotification('Unable to generate controller pack. Please try again.', 'error');
  } finally {
    buttons.forEach((btn) => {
      if (!btn) return;
      btn.textContent = btn.id === 'exportBtn' ? 'Export Controller Pack' : 'Generate Complete Controller Pack';
      btn.disabled = false;
    });
  }
}

function exportData(type) {
  const path = DATA_PATHS[type];
  if (!path) {
    showNotification('Download not available for this dataset yet.', 'warning');
    return;
  }
  triggerDownload(path);
  showNotification(`${toTitleCase(type)} data exported successfully!`);
}

function downloadReport(reportType) {
  if (!reportType) return;
  const path = DATA_PATHS[reportType];
  if (!path) {
    showNotification('Report download is not yet configured.', 'warning');
    return;
  }
  triggerDownload(path);
  showNotification('Report downloaded successfully!');
}

function triggerDownload(resource, filename) {
  if (resource instanceof Blob) {
    const url = URL.createObjectURL(resource);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename ?? 'download';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    return;
  }

  const link = document.createElement('a');
  link.href = resource;
  link.target = '_blank';
  link.download = filename ?? resource.split('/').pop() ?? 'download';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

async function fetchTextAsset(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`Failed to fetch asset: ${path}`);
  }
  return response.text();
}

function processFiles() {
  const btn = document.getElementById('processFiles');
  if (!btn) return;

  const originalText = btn.textContent;
  btn.textContent = 'Processing...';
  btn.disabled = true;

  setTimeout(() => {
    btn.textContent = originalText;
    btn.disabled = false;
    showNotification('Files processed successfully!');
  }, 3000);
}

function loadDemoData() {
  showNotification('Demo data refreshed from packaged CSV files.');
  loadReconciliationData();
  loadCloseChecklistData();
}

function updateForecast() {
  const collectionDaysValue = Number(document.getElementById('collectionDays')?.value ?? 35);
  const spendGrowthValue = Number(document.getElementById('spendGrowth')?.value ?? 5);
  const oneOffAmountValue = Number(document.getElementById('oneOffAmount')?.value ?? 0);

  currentForecast = recalculateForecast({
    collectionDays: collectionDaysValue,
    spendGrowth: spendGrowthValue,
    oneOffAmount: oneOffAmountValue
  });

  loadCashForecastData();
  renderCashForecastChart();
  showNotification(`Forecast updated with collection days ${collectionDaysValue}, spend growth ${spendGrowthValue}% and one-off ${formatCurrency(oneOffAmountValue)}.`);
}

function recalculateForecast({ collectionDays, spendGrowth, oneOffAmount }) {
  const baselineCollectionDays = 35;
  const baselineSpendGrowth = 5;
  let runningBalance = baseForecast[0].opening_cash;

  return baseForecast.map((week, index) => {
    const openingCash = index === 0 ? baseForecast[0].opening_cash : runningBalance;
    const collectionEffect = (baselineCollectionDays - collectionDays) * 0.005 * Math.abs(week.net_flow);
    const spendEffect = (spendGrowth - baselineSpendGrowth) * 0.01 * Math.abs(week.net_flow);

    let netFlow = week.net_flow + collectionEffect - spendEffect;
    if (index === 0) {
      netFlow += oneOffAmount;
    }

    const closingCash = openingCash + netFlow;
    runningBalance = closingCash;
    const status = closingCash >= 50000 ? 'safe' : closingCash >= 0 ? 'warning' : 'critical';

    return {
      ...week,
      opening_cash: Number(openingCash.toFixed(2)),
      net_flow: Number(netFlow.toFixed(2)),
      closing_cash: Number(closingCash.toFixed(2)),
      status
    };
  });
}

function preventTextSelection() {
  const sliders = document.querySelectorAll('.scenario-slider');
  sliders.forEach((slider) => {
    slider.addEventListener('mousedown', () => {
      document.body.style.userSelect = 'none';
      document.body.style.webkitUserSelect = 'none';
    });

    slider.addEventListener('mouseup', () => {
      document.body.style.userSelect = '';
      document.body.style.webkitUserSelect = '';
    });

    slider.addEventListener('mouseleave', () => {
      document.body.style.userSelect = '';
      document.body.style.webkitUserSelect = '';
    });
  });
}

function showNotification(message, variant = 'success') {
  const notification = document.createElement('div');
  const variantColors = {
    success: 'var(--color-success)',
    error: 'var(--color-error)',
    warning: 'var(--color-warning)',
    info: 'var(--color-info)'
  };

  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: ${variantColors[variant] ?? variantColors.success};
    color: white;
    padding: 12px 24px;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    z-index: 1000;
    font-weight: 500;
    transform: translateX(100%);
    transition: transform 0.3s ease;
  `;

  notification.textContent = message;
  document.body.appendChild(notification);

  requestAnimationFrame(() => {
    notification.style.transform = 'translateX(0)';
  });

  setTimeout(() => {
    notification.style.transform = 'translateX(100%)';
    setTimeout(() => notification.remove(), 300);
  }, 3000);
}

function toTitleCase(value) {
  return value
    .replace(/[-_]/g, ' ')
    .split(' ')
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}
