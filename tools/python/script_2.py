# Create a comprehensive reconciliation matching algorithm using built-in Python libraries
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from difflib import SequenceMatcher
import json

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
            r'\bacct\b.*', r'\baccount\b.*', r'^(ach|wire|card|deposit)\s*'
        ]
        
        for pattern in patterns_to_remove:
            desc = re.sub(pattern, ' ', desc)
        
        # Normalize whitespace and remove special characters
        desc = re.sub(r'\s+', ' ', desc)
        desc = re.sub(r'[^\w\s]', '', desc)
        
        return desc.strip()
    
    def string_similarity(self, str1, str2):
        """Calculate similarity between two strings using SequenceMatcher"""
        return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()
    
    def token_similarity(self, str1, str2):
        """Calculate token-based similarity between strings"""
        tokens1 = set(str1.lower().split())
        tokens2 = set(str2.lower().split())
        
        if not tokens1 and not tokens2:
            return 1.0
        if not tokens1 or not tokens2:
            return 0.0
            
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        
        return len(intersection) / len(union)
    
    def deterministic_match(self, bank_df, gl_df):
        """
        Perform deterministic matching based on exact amount and date matches
        """
        matches = []
        matched_bank_indices = set()
        matched_gl_indices = set()
        
        # Create temporary columns for matching
        bank_df = bank_df.copy()
        gl_df = gl_df.copy()
        
        bank_df['match_amount'] = bank_df['Amount'].round(2)
        gl_df['net_amount'] = (gl_df['Debit'] - gl_df['Credit']).round(2)
        
        # Convert dates to comparable format
        bank_df['match_date'] = pd.to_datetime(bank_df['Date'])
        gl_df['match_date'] = pd.to_datetime(gl_df['Date'])
        
        # Find exact matches on amount and date
        for bank_idx, bank_row in bank_df.iterrows():
            if bank_idx in matched_bank_indices:
                continue
                
            potential_matches = gl_df[
                (gl_df['net_amount'] == bank_row['match_amount']) &
                (gl_df['match_date'] == bank_row['match_date']) &
                (~gl_df.index.isin(matched_gl_indices))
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
                
                matched_bank_indices.add(bank_idx)
                matched_gl_indices.add(gl_idx)
        
        # Return unmatched items
        unmatched_bank = bank_df[~bank_df.index.isin(matched_bank_indices)]
        unmatched_gl = gl_df[~gl_df.index.isin(matched_gl_indices)]
        
        return matches, unmatched_bank, unmatched_gl
    
    def fuzzy_match(self, unmatched_bank, unmatched_gl):
        """
        Perform fuzzy matching on unmatched items
        """
        matches = []
        matched_gl_indices = set()
        
        # Clean descriptions for better matching
        unmatched_bank = unmatched_bank.copy()
        unmatched_gl = unmatched_gl.copy()
        
        unmatched_bank['clean_desc'] = unmatched_bank['Description'].apply(self.clean_description)
        unmatched_gl['clean_desc'] = unmatched_gl['Description'].apply(self.clean_description)
        
        # Calculate net amounts for GL
        unmatched_gl['net_amount'] = unmatched_gl['Debit'] - unmatched_gl['Credit']
        
        for bank_idx, bank_row in unmatched_bank.iterrows():
            best_match = None
            best_score = 0
            
            # Look for matches within date range (±3 days) and similar amounts (±10%)
            bank_date = pd.to_datetime(bank_row['Date'])
            amount_tolerance = abs(bank_row['Amount'] * 0.10)  # 10% tolerance
            
            candidates = unmatched_gl[
                (abs(pd.to_datetime(unmatched_gl['Date']) - bank_date).dt.days <= 3) &
                (abs(unmatched_gl['net_amount'] - bank_row['Amount']) <= max(amount_tolerance, 50)) &
                (~unmatched_gl.index.isin(matched_gl_indices))
            ]
            
            for gl_idx, gl_row in candidates.iterrows():
                # Calculate multiple similarity scores
                desc_similarity = self.string_similarity(bank_row['clean_desc'], gl_row['clean_desc'])
                token_similarity = self.token_similarity(bank_row['clean_desc'], gl_row['clean_desc'])
                
                # Calculate amount similarity (inverse of percentage difference)
                amount_diff = abs(bank_row['Amount'] - gl_row['net_amount'])
                max_amount = max(abs(bank_row['Amount']), abs(gl_row['net_amount']), 1)
                amount_similarity = max(0, 1 - (amount_diff / max_amount))
                
                # Calculate date similarity (inverse of days difference)
                date_diff = abs((bank_date - pd.to_datetime(gl_row['Date'])).days)
                date_similarity = max(0, 1 - (date_diff / 7))  # 7-day window
                
                # Weighted composite score
                composite_score = (
                    desc_similarity * 0.35 +
                    token_similarity * 0.25 +
                    amount_similarity * 0.25 +
                    date_similarity * 0.15
                )
                
                if composite_score > best_score and composite_score >= self.fuzzy_threshold:
                    best_match = {
                        'gl_idx': gl_idx,
                        'gl_row': gl_row,
                        'score': composite_score,
                        'desc_sim': desc_similarity,
                        'token_sim': token_similarity,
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
                    'reason': f"Fuzzy match - desc: {best_match['desc_sim']:.2f}, token: {best_match['token_sim']:.2f}, amt: {best_match['amount_sim']:.2f}, date: {best_match['date_sim']:.2f}"
                })
                matched_gl_indices.add(best_match['gl_idx'])
        
        return matches
    
    def generate_exceptions(self, bank_df, gl_df, all_matches):
        """
        Generate exception report with human-readable reasons
        """
        exceptions = []
        
        # Get matched indices
        matched_bank_indices = {m['bank_idx'] for m in all_matches}
        matched_gl_indices = {m['gl_idx'] for m in all_matches}
        
        # Bank items without GL matches
        unmatched_bank = bank_df[~bank_df.index.isin(matched_bank_indices)]
        for idx, row in unmatched_bank.iterrows():
            reason = self._determine_exception_reason(row, 'bank')
            exceptions.append({
                'type': 'bank_unmatched',
                'amount': row['Amount'],
                'date': row['Date'],
                'description': row['Description'],
                'reference': row.get('Reference', ''),
                'reason': reason,
                'action_required': self._suggest_action(reason, 'bank')
            })
        
        # GL items without bank matches
        unmatched_gl = gl_df[~gl_df.index.isin(matched_gl_indices)]
        for idx, row in unmatched_gl.iterrows():
            net_amount = row['Debit'] - row['Credit']
            reason = self._determine_exception_reason(row, 'gl')
            exceptions.append({
                'type': 'gl_unmatched',
                'amount': net_amount,
                'date': row['Date'],
                'description': row['Description'],
                'journal_entry': row.get('Journal_Entry', ''),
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
        elif 'accrual' in desc or 'provision' in desc:
            return "Accrual entry without corresponding cash transaction"
        elif any(word in desc for word in ['deposit', 'credit']) and source == 'bank':
            return "Bank deposit not yet recorded in GL"
        elif any(word in desc for word in ['check', 'payment']) and source == 'bank':
            return "Payment cleared in bank but not recorded in GL"
        elif 'interest' in desc:
            return "Interest income/expense timing difference"
        elif any(word in desc for word in ['fee', 'charge', 'service']) and source == 'bank':
            return "Bank fee not recorded in GL"
        elif 'transfer' in desc:
            return "Internal transfer or reclassification"
        else:
            return "Unidentified difference - requires investigation"
    
    def _suggest_action(self, reason, source):
        """Suggest appropriate action based on exception reason"""
        action_map = {
            "Outstanding/Pending transaction": "Follow up on transaction status and timing",
            "Journal adjustment or correction entry": "Verify if corresponding bank transaction is expected",
            "Accrual entry without corresponding cash transaction": "Confirm accrual appropriateness and timing",
            "Bank deposit not yet recorded in GL": "Create journal entry to record the deposit",
            "Payment cleared in bank but not recorded in GL": "Update GL to reflect cleared payment",
            "Interest income/expense timing difference": "Review interest calculation and cut-off procedures",
            "Bank fee not recorded in GL": "Record bank fee in GL with appropriate expense account",
            "Internal transfer or reclassification": "Verify transfer posting and account classification",
            "Unidentified difference - requires investigation": "Conduct detailed investigation and document findings"
        }
        return action_map.get(reason, "Manual review and investigation required")

# Load the sample data
bank_df = pd.read_csv('sample_bank_statement.csv')
gl_df = pd.read_csv('sample_gl_export.csv')

# Initialize the matching engine
matching_engine = ReconMatchingEngine(deterministic_threshold=0.95, fuzzy_threshold=0.80)

print("=== RECONCILIATION MATCHING DEMONSTRATION ===\n")
print("This demonstration shows how Recon & Close Studio performs intelligent")
print("transaction matching using both deterministic and fuzzy algorithms.\n")

# Perform deterministic matching
print("1. DETERMINISTIC MATCHING")
print("=" * 50)
print("Looking for exact amount and date matches...")
det_matches, unmatched_bank, unmatched_gl = matching_engine.deterministic_match(bank_df, gl_df)

print(f"✓ Found {len(det_matches)} deterministic matches")
if det_matches:
    print("\nSample deterministic matches:")
    for i, match in enumerate(det_matches[:3], 1):
        print(f"\n  Match {i}:")
        print(f"    Amount: ${match['amount']:,.2f}")
        print(f"    Date: {match['date']}")
        print(f"    Bank: {match['bank_desc'][:60]}...")
        print(f"    GL:   {match['gl_desc'][:60]}...")
        print(f"    Confidence: {match['confidence']:.0%}")

print(f"\nRemaining unmatched: {len(unmatched_bank)} bank, {len(unmatched_gl)} GL transactions\n")

# Perform fuzzy matching on remaining items
print("2. FUZZY MATCHING")
print("=" * 50)
print("Analyzing unmatched items for potential fuzzy matches...")
print("Using algorithms: String similarity, token matching, amount tolerance, date range")

fuzzy_matches = matching_engine.fuzzy_match(unmatched_bank, unmatched_gl)

print(f"✓ Found {len(fuzzy_matches)} fuzzy matches")
if fuzzy_matches:
    print("\nSample fuzzy matches:")
    for i, match in enumerate(fuzzy_matches[:3], 1):
        print(f"\n  Match {i}:")
        print(f"    Amount: ${match['amount']:,.2f}")
        print(f"    Date: {match['date']}")
        print(f"    Bank: {match['bank_desc'][:60]}...")
        print(f"    GL:   {match['gl_desc'][:60]}...")
        print(f"    Confidence: {match['confidence']:.0%}")
        print(f"    Details: {match['reason']}")

# Combine all matches
all_matches = det_matches + fuzzy_matches
print(f"\nTotal matches found: {len(all_matches)}")

# Generate exceptions
print("\n3. EXCEPTION ANALYSIS")
print("=" * 50)
exceptions = matching_engine.generate_exceptions(bank_df, gl_df, all_matches)

print(f"Found {len(exceptions)} exceptions requiring attention:\n")

exception_summary = {}
for exc in exceptions:
    reason = exc['reason']
    if reason not in exception_summary:
        exception_summary[reason] = []
    exception_summary[reason].append(exc)

# Show exception breakdown
print("Exception Types:")
for reason, items in exception_summary.items():
    print(f"  • {reason}: {len(items)} items")

print(f"\nSample exceptions:")
for i, exc in enumerate(exceptions[:5], 1):
    print(f"\n  Exception {i}:")
    print(f"    Type: {exc['type'].replace('_', ' ').title()}")
    print(f"    Amount: ${exc['amount']:,.2f}")
    print(f"    Date: {exc['date']}")
    print(f"    Description: {exc['description'][:50]}...")
    print(f"    Reason: {exc['reason']}")
    print(f"    Suggested Action: {exc['action_required']}")

# Summary statistics
print("\n4. RECONCILIATION SUMMARY")
print("=" * 50)
total_bank_items = len(bank_df)
total_items = max(total_bank_items, len(gl_df))
total_matched = len(all_matches)
match_rate = (total_matched / total_items) * 100 if total_items > 0 else 0

print(f"Bank Transactions: {total_bank_items:,}")
print(f"GL Transactions: {len(gl_df):,}")
print(f"Successfully Matched: {total_matched:,}")
print(f"Overall Match Rate: {match_rate:.1f}%")
print(f"Exceptions Requiring Review: {len(exceptions):,}")

# Detailed breakdown
det_rate = (len(det_matches) / total_items) * 100 if total_items > 0 else 0
fuzzy_rate = (len(fuzzy_matches) / total_items) * 100 if total_items > 0 else 0
exception_rate = (len(exceptions) / total_items) * 100 if total_items > 0 else 0

print(f"\nDetailed Breakdown:")
print(f"  Deterministic Matches: {len(det_matches):,} ({det_rate:.1f}%)")
print(f"  Fuzzy Matches: {len(fuzzy_matches):,} ({fuzzy_rate:.1f}%)")
print(f"  Exceptions: {len(exceptions):,} ({exception_rate:.1f}%)")

# Create summary DataFrame for export
summary_data = {
    'Match_Type': ['Deterministic', 'Fuzzy', 'Exceptions', 'Total'],
    'Count': [len(det_matches), len(fuzzy_matches), len(exceptions), total_items],
    'Percentage': [det_rate, fuzzy_rate, exception_rate, 100.0]
}

summary_df = pd.DataFrame(summary_data)

# Save detailed results
print("\n5. SAVING RESULTS")
print("=" * 50)

# Save matches
if all_matches:
    matches_df = pd.DataFrame(all_matches)
    matches_df.to_csv('reconciliation_matches.csv', index=False)
    
# Save exceptions
if exceptions:
    exceptions_df = pd.DataFrame(exceptions)
    exceptions_df.to_csv('reconciliation_exceptions.csv', index=False)

# Save summary
summary_df.to_csv('reconciliation_summary.csv', index=False)

print("Results saved to:")
print("✓ reconciliation_matches.csv - Detailed match results")
print("✓ reconciliation_exceptions.csv - Exception analysis")
print("✓ reconciliation_summary.csv - Summary statistics")

print("\n" + "=" * 70)
print("RECONCILIATION MATCHING COMPLETE")
print("=" * 70)
print(f"Processing completed successfully with {match_rate:.1f}% match rate")
print(f"Ready for controller review and close process continuation")