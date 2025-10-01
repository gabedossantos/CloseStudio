# Create a comprehensive 13-week cash flow forecast model
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_13_week_cash_forecast():
    """Create a comprehensive 13-week cash flow forecast model"""
    
    # Set up the 13-week period
    start_date = datetime(2024, 10, 7)  # Monday start
    weeks = []
    
    for i in range(13):
        week_start = start_date + timedelta(weeks=i)
        week_end = week_start + timedelta(days=6)
        weeks.append({
            'Week': f"Week {i+1}",
            'Week_Start': week_start.strftime('%Y-%m-%d'),
            'Week_End': week_end.strftime('%Y-%m-%d'),
            'Period': f"{week_start.strftime('%b %d')} - {week_end.strftime('%b %d')}"
        })
    
    # Create cash flow categories and projections
    cash_flow_data = []
    
    # Starting cash balance
    opening_cash = 125000.00
    
    # Weekly patterns (realistic business patterns)
    weekly_patterns = {
        # Cash Inflows
        'Customer Collections': [45000, 52000, 48000, 41000, 55000, 38000, 46000, 
                               50000, 44000, 58000, 42000, 49000, 53000],
        'Investment Income': [800, 850, 780, 920, 750, 860, 810, 
                            790, 830, 880, 760, 850, 900],
        'Loan Proceeds': [0, 0, 50000, 0, 0, 0, 0, 0, 25000, 0, 0, 0, 0],
        
        # Cash Outflows  
        'Payroll': [-28000, -28000, -28000, -28000, -30000, -30000, -30000,
                   -30000, -30000, -32000, -32000, -32000, -32000],
        'Supplier Payments': [-22000, -18000, -25000, -20000, -23000, -19000, -24000,
                            -21000, -26000, -18000, -22000, -25000, -20000],
        'Rent & Utilities': [-8500, -2500, -2500, -2500, -8500, -2500, -2500,
                           -2500, -8500, -2500, -2500, -2500, -8500],
        'Loan Payments': [0, 0, -15000, 0, 0, 0, -7500, 0, 0, 0, -15000, 0, 0],
        'Capital Expenditure': [0, -12000, 0, -8000, 0, 0, -15000, 0, -5000, 0, 0, -10000, 0],
        'Tax Payments': [0, 0, 0, -18000, 0, 0, 0, 0, 0, 0, 0, 0, -22000],
        'Other Operating': [-3500, -4200, -3800, -4500, -3200, -4800, -3600,
                          -4100, -3900, -4300, -3700, -4000, -4400]
    }
    
    # Build the forecast
    running_balance = opening_cash
    
    for week_idx, week_info in enumerate(weeks):
        week_data = {
            'Week': week_info['Week'],
            'Period': week_info['Period'],
            'Week_Start': week_info['Week_Start'],
            'Opening_Cash': running_balance
        }
        
        # Add all cash flow items
        total_inflows = 0
        total_outflows = 0
        
        for category, values in weekly_patterns.items():
            amount = values[week_idx]
            week_data[category] = amount
            
            if amount > 0:
                total_inflows += amount
            else:
                total_outflows += amount
        
        # Calculate net cash flow and closing balance
        net_cash_flow = total_inflows + total_outflows
        closing_balance = running_balance + net_cash_flow
        
        week_data.update({
            'Total_Inflows': total_inflows,
            'Total_Outflows': total_outflows,
            'Net_Cash_Flow': net_cash_flow,
            'Closing_Cash': closing_balance
        })
        
        # Update running balance for next week
        running_balance = closing_balance
        
        cash_flow_data.append(week_data)
    
    return pd.DataFrame(cash_flow_data)

# Create the forecast
forecast_df = create_13_week_cash_forecast()

# Display the forecast
print("=== 13-WEEK CASH FLOW FORECAST ===")
print("Recon & Close Studio - Cash Management Module\n")

# Summary view
summary_cols = ['Week', 'Period', 'Opening_Cash', 'Total_Inflows', 'Total_Outflows', 
                'Net_Cash_Flow', 'Closing_Cash']
print("CASH FLOW SUMMARY:")
print(forecast_df[summary_cols].to_string(index=False, float_format='${:,.0f}'.format))

# Identify key insights
print("\n=== CASH FLOW ANALYSIS ===")

# Find minimum cash balance week
min_cash_week = forecast_df.loc[forecast_df['Closing_Cash'].idxmin()]
max_cash_week = forecast_df.loc[forecast_df['Closing_Cash'].idxmax()]

print(f"Minimum Cash Balance: ${min_cash_week['Closing_Cash']:,.0f} in {min_cash_week['Week']} ({min_cash_week['Period']})")
print(f"Maximum Cash Balance: ${max_cash_week['Closing_Cash']:,.0f} in {max_cash_week['Week']} ({max_cash_week['Period']})")

