# Create a comprehensive reconciliation matching algorithm demonstration
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from difflib import SequenceMatcher
from fuzzywuzzy import fuzz, process
import json

# Install fuzzywuzzy if not available
try:
    from fuzzywuzzy import fuzz, process
except ImportError:
    print("Installing fuzzywuzzy...")
    import subprocess
    subprocess.check_call(['pip', 'install', 'fuzzywuzzy', 'python-Levenshtein'])
    from fuzzywuzzy import fuzz, process

class ReconMatchingEngine:
    """
    Advanced reconciliation matching engine with deterministic and fuzzy matching capabilities
    """
    
    def __init__(self, deterministic_threshold=0.95, fuzzy_threshold=0.80):
        self.deterministic_threshold = deterministic_threshold
        self.fuzzy_threshold = fuzzy_threshold
        self.matching_results = []
        
    def clean_description(self, desc):
        """Clean and normalize description text for matching"""
        if pd.isna(desc):
            return ""
        
        # Convert to string and lowercase
        desc = str(desc).lower()
        
        # Remove common banking prefixes/suffixes
        patterns_to_remove = [
            r'\bref\b.*', r'\btxn\b.*', r'\bcheck\s*#?\d+', 
            r'\bacct\b.*', r'\baccount\b.*', r'^(ach|wire|card|deposit)\s*',
            r'\s+', r'[^\w\s]'
        ]
        
        for pattern in patterns_to_remove[:-2]:  # Keep last two for different processing
            desc = re.sub(pattern, ' ', desc)
        
        # Normalize whitespace and remove special characters
        desc = re.sub(r'\s+', ' ', desc)
        desc = re.sub(r'[^\w\s]', '', desc)
        
        return desc.strip()
    
    def deterministic_match(self, bank_df, gl_df):
        """
        Perform deterministic matching based on exact amount and date matches
        """
        matches = []
        unmatched_bank = bank_df.copy()
        unmatched_gl = gl_df.copy()
        
        # Create temporary columns for matching
        bank_df['match_amount'] = bank_df['Amount'].round(2)
        gl_df['match_amount'] = (gl_df['Debit'] - gl_df['Credit']).round(2)
        
        # Convert dates to comparable format
        bank_df['match_date'] = pd.to_datetime(bank_df['Date'])
        gl_df['match_date'] = pd.to_datetime(gl_df['Date'])
        
        # Find exact matches on amount and date
        for bank_idx, bank_row in bank_df.iterrows():
            potential_matches = gl_df[
                (gl_df['match_amount'] == bank_row['match_amount']) &
                (gl_df['match_date'] == bank_row['match_date'])
            ]
            
            if len(potential_matches) == 1:
                gl_idx = potential_matches.index[0]
                gl_row = potential_matches.iloc[0]
                
                matches.append({
                    'bank_idx': bank_idx,
                    'gl_idx': gl_idx,
                    'match_type': 'deterministic',
                    'confidence': 1.0,
                    'amount': bank_row['Amount'],
                    'date': bank_row['Date'],
                    'bank_desc': bank_row['Description'],
                    'gl_desc': gl_row['Description'],
                    'reason': 'Exact amount and date match'
                })
                
                # Remove matched items
                unmatched_bank = unmatched_bank.drop(bank_idx)
                unmatched_gl = unmatched_gl.drop(gl_idx)
        
        return matches, unmatched_bank, unmatched_gl
    
    def fuzzy_match(self, unmatched_bank, unmatched_gl):
        """
        Perform fuzzy matching on unmatched items
        """
        matches = []
        
        # Clean descriptions for better matching
        unmatched_bank['clean_desc'] = unmatched_bank['Description'].apply(self.clean_description)
        unmatched_gl['clean_desc'] = unmatched_gl['Description'].apply(self.clean_description)
        
        # Calculate amounts for GL (debit - credit)
        unmatched_gl['net_amount'] = unmatched_gl['Debit'] - unmatched_gl['Credit']
        
        for bank_idx, bank_row in unmatched_bank.iterrows():
            best_match = None
            best_score = 0
            
            # Look for matches within date range (±3 days) and similar amounts (±5%)
            date_range = pd.to_datetime(bank_row['Date'])
            amount_tolerance = abs(bank_row['Amount'] * 0.05)  # 5% tolerance
            
            candidates = unmatched_gl[
                (abs(pd.to_datetime(unmatched_gl['Date']) - date_range).dt.days <= 3) &
                (abs(unmatched_gl['net_amount'] - bank_row['Amount']) <= max(amount_tolerance, 10))
            ]
            
            for gl_idx, gl_row in candidates.iterrows():
                # Calculate multiple similarity scores
                desc_similarity = fuzz.ratio(bank_row['clean_desc'], gl_row['clean_desc']) / 100
                token_similarity = fuzz.token_set_ratio(bank_row['clean_desc'], gl_row['clean_desc']) / 100
                partial_similarity = fuzz.partial_ratio(bank_row['clean_desc'], gl_row['clean_desc']) / 100
                
                # Calculate amount similarity (inverse of percentage difference)
                amount_diff = abs(bank_row['Amount'] - gl_row['net_amount'])
                amount_similarity = max(0, 1 - (amount_diff / max(abs(bank_row['Amount']), 1)))
                
                # Calculate date similarity (inverse of days difference)
                date_diff = abs((pd.to_datetime(bank_row['Date']) - pd.to_datetime(gl_row['Date'])).days)
                date_similarity = max(0, 1 - (date_diff / 7))  # 7-day window
                
                # Weighted composite score
                composite_score = (
                    desc_similarity * 0.4 +
                    token_similarity * 0.2 +
                    partial_similarity * 0.1 +
                    amount_similarity * 0.2 +
                    date_similarity * 0.1
                )
                
                if composite_score > best_score and composite_score >= self.fuzzy_threshold:
                    best_match = {
                        'gl_idx': gl_idx,
                        'gl_row': gl_row,
                        'score': composite_score,
                        'desc_sim': desc_similarity,
                        'amount_sim': amount_similarity,
                        'date_sim': date_similarity
                    }
                    best_score = composite_score
            
            if best_match:
                matches.append({
                    'bank_idx': bank_idx,
                    'gl_idx': best_match['gl_idx'],
                    'match_type': 'fuzzy',
                    'confidence': best_match['score'],
                    'amount': bank_row['Amount'],
                    'date': bank_row['Date'],
                    'bank_desc': bank_row['Description'],
                    'gl_desc': best_match['gl_row']['Description'],
                    'reason': f"Fuzzy match (desc: {best_match['desc_sim']:.2f}, amt: {best_match['amount_sim']:.2f}, date: {best_match['date_sim']:.2f})"
                })
        
        return matches
    
    def generate_exceptions(self, unmatched_bank, unmatched_gl, all_matches):
        """
        Generate exception report with human-readable reasons
        """
        exceptions = []
        
        # Remove matched items from unmatched lists
        matched_bank_indices = [m['bank_idx'] for m in all_matches]
        matched_gl_indices = [m['gl_idx'] for m in all_matches]
        
        unmatched_bank = unmatched_bank[~unmatched_bank.index.isin(matched_bank_indices)]
        unmatched_gl = unmatched_gl[~unmatched_gl.index.isin(matched_gl_indices)]
        
        # Bank items without GL matches
        for idx, row in unmatched_bank.iterrows():
            reason = self._determine_exception_reason(row, 'bank')
            exceptions.append({
                'type': 'bank_unmatched',
                'amount': row['Amount'],
                'date': row['Date'],
                'description': row['Description'],
                'reason': reason,
                'action_required': self._suggest_action(reason, 'bank')
            })
        
        # GL items without bank matches
        for idx, row in unmatched_gl.iterrows():
            net_amount = row['Debit'] - row['Credit']
            reason = self._determine_exception_reason(row, 'gl')
            exceptions.append({
                'type': 'gl_unmatched',
                'amount': net_amount,
                'date': row['Date'],
                'description': row['Description'],
                'reason': reason,
                'action_required': self._suggest_action(reason, 'gl')
            })
        
        return exceptions
    
    def _determine_exception_reason(self, row, source):
        """Determine the most likely reason for an exception"""
        desc = str(row['Description']).lower()
        
        # Common patterns that indicate specific issues
        if 'outstanding' in desc or 'pending' in desc:
            return "Outstanding/Pending transaction"
        elif 'adjustment' in desc or 'correction' in desc:
            return "Journal adjustment or correction entry"
        elif 'accrual' in desc:
            return "Accrual entry without corresponding cash transaction"
        elif 'deposit' in desc and source == 'bank':
            return "Bank deposit not yet recorded in GL"
        elif 'check' in desc and source == 'bank':
            return "Check cleared in bank but not in GL"
        elif 'interest' in desc:
            return "Interest income/expense timing difference"
        elif 'fee' in desc or 'charge' in desc:
            return "Bank fee not recorded in GL"
        else:
            return "Unidentified difference - requires investigation"
    
    def _suggest_action(self, reason, source):
        """Suggest appropriate action based on exception reason"""
        action_map = {
            "Outstanding/Pending transaction": "Follow up on transaction status",
            "Journal adjustment or correction entry": "Verify if corresponding bank transaction exists",
            "Accrual entry without corresponding cash transaction": "Confirm accrual is appropriate for period",
            "Bank deposit not yet recorded in GL": "Create journal entry to record deposit",
            "Check cleared in bank but not in GL": "Update GL to reflect cleared check",
            "Interest income/expense timing difference": "Review interest calculation and timing",
            "Bank fee not recorded in GL": "Record bank fee in GL",
            "Unidentified difference - requires investigation": "Manual review and investigation required"
        }
        return action_map.get(reason, "Manual review required")

