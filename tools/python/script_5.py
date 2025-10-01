# Create a comprehensive financial close checklist with automation features
import pandas as pd
from datetime import datetime, timedelta

def create_financial_close_checklist():
    """Create a comprehensive month-end close checklist with automation features"""
    
    # Define close tasks with priorities, owners, and automation potential
    close_tasks = [
        # Pre-Close Activities (Days -5 to -1)
        {
            'Phase': 'Pre-Close',
            'Task_ID': 'PC001',
            'Task_Name': 'Review and resolve prior period adjustments',
            'Owner': 'Senior Accountant',
            'Est_Hours': 2.0,
            'Day_Due': -3,
            'Priority': 'High',
            'Automation_Level': 'Manual',
            'Dependencies': '',
            'Status': 'Not Started',
            'Description': 'Review and process any outstanding adjustments from prior periods'
        },
        {
            'Phase': 'Pre-Close',
            'Task_ID': 'PC002', 
            'Task_Name': 'Prepare recurring journal entries',
            'Owner': 'Staff Accountant',
            'Est_Hours': 1.5,
            'Day_Due': -2,
            'Priority': 'Medium',
            'Automation_Level': 'Automated',
            'Dependencies': 'PC001',
            'Status': 'Not Started',
            'Description': 'Generate and review recurring JEs for depreciation, amortization, accruals'
        },
        {
            'Phase': 'Pre-Close',
            'Task_ID': 'PC003',
            'Task_Name': 'Update fixed asset register',
            'Owner': 'Fixed Assets Specialist', 
            'Est_Hours': 1.0,
            'Day_Due': -2,
            'Priority': 'Medium',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': '',
            'Status': 'Not Started',
            'Description': 'Record new additions, disposals, and calculate depreciation'
        },
        
        # Day 1 Activities
        {
            'Phase': 'Day 1',
            'Task_ID': 'D1001',
            'Task_Name': 'Bank reconciliation - Operating accounts',
            'Owner': 'Cash Management',
            'Est_Hours': 3.0,
            'Day_Due': 1,
            'Priority': 'Critical',
            'Automation_Level': 'Automated',
            'Dependencies': '',
            'Status': 'Not Started',
            'Description': 'Reconcile all operating bank accounts with automated matching'
        },
        {
            'Phase': 'Day 1',
            'Task_ID': 'D1002',
            'Task_Name': 'Accounts receivable aging and bad debt review',
            'Owner': 'AR Specialist',
            'Est_Hours': 2.5,
            'Day_Due': 1,
            'Priority': 'High',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': '',
            'Status': 'Not Started',
            'Description': 'Generate AR aging report and assess bad debt reserves'
        },
        {
            'Phase': 'Day 1',
            'Task_ID': 'D1003',
            'Task_Name': 'Accounts payable cut-off and accruals',
            'Owner': 'AP Specialist',
            'Est_Hours': 2.0,
            'Day_Due': 1,
            'Priority': 'High',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': '',
            'Status': 'Not Started',
            'Description': 'Ensure proper period cut-off and accrue for received but not invoiced items'
        },
        {
            'Phase': 'Day 1',
            'Task_ID': 'D1004',
            'Task_Name': 'Revenue recognition review',
            'Owner': 'Revenue Accountant',
            'Est_Hours': 3.5,
            'Day_Due': 1,
            'Priority': 'Critical',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': '',
            'Status': 'Not Started',
            'Description': 'Review revenue transactions for proper recognition and deferred revenue'
        },
        
        # Day 2 Activities  
        {
            'Phase': 'Day 2',
            'Task_ID': 'D2001',
            'Task_Name': 'Inventory valuation and cycle count reconciliation',
            'Owner': 'Inventory Accountant',
            'Est_Hours': 4.0,
            'Day_Due': 2,
            'Priority': 'High',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': 'D1003',
            'Status': 'Not Started',
            'Description': 'Complete inventory valuation and reconcile physical counts'
        },
        {
            'Phase': 'Day 2',
            'Task_ID': 'D2002',
            'Task_Name': 'Payroll accruals and benefit calculations',
            'Owner': 'Payroll Specialist',
            'Est_Hours': 2.0,
            'Day_Due': 2,
            'Priority': 'High',
            'Automation_Level': 'Automated',
            'Dependencies': '',
            'Status': 'Not Started',
            'Description': 'Calculate and record payroll accruals and benefit expenses'
        },
        {
            'Phase': 'Day 2',
            'Task_ID': 'D2003',
            'Task_Name': 'Expense accruals and prepaid reconciliation',
            'Owner': 'General Accountant',
            'Est_Hours': 2.5,
            'Day_Due': 2,
            'Priority': 'Medium',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': 'D1003',
            'Status': 'Not Started',
            'Description': 'Review and record expense accruals and reconcile prepaid accounts'
        },
        {
            'Phase': 'Day 2',
            'Task_ID': 'D2004',
            'Task_Name': 'Intercompany reconciliation',
            'Owner': 'Senior Accountant',
            'Est_Hours': 3.0,
            'Day_Due': 2,
            'Priority': 'High',
            'Automation_Level': 'Automated',
            'Dependencies': 'D1001',
            'Status': 'Not Started',
            'Description': 'Reconcile all intercompany accounts and eliminate differences'
        },
        
        # Day 3 Activities
        {
            'Phase': 'Day 3',
            'Task_ID': 'D3001',
            'Task_Name': 'Journal entry posting and approval',
            'Owner': 'Controller',
            'Est_Hours': 2.0,
            'Day_Due': 3,
            'Priority': 'Critical',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': 'PC002,D2002,D2003',
            'Status': 'Not Started',
            'Description': 'Review, approve, and post all month-end journal entries'
        },
        {
            'Phase': 'Day 3',
            'Task_ID': 'D3002',
            'Task_Name': 'Trial balance preparation and review',
            'Owner': 'Senior Accountant',
            'Est_Hours': 1.5,
            'Day_Due': 3,
            'Priority': 'Critical',
            'Automation_Level': 'Automated',
            'Dependencies': 'D3001',
            'Status': 'Not Started',
            'Description': 'Generate trial balance and perform analytical review'
        },
        {
            'Phase': 'Day 3',
            'Task_ID': 'D3003',
            'Task_Name': 'Balance sheet reconciliation validation',
            'Owner': 'Senior Accountant',
            'Est_Hours': 2.5,
            'Day_Due': 3,
            'Priority': 'High',
            'Automation_Level': 'Automated',
            'Dependencies': 'D3002',
            'Status': 'Not Started',
            'Description': 'Validate all balance sheet account reconciliations are complete'
        },
        
        # Day 4-5 Activities
        {
            'Phase': 'Day 4-5',
            'Task_ID': 'D4001',
            'Task_Name': 'Financial statements preparation',
            'Owner': 'Controller',
            'Est_Hours': 4.0,
            'Day_Due': 4,
            'Priority': 'Critical',
            'Automation_Level': 'Automated',
            'Dependencies': 'D3003',
            'Status': 'Not Started',
            'Description': 'Generate draft financial statements and perform variance analysis'
        },
        {
            'Phase': 'Day 4-5',
            'Task_ID': 'D4002',
            'Task_Name': 'Flux analysis and management commentary',
            'Owner': 'Financial Analyst',
            'Est_Hours': 3.0,
            'Day_Due': 4,
            'Priority': 'High',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': 'D4001',
            'Status': 'Not Started',
            'Description': 'Prepare flux analysis and draft management commentary for significant variances'
        },
        {
            'Phase': 'Day 4-5',
            'Task_ID': 'D4003',
            'Task_Name': 'Management reporting package',
            'Owner': 'Financial Analyst',
            'Est_Hours': 2.5,
            'Day_Due': 5,
            'Priority': 'High',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': 'D4002',
            'Status': 'Not Started',
            'Description': 'Compile management reporting package with KPIs and dashboards'
        },
        {
            'Phase': 'Day 4-5',
            'Task_ID': 'D4004',
            'Task_Name': 'Cash flow statement and forecast update',
            'Owner': 'Treasury Analyst',
            'Est_Hours': 2.0,
            'Day_Due': 5,
            'Priority': 'Medium',
            'Automation_Level': 'Automated',
            'Dependencies': 'D4001',
            'Status': 'Not Started',
            'Description': 'Prepare cash flow statement and update 13-week forecast'
        },
        
        # Final Review
        {
            'Phase': 'Final Review',
            'Task_ID': 'FR001',
            'Task_Name': 'CFO review and sign-off',
            'Owner': 'CFO',
            'Est_Hours': 1.5,
            'Day_Due': 5,
            'Priority': 'Critical',
            'Automation_Level': 'Manual',
            'Dependencies': 'D4003',
            'Status': 'Not Started',
            'Description': 'Final review of financial statements and management reports'
        },
        {
            'Phase': 'Final Review',
            'Task_ID': 'FR002',
            'Task_Name': 'Close documentation and filing',
            'Owner': 'Staff Accountant',
            'Est_Hours': 1.0,
            'Day_Due': 5,
            'Priority': 'Medium',
            'Automation_Level': 'Semi-Automated',
            'Dependencies': 'FR001',
            'Status': 'Not Started',
            'Description': 'File all close documentation and update process documentation'
        }
    ]
    
    return pd.DataFrame(close_tasks)

