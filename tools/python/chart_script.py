import plotly.graph_objects as go
import plotly.io as pio
import json

# Data from the provided JSON
cash_forecast_data = [
    {"week": 1, "period": "Oct 07-13", "opening_cash": 125000, "closing_cash": 108800, "net_flow": -16200},
    {"week": 2, "period": "Oct 14-20", "opening_cash": 108800, "closing_cash": 96950, "net_flow": -11850},
    {"week": 3, "period": "Oct 21-27", "opening_cash": 96950, "closing_cash": 121430, "net_flow": 24480},
    {"week": 4, "period": "Oct 28-Nov 03", "opening_cash": 121430, "closing_cash": 82350, "net_flow": -39080},
    {"week": 5, "period": "Nov 04-10", "opening_cash": 82350, "closing_cash": 73400, "net_flow": -8950},
    {"week": 6, "period": "Nov 11-17", "opening_cash": 73400, "closing_cash": 55960, "net_flow": -17440},
    {"week": 7, "period": "Nov 18-24", "opening_cash": 55960, "closing_cash": 20170, "net_flow": -35790},
    {"week": 8, "period": "Nov 25-Dec 01", "opening_cash": 20170, "closing_cash": 13360, "net_flow": -6810},
    {"week": 9, "period": "Dec 02-08", "opening_cash": 13360, "closing_cash": 9790, "net_flow": -3570},
    {"week": 10, "period": "Dec 09-15", "opening_cash": 9790, "closing_cash": 11870, "net_flow": 2080},
    {"week": 11, "period": "Dec 16-22", "opening_cash": 11870, "closing_cash": -20570, "net_flow": -32440},
    {"week": 12, "period": "Dec 23-29", "opening_cash": -20570, "closing_cash": -44220, "net_flow": -23650},
    {"week": 13, "period": "Dec 30-Jan 05", "opening_cash": -44220, "closing_cash": -77220, "net_flow": -33000}
]

# Extract data for plotting
weeks = [d["week"] for d in cash_forecast_data]
closing_cash = [d["closing_cash"] for d in cash_forecast_data]
periods = [d["period"] for d in cash_forecast_data]

# Convert to thousands for better readability
closing_cash_k = [x/1000 for x in closing_cash]

# Create the line chart
fig = go.Figure()

# Add cash flow line
fig.add_trace(go.Scatter(
    x=weeks,
    y=closing_cash_k,
    mode='lines+markers',
    name='Cash Balance',
    line=dict(width=3),
    marker=dict(size=8),
    hovertemplate='<b>Week %{x}</b><br>' +
                  '%{customdata}<br>' +
                  'Cash: $%{y:.1f}k<extra></extra>',
    customdata=periods
))

# Add warning threshold line at $50k
fig.add_hline(y=50, 
              line_dash="dash", 
              line_color="#DB4545",
              annotation_text="Warning: $50k",
              annotation_position="bottom right")

# Update layout
fig.update_layout(
    title='13-Week Cash Flow Forecast',
    xaxis_title='Week',
    yaxis_title='Cash Balance ($k)',
    showlegend=True,
    legend=dict(orientation='h', yanchor='bottom', y=1.05, xanchor='center', x=0.5)
)

# Update axes with better formatting
fig.update_xaxes(tickmode='linear', dtick=1, range=[0.5, 13.5])
fig.update_yaxes(
    tickformat='$,.0f',
    ticksuffix='k',
    zeroline=True, 
    zerolinecolor='gray',
    zerolinewidth=2,
    gridcolor='lightgray'
)

# Update traces
fig.update_traces(cliponaxis=False)

# Save as PNG and SVG
fig.write_image('cash_forecast.png')
fig.write_image('cash_forecast.svg', format='svg')

fig.show()