# Load the sample data
bank_df = pd.read_csv('sample_bank_statement.csv')
gl_df = pd.read_csv('sample_gl_export.csv')

# Initialize the matching engine
matching_engine = ReconMatchingEngine(deterministic_threshold=0.95, fuzzy_threshold=0.80)

print("=== RECONCILIATION MATCHING DEMONSTRATION ===\n")

# Perform deterministic matching
print("1. DETERMINISTIC MATCHING")
print("Looking for exact amount and date matches...")
det_matches, unmatched_bank, unmatched_gl = matching_engine.deterministic_match(bank_df, gl_df)

print(f"Found {len(det_matches)} deterministic matches")
for match in det_matches[:3]:  # Show first 3
    print(f"  • ${match['amount']:,.2f} on {match['date']}")
    print(f"    Bank: {match['bank_desc'][:50]}...")
    print(f"    GL:   {match['gl_desc'][:50]}...")
    print()

# Perform fuzzy matching on remaining items
print("2. FUZZY MATCHING")
print("Analyzing unmatched items for potential fuzzy matches...")
fuzzy_matches = matching_engine.fuzzy_match(unmatched_bank, unmatched_gl)

print(f"Found {len(fuzzy_matches)} fuzzy matches")
for match in fuzzy_matches[:3]:  # Show first 3
    print(f"  • ${match['amount']:,.2f} on {match['date']} (confidence: {match['confidence']:.2f})")
    print(f"    Bank: {match['bank_desc'][:50]}...")
    print(f"    GL:   {match['gl_desc'][:50]}...")  
    print(f"    Reason: {match['reason']}")
    print()