# Create the checklist
checklist_df = create_financial_close_checklist()

print("=== FINANCIAL CLOSE CHECKLIST ===")
print("Recon & Close Studio - Month-End Close Management\n")

# Summary by phase
print("CLOSE TIMELINE OVERVIEW:")
phases = checklist_df.groupby('Phase').agg({
    'Task_ID': 'count',
    'Est_Hours': 'sum',
    'Day_Due': ['min', 'max']
}).round(1)

phases.columns = ['Tasks', 'Total_Hours', 'Start_Day', 'End_Day']
print(phases.to_string())

print(f"\nTotal Close Tasks: {len(checklist_df)}")
print(f"Total Estimated Hours: {checklist_df['Est_Hours'].sum()} hours")
print(f"Timeline: Day {checklist_df['Day_Due'].min()} to Day {checklist_df['Day_Due'].max()}")

# Automation analysis
print(f"\n=== AUTOMATION ANALYSIS ===")
automation_summary = checklist_df.groupby('Automation_Level').agg({
    'Task_ID': 'count',
    'Est_Hours': 'sum'
}).round(1)

automation_summary.columns = ['Task_Count', 'Total_Hours']
automation_summary['Percentage'] = (automation_summary['Task_Count'] / len(checklist_df) * 100).round(1)

