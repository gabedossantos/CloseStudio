# Let me analyze and create demo data structures for the Recon & Close Studio application
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# Create sample bank statement data
def create_bank_statement_sample():
    """Create a sample bank statement CSV structure"""
    
    start_date = datetime(2024, 9, 1)
    dates = []
    
    # Generate 30 days of transactions
    for i in range(30):
        # 1-3 transactions per day on average
        num_transactions = random.choice([0, 1, 1, 2, 2, 3])
        for j in range(num_transactions):
            dates.append(start_date + timedelta(days=i))
    
    # Create realistic transaction data
    bank_data = []
    running_balance = 50000.00  # Starting balance
    
    for date in dates:
        # Determine transaction type and amount
        if random.random() < 0.7:  # 70% are outgoing payments
            amount = -random.uniform(100, 5000)
            descriptions = [
                "ACH DEBIT VENDOR PAYMENT",
                "WIRE TRANSFER OUT",
                "CHECK #1234",
                "CARD PAYMENT",
                "PAYROLL DISBURSEMENT",
                "RENT PAYMENT",
                "UTILITY PAYMENT",
                "SUPPLIER PAYMENT"
            ]
        else:  # 30% are incoming receipts
            amount = random.uniform(500, 10000)
            descriptions = [
                "ACH CREDIT CUSTOMER PAYMENT",
                "WIRE TRANSFER IN",
                "DEPOSIT",
                "INTEREST EARNED",
                "REFUND RECEIVED"
            ]
        
        running_balance += amount
        
        bank_data.append({
            'Date': date.strftime('%Y-%m-%d'),
            'Description': random.choice(descriptions),
            'Amount': round(amount, 2),
            'Balance': round(running_balance, 2),
            'Reference': f"TXN{random.randint(100000, 999999)}"
        })
    
    return pd.DataFrame(bank_data)

# Create sample GL export data
def create_gl_export_sample():
    """Create a sample General Ledger export CSV structure"""
    
    # Common GL accounts for a typical business
    gl_accounts = [
        {'Account': '1001', 'Name': 'Cash - Operating Account', 'Type': 'Asset'},
        {'Account': '1200', 'Name': 'Accounts Receivable', 'Type': 'Asset'},
        {'Account': '1500', 'Name': 'Inventory', 'Type': 'Asset'},
        {'Account': '2001', 'Name': 'Accounts Payable', 'Type': 'Liability'},
        {'Account': '2100', 'Name': 'Accrued Expenses', 'Type': 'Liability'},
        {'Account': '4000', 'Name': 'Revenue', 'Type': 'Revenue'},
        {'Account': '5000', 'Name': 'Cost of Goods Sold', 'Type': 'Expense'},
        {'Account': '6000', 'Name': 'Operating Expenses', 'Type': 'Expense'},
        {'Account': '6100', 'Name': 'Rent Expense', 'Type': 'Expense'},
        {'Account': '6200', 'Name': 'Utilities', 'Type': 'Expense'}
    ]
    
    start_date = datetime(2024, 9, 1)
    gl_data = []
    
    # Generate transactions for the month
    for i in range(50):  # 50 GL entries
        date = start_date + timedelta(days=random.randint(0, 29))
        account = random.choice(gl_accounts)
        
        # Create realistic amounts and descriptions
        if account['Type'] == 'Revenue':
            amount = random.uniform(1000, 15000)
            description = f"Sales Invoice #{random.randint(1000, 9999)}"
        elif account['Type'] == 'Expense':
            amount = -random.uniform(100, 5000)
            description = f"Vendor Payment - {account['Name']}"
        else:
            amount = random.uniform(-10000, 10000)
            description = f"Journal Entry - {account['Name']}"
        
        gl_data.append({
            'Date': date.strftime('%Y-%m-%d'),
            'Account': account['Account'],
            'Account_Name': account['Name'],
            'Description': description,
            'Debit': max(0, round(amount, 2)),
            'Credit': max(0, round(-amount, 2)),
            'Journal_Entry': f"JE{random.randint(1000, 9999)}"
        })
    
    return pd.DataFrame(gl_data)

# Create chart of accounts mapping
def create_coa_mapping():
    """Create a simple chart of accounts mapping"""
    
    mapping_data = [
        {'GL_Account': '1001', 'Category': 'Cash', 'Subcategory': 'Operating', 'Financial_Statement': 'Balance Sheet'},
        {'GL_Account': '1200', 'Category': 'Receivables', 'Subcategory': 'Trade', 'Financial_Statement': 'Balance Sheet'},
        {'GL_Account': '1500', 'Category': 'Inventory', 'Subcategory': 'Finished Goods', 'Financial_Statement': 'Balance Sheet'},
        {'GL_Account': '2001', 'Category': 'Payables', 'Subcategory': 'Trade', 'Financial_Statement': 'Balance Sheet'},
        {'GL_Account': '2100', 'Category': 'Accruals', 'Subcategory': 'Operating', 'Financial_Statement': 'Balance Sheet'},
        {'GL_Account': '4000', 'Category': 'Revenue', 'Subcategory': 'Sales', 'Financial_Statement': 'Income Statement'},
        {'GL_Account': '5000', 'Category': 'COGS', 'Subcategory': 'Direct Costs', 'Financial_Statement': 'Income Statement'},
        {'GL_Account': '6000', 'Category': 'OpEx', 'Subcategory': 'General', 'Financial_Statement': 'Income Statement'},
        {'GL_Account': '6100', 'Category': 'OpEx', 'Subcategory': 'Facilities', 'Financial_Statement': 'Income Statement'},
        {'GL_Account': '6200', 'Category': 'OpEx', 'Subcategory': 'Utilities', 'Financial_Statement': 'Income Statement'}
    ]
    
    return pd.DataFrame(mapping_data)

# Generate sample data
bank_statement = create_bank_statement_sample()
gl_export = create_gl_export_sample()
coa_mapping = create_coa_mapping()

# Display sample data
print("BANK STATEMENT SAMPLE (first 10 rows):")
print(bank_statement.head(10))
print(f"\nTotal rows: {len(bank_statement)}")

print("\n" + "="*50)
print("GL EXPORT SAMPLE (first 10 rows):")
print(gl_export.head(10))
print(f"\nTotal rows: {len(gl_export)}")

print("\n" + "="*50)
print("CHART OF ACCOUNTS MAPPING:")
print(coa_mapping)

# Save to CSV files
bank_statement.to_csv('sample_bank_statement.csv', index=False)
gl_export.to_csv('sample_gl_export.csv', index=False)
coa_mapping.to_csv('sample_coa_mapping.csv', index=False)

print("\n" + "="*50)
print("CSV files created successfully:")
print("- sample_bank_statement.csv")
print("- sample_gl_export.csv") 
print("- sample_coa_mapping.csv")