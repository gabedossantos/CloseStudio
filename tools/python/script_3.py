# Let's create a more realistic demo with some actual matching transactions
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# Create sample data with intentional matches for demonstration
def create_realistic_demo_data():
    """Create bank and GL data with some intentional matches"""
    
    # Base transactions that will have matches
    base_transactions = [
        {'date': '2024-09-15', 'amount': 2500.00, 'desc_base': 'vendor payment', 'type': 'expense'},
        {'date': '2024-09-16', 'amount': 8750.50, 'desc_base': 'customer payment', 'type': 'income'},
        {'date': '2024-09-18', 'amount': 1200.00, 'desc_base': 'rent payment', 'type': 'expense'},
        {'date': '2024-09-20', 'amount': 450.75, 'desc_base': 'office supplies', 'type': 'expense'},
        {'date': '2024-09-22', 'amount': 5600.25, 'desc_base': 'sales revenue', 'type': 'income'},
    ]
    
    # Create bank statement with some variations
    bank_data = []
    for trans in base_transactions:
        bank_data.append({
            'Date': trans['date'],
            'Description': f"ACH {'CREDIT' if trans['type'] == 'income' else 'DEBIT'} {trans['desc_base'].upper()}",
            'Amount': trans['amount'] if trans['type'] == 'income' else -trans['amount'],
            'Balance': 50000.00,  # Simplified
            'Reference': f"TXN{random.randint(100000, 999999)}"
        })
    
    # Add some unmatched bank transactions
    unmatched_bank = [
        {'Date': '2024-09-10', 'Description': 'BANK FEE SERVICE CHARGE', 'Amount': -25.00},
        {'Date': '2024-09-14', 'Description': 'INTEREST EARNED', 'Amount': 12.50},
        {'Date': '2024-09-25', 'Description': 'ATM WITHDRAWAL', 'Amount': -200.00},
    ]
    
    for trans in unmatched_bank:
        trans.update({'Balance': 50000.00, 'Reference': f"TXN{random.randint(100000, 999999)}"})
        bank_data.append(trans)
    
    # Create GL entries with some variations (matching and non-matching)
    gl_data = []
    
    # Matching GL entries (with slight description variations)
    gl_variations = [
        {'date': '2024-09-15', 'amount': -2500.00, 'desc': 'Vendor Payment - Office Equipment', 'account': '6000'},
        {'date': '2024-09-16', 'amount': 8750.50, 'desc': 'Sales Invoice #4521', 'account': '4000'},
        {'date': '2024-09-18', 'amount': -1200.00, 'desc': 'Rent Expense - September', 'account': '6100'},
        {'date': '2024-09-20', 'amount': -450.75, 'desc': 'Office Supplies Purchase', 'account': '6000'},
        {'date': '2024-09-22', 'amount': 5600.25, 'desc': 'Customer Revenue - Sales', 'account': '4000'},
    ]
    
    for trans in gl_variations:
        gl_data.append({
            'Date': trans['date'],
            'Account': trans['account'],
            'Account_Name': 'Various Accounts',
            'Description': trans['desc'],
            'Debit': max(0, trans['amount']),
            'Credit': max(0, -trans['amount']),
            'Journal_Entry': f"JE{random.randint(1000, 9999)}"
        })
    
    # Add some unmatched GL entries
    unmatched_gl = [
        {'Date': '2024-09-12', 'Account': '2100', 'Description': 'Accrual - Utilities Expense', 
         'Debit': 0, 'Credit': 350.00},
        {'Date': '2024-09-28', 'Account': '1500', 'Description': 'Inventory Adjustment', 
         'Debit': 1500.00, 'Credit': 0},
        {'Date': '2024-09-30', 'Account': '6200', 'Description': 'Depreciation Expense', 
         'Debit': 0, 'Credit': 800.00},
    ]
    
    for trans in unmatched_gl:
        trans.update({
            'Account_Name': 'Various Accounts',
            'Journal_Entry': f"JE{random.randint(1000, 9999)}"
        })
        gl_data.append(trans)
    
    return pd.DataFrame(bank_data), pd.DataFrame(gl_data)

# Create the demo data
demo_bank_df, demo_gl_df = create_realistic_demo_data()

print("CREATING REALISTIC DEMO DATA FOR MATCHING")
print("=" * 60)
print("\nBank Statement Preview:")
print(demo_bank_df[['Date', 'Description', 'Amount']].to_string(index=False))

print("\nGL Export Preview:")
print(demo_gl_df[['Date', 'Description', 'Debit', 'Credit']].to_string(index=False))