print(automation_summary.to_string())

# Time savings calculation
automated_hours = checklist_df[checklist_df['Automation_Level'] == 'Automated']['Est_Hours'].sum()
semi_automated_hours = checklist_df[checklist_df['Automation_Level'] == 'Semi-Automated']['Est_Hours'].sum()
manual_hours = checklist_df[checklist_df['Automation_Level'] == 'Manual']['Est_Hours'].sum()

print(f"\nEstimated Time Savings with Automation:")
print(f"  Fully Automated: {automated_hours} hours (100% time savings)")
print(f"  Semi-Automated: {semi_automated_hours} hours (50% time savings)")
print(f"  Manual: {manual_hours} hours (0% time savings)")

potential_savings = automated_hours + (semi_automated_hours * 0.5)
print(f"\nTotal Potential Time Savings: {potential_savings:.1f} hours ({potential_savings/checklist_df['Est_Hours'].sum()*100:.1f}%)")

# Critical path analysis
print(f"\n=== CRITICAL PATH TASKS ===")
critical_tasks = checklist_df[checklist_df['Priority'] == 'Critical']
print(f"Critical tasks that must be completed on time:")

for _, task in critical_tasks.iterrows():
    print(f"  Day {task['Day_Due']}: {task['Task_Name']} ({task['Owner']}) - {task['Est_Hours']}h")