# Combine all matches
all_matches = det_matches + fuzzy_matches

# Generate exceptions
print("3. EXCEPTION ANALYSIS")
exceptions = matching_engine.generate_exceptions(bank_df, gl_df, all_matches)

print(f"Found {len(exceptions)} exceptions requiring attention:")
for exc in exceptions[:5]:  # Show first 5
    print(f"  • {exc['type'].replace('_', ' ').title()}: ${exc['amount']:,.2f}")
    print(f"    Description: {exc['description'][:50]}...")
    print(f"    Reason: {exc['reason']}")
    print(f"    Action: {exc['action_required']}")
    print()

# Summary statistics
print("4. RECONCILIATION SUMMARY")
total_bank_items = len(bank_df)
total_gl_items = len(gl_df)
total_matched = len(all_matches)
match_rate = total_matched / max(total_bank_items, total_gl_items) * 100

print(f"Total Bank Transactions: {total_bank_items}")
print(f"Total GL Transactions: {total_gl_items}")
print(f"Successfully Matched: {total_matched}")
print(f"Match Rate: {match_rate:.1f}%")
print(f"Exceptions to Review: {len(exceptions)}")

# Create reconciliation summary DataFrame
summary_data = {
    'Match_Type': ['Deterministic', 'Fuzzy', 'Exceptions'],
    'Count': [len(det_matches), len(fuzzy_matches), len(exceptions)],
    'Percentage': [
        len(det_matches) / total_bank_items * 100,
        len(fuzzy_matches) / total_bank_items * 100,
        len(exceptions) / total_bank_items * 100
    ]
}

summary_df = pd.DataFrame(summary_data)
print("\nMatching Results Summary:")
print(summary_df.to_string(index=False))

# Save detailed results
results_summary = {
    'matching_results': all_matches,
    'exceptions': exceptions,
    'summary_stats': {
        'total_bank_transactions': total_bank_items,
        'total_gl_transactions': total_gl_items,
        'deterministic_matches': len(det_matches),
        'fuzzy_matches': len(fuzzy_matches),
        'exceptions': len(exceptions),
        'match_rate': match_rate
    }
}

# Save to files
pd.DataFrame(all_matches).to_csv('reconciliation_matches.csv', index=False)
pd.DataFrame(exceptions).to_csv('reconciliation_exceptions.csv', index=False)
summary_df.to_csv('reconciliation_summary.csv', index=False)

print(f"\nDetailed results saved to:")
print("- reconciliation_matches.csv")
print("- reconciliation_exceptions.csv") 
print("- reconciliation_summary.csv")