# Save the demo data
demo_bank_df.to_csv('demo_bank_statement.csv', index=False)
demo_gl_df.to_csv('demo_gl_export.csv', index=False)

# Now run the matching engine on this data
matching_engine = ReconMatchingEngine(deterministic_threshold=0.95, fuzzy_threshold=0.75)

print("\n\n=== RECON & CLOSE STUDIO - MATCHING DEMONSTRATION ===")
print("Using realistic financial data with intentional matches\n")

# Perform deterministic matching
print("1. DETERMINISTIC MATCHING")
print("=" * 50)
det_matches, unmatched_bank, unmatched_gl = matching_engine.deterministic_match(demo_bank_df, demo_gl_df)

print(f"✓ Found {len(det_matches)} deterministic matches")
if det_matches:
    print("\nDeterministic matches found:")
    for i, match in enumerate(det_matches, 1):
        print(f"\n  Match {i}:")
        print(f"    Amount: ${match['amount']:,.2f}")
        print(f"    Date: {match['date']}")
        print(f"    Bank: {match['bank_desc']}")
        print(f"    GL:   {match['gl_desc']}")
        print(f"    Confidence: {match['confidence']:.0%}")

print(f"\nAfter deterministic matching:")
print(f"  Unmatched Bank: {len(unmatched_bank)}")
print(f"  Unmatched GL: {len(unmatched_gl)}")

# Perform fuzzy matching
print("\n2. FUZZY MATCHING")
print("=" * 50)
print("Analyzing remaining transactions for fuzzy matches...")

fuzzy_matches = matching_engine.fuzzy_match(unmatched_bank, unmatched_gl)

print(f"✓ Found {len(fuzzy_matches)} fuzzy matches")
if fuzzy_matches:
    print("\nFuzzy matches found:")
    for i, match in enumerate(fuzzy_matches, 1):
        print(f"\n  Match {i}:")
        print(f"    Amount: ${match['amount']:,.2f}")
        print(f"    Date: {match['date']}")
        print(f"    Bank: {match['bank_desc']}")
        print(f"    GL:   {match['gl_desc']}")
        print(f"    Confidence: {match['confidence']:.0%}")
        print(f"    Match Details: {match['reason']}")

# Combine all matches and generate exceptions
all_matches = det_matches + fuzzy_matches
exceptions = matching_engine.generate_exceptions(demo_bank_df, demo_gl_df, all_matches)

print(f"\n3. EXCEPTION ANALYSIS")
print("=" * 50)
print(f"Found {len(exceptions)} exceptions requiring attention:")

# Group exceptions by type
bank_exceptions = [e for e in exceptions if e['type'] == 'bank_unmatched']
gl_exceptions = [e for e in exceptions if e['type'] == 'gl_unmatched']

print(f"\nBank items without GL matches: {len(bank_exceptions)}")
for exc in bank_exceptions:
    print(f"  • ${exc['amount']:,.2f} - {exc['description'][:40]}... ({exc['reason']})")

print(f"\nGL items without bank matches: {len(gl_exceptions)}")  
for exc in gl_exceptions:
    print(f"  • ${exc['amount']:,.2f} - {exc['description'][:40]}... ({exc['reason']})")

# Final summary
print(f"\n4. RECONCILIATION SUMMARY")
print("=" * 50)
total_transactions = len(demo_bank_df)
match_rate = (len(all_matches) / total_transactions) * 100

print(f"Bank Transactions: {len(demo_bank_df)}")
print(f"GL Transactions: {len(demo_gl_df)}")
print(f"Successfully Matched: {len(all_matches)}")
print(f"Match Rate: {match_rate:.1f}%")
print(f"Exceptions: {len(exceptions)}")

print(f"\nBreakdown:")
print(f"  Deterministic Matches: {len(det_matches)}")
print(f"  Fuzzy Matches: {len(fuzzy_matches)}")
print(f"  Unmatched Items: {len(exceptions)}")

# Save results
if all_matches:
    pd.DataFrame(all_matches).to_csv('demo_reconciliation_matches.csv', index=False)

if exceptions:
    pd.DataFrame(exceptions).to_csv('demo_reconciliation_exceptions.csv', index=False)

print(f"\nDemo data and results saved:")
print(f"✓ demo_bank_statement.csv")
print(f"✓ demo_gl_export.csv")
print(f"✓ demo_reconciliation_matches.csv")
print(f"✓ demo_reconciliation_exceptions.csv")

print("\n" + "="*60)
print("DEMO COMPLETE - Recon & Close Studio matching algorithms")
print("successfully identified matches and flagged exceptions")
print("="*60)