# Weekly average
avg_inflows = forecast_df['Total_Inflows'].mean()
avg_outflows = forecast_df['Total_Outflows'].mean()
avg_net = forecast_df['Net_Cash_Flow'].mean()

print(f"\nWeekly Averages:")
print(f"  Average Inflows: ${avg_inflows:,.0f}")
print(f"  Average Outflows: ${avg_outflows:,.0f}")
print(f"  Average Net Flow: ${avg_net:,.0f}")

# Liquidity warnings
min_cash_threshold = 50000
liquidity_warnings = forecast_df[forecast_df['Closing_Cash'] < min_cash_threshold]

if not liquidity_warnings.empty:
    print(f"\n⚠️  LIQUIDITY WARNINGS (Cash < ${min_cash_threshold:,.0f}):")
    for _, week in liquidity_warnings.iterrows():
        print(f"  {week['Week']}: ${week['Closing_Cash']:,.0f} ({week['Period']})")
        
        # Suggest actions
        if week['Closing_Cash'] < 25000:
            print(f"    🔴 CRITICAL: Consider emergency credit line activation")
        else:
            print(f"    🟡 CAUTION: Monitor collections and delay non-essential payments")
else:
    print(f"\n✅ No liquidity concerns - all weeks maintain cash above ${min_cash_threshold:,.0f}")

# Seasonal patterns
q1_weeks = forecast_df[:4]  # Weeks 1-4
q2_weeks = forecast_df[4:8]  # Weeks 5-8
q3_weeks = forecast_df[8:12]  # Weeks 9-12
q4_week = forecast_df[12:]   # Week 13

print(f"\n=== QUARTERLY TRENDS ===")
print(f"Weeks 1-4 Avg Net Flow: ${q1_weeks['Net_Cash_Flow'].mean():,.0f}")
print(f"Weeks 5-8 Avg Net Flow: ${q2_weeks['Net_Cash_Flow'].mean():,.0f}")
print(f"Weeks 9-12 Avg Net Flow: ${q3_weeks['Net_Cash_Flow'].mean():,.0f}")
print(f"Week 13 Net Flow: ${q4_week['Net_Cash_Flow'].iloc[0]:,.0f}")

# Key assumptions and levers
print(f"\n=== KEY ASSUMPTIONS & LEVERS ===")
print(f"📊 Collection Days: 7-10 days average")
print(f"📊 Payment Terms: Net 30 for suppliers")
print(f"📊 Payroll Growth: 7% increase starting Week 5")
print(f"📊 Seasonal Factor: Q4 revenue increase expected")

# Action items based on forecast
print(f"\n=== RECOMMENDED ACTIONS ===")
actions = []

if forecast_df['Closing_Cash'].min() < 75000:
    actions.append("🔄 Negotiate extended payment terms with key suppliers")
    actions.append("📞 Accelerate collection efforts for overdue receivables")

if forecast_df['Net_Cash_Flow'].sum() > 0:
    actions.append("💰 Consider investment opportunities for excess cash")
    actions.append("💳 Evaluate early payment discounts from suppliers")

if len(actions) == 0:
    actions.append("✅ Continue monitoring weekly - forecast looks stable")

for i, action in enumerate(actions, 1):
    print(f"{i}. {action}")

# Save the detailed forecast
forecast_df.to_csv('13_week_cash_forecast.csv', index=False)

# Create a controller summary
controller_summary = {
    'Forecast_Period': f"{forecast_df.iloc[0]['Week_Start']} to {forecast_df.iloc[-1]['Week_Start']}",
    'Opening_Cash': forecast_df.iloc[0]['Opening_Cash'],
    'Ending_Cash': forecast_df.iloc[-1]['Closing_Cash'],
    'Total_Inflows': forecast_df['Total_Inflows'].sum(),
    'Total_Outflows': forecast_df['Total_Outflows'].sum(),
    'Net_Change': forecast_df['Net_Cash_Flow'].sum(),
    'Minimum_Balance': forecast_df['Closing_Cash'].min(),
    'Maximum_Balance': forecast_df['Closing_Cash'].max(),
    'Weeks_Below_Threshold': len(liquidity_warnings),
    'Average_Weekly_Burn': forecast_df['Total_Outflows'].mean(),
    'Cash_Runway_Weeks': forecast_df.iloc[0]['Opening_Cash'] / abs(forecast_df['Total_Outflows'].mean()) if forecast_df['Total_Outflows'].mean() < 0 else 'N/A'
}

# Save controller summary
pd.DataFrame([controller_summary]).to_csv('cash_forecast_summary.csv', index=False)

print(f"\n=== FILES CREATED ===")
print(f"✅ 13_week_cash_forecast.csv - Detailed weekly forecast")
print(f"✅ cash_forecast_summary.csv - Executive summary")

print(f"\n" + "="*60)
print("13-WEEK CASH FLOW FORECAST COMPLETE")
print("Ready for treasury review and board presentation")
print("="*60)