# Dependencies analysis
print(f"\n=== TASK DEPENDENCIES ===")
dependent_tasks = checklist_df[checklist_df['Dependencies'] != '']
print(f"Tasks with dependencies:")

for _, task in dependent_tasks.iterrows():
    print(f"  {task['Task_ID']}: {task['Task_Name']}")
    print(f"    Depends on: {task['Dependencies']}")

# Resource allocation
print(f"\n=== RESOURCE ALLOCATION ===")
resource_allocation = checklist_df.groupby('Owner').agg({
    'Task_ID': 'count', 
    'Est_Hours': 'sum'
}).round(1)

resource_allocation.columns = ['Task_Count', 'Total_Hours']
resource_allocation = resource_allocation.sort_values('Total_Hours', ascending=False)

print("Workload by team member:")
print(resource_allocation.to_string())

# Generate daily schedule
print(f"\n=== DAILY CLOSE SCHEDULE ===")
for day in sorted(checklist_df['Day_Due'].unique()):
    day_tasks = checklist_df[checklist_df['Day_Due'] == day]
    day_name = 'Pre-Close' if day < 0 else f'Day {day}'
    
    print(f"\n{day_name} Tasks ({len(day_tasks)} tasks, {day_tasks['Est_Hours'].sum():.1f} hours):")
    
    for _, task in day_tasks.iterrows():
        automation_icon = {'Automated': '🤖', 'Semi-Automated': '⚡', 'Manual': '👤'}[task['Automation_Level']]
        priority_icon = {'Critical': '🔴', 'High': '🟡', 'Medium': '🔵'}[task['Priority']]
        
        print(f"  {automation_icon} {priority_icon} {task['Task_Name']} ({task['Owner']}) - {task['Est_Hours']}h")
        if task['Dependencies']:
            print(f"      Depends on: {task['Dependencies']}")

# Create automation recommendations
print(f"\n=== AUTOMATION RECOMMENDATIONS ===")
recommendations = [
    "🤖 Bank Reconciliation: Implement automated matching algorithms (saves 3h/month)",
    "🤖 Recurring JEs: Set up template-based automation (saves 1.5h/month)",
    "🤖 Trial Balance: Automated generation with variance alerts (saves 1.5h/month)",
    "⚡ AR Aging: Semi-automate bad debt calculations (saves 1.25h/month)",
    "⚡ Flux Analysis: AI-powered variance explanations (saves 1.5h/month)"
]

for i, rec in enumerate(recommendations, 1):
    print(f"{i}. {rec}")

print(f"\nTotal potential monthly savings: {potential_savings:.1f} hours")
print(f"Cost reduction at $75/hour: ${potential_savings * 75:,.0f} per month")

# Save the checklist
checklist_df.to_csv('financial_close_checklist.csv', index=False)

# Create a status tracking version
status_tracking = checklist_df.copy()
status_tracking['Actual_Hours'] = ''
status_tracking['Completion_Date'] = ''
status_tracking['Notes'] = ''
status_tracking['Issues'] = ''

status_tracking.to_csv('close_status_tracker.csv', index=False)

print(f"\n=== FILES CREATED ===")
print(f"✅ financial_close_checklist.csv - Complete task list")
print(f"✅ close_status_tracker.csv - Real-time status tracking")

print(f"\n" + "="*60)
print("FINANCIAL CLOSE CHECKLIST COMPLETE")
print("Ready for implementation with Recon & Close Studio")
print("="*60)