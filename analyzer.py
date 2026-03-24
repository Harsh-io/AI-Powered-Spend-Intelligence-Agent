"""
Core Analysis Engine for Spend Intelligence Agent
Handles duplicate detection, anomaly flagging, and vendor cost analysis
"""

import pandas as pd
import numpy as np
from scipy import stats


class SpendAnalyzer:
    """
    Main class that runs all the spend analysis.
    Feed it a cleaned dataframe, call analyze(), get results.
    """

    def __init__(self, spend_data):
        self.data = spend_data.copy()
        self.duplicates = None
        self.anomalies = None
        self.overpriced_vendors = None
        self.recommendations = []

        # thresholds (you can tweak these based on business needs)
        self.anomaly_zscore_threshold = 2.5  # anything beyond 2.5 std devs
        self.vendor_overprice_threshold = 0.5  # 50% above average
        self.anomaly_recovery_rate = 0.3  # assume 30% of anomaly spend is recoverable

    def analyze(self):
        """
        Run the full analysis pipeline.
        Returns a dict with all findings.
        """
        self._detect_duplicates()
        self._detect_anomalies()
        self._analyze_vendor_costs()
        self._generate_recommendations()

        return self._compile_results()

    def _detect_duplicates(self):
        """
        Find invoices that look like duplicates.
        Same vendor + same amount + same date = probably a duplicate payment
        """
        # create a composite key for comparison
        self.data['_dup_key'] = (
            self.data['vendor'].astype(str) + '_' +
            self.data['amount'].astype(str) + '_' +
            self.data['date'].astype(str)
        )

        # mark duplicates (keep first occurrence as original)
        dup_mask = self.data.duplicated(subset=['_dup_key'], keep='first')
        self.data['is_duplicate'] = dup_mask

        # get just the duplicate rows
        self.duplicates = self.data[dup_mask].copy()
        self.duplicates['issue_type'] = 'Duplicate Invoice Leakage'

        # cleanup temp column
        self.data.drop('_dup_key', axis=1, inplace=True)

    def _detect_anomalies(self):
        """
        Flag transactions that are unusually high using Z-score method.
        Z-score tells us how many standard deviations away from mean a value is.
        """
        amounts = self.data['amount']

        # calculate z-scores
        mean_amt = amounts.mean()
        std_amt = amounts.std()

        # avoid division by zero in edge cases
        if std_amt == 0:
            self.data['zscore'] = 0
        else:
            self.data['zscore'] = (amounts - mean_amt) / std_amt

        # flag high spend anomalies (we care about overspending, not underspending)
        anomaly_mask = self.data['zscore'] > self.anomaly_zscore_threshold

        # don't double-count duplicates as anomalies
        anomaly_mask = anomaly_mask & ~self.data['is_duplicate']

        self.data['is_anomaly'] = anomaly_mask

        self.anomalies = self.data[anomaly_mask].copy()
        self.anomalies['issue_type'] = 'Abnormal Spend Event'

    def _analyze_vendor_costs(self):
        """
        Check if any vendors are charging significantly more than others.
        Compares each vendor's average to the overall average spend.
        """
        # calculate vendor-level stats
        vendor_stats = self.data.groupby('vendor').agg({
            'amount': ['mean', 'sum', 'count']
        }).round(2)

        vendor_stats.columns = ['avg_amount', 'total_spend', 'invoice_count']
        vendor_stats = vendor_stats.reset_index()

        overall_avg = self.data['amount'].mean()
        vendor_stats['overall_avg'] = overall_avg

        # calculate how much higher/lower than average
        vendor_stats['price_diff_pct'] = (
            (vendor_stats['avg_amount'] - overall_avg) / overall_avg
        )

        # flag vendors charging way above average
        overpriced_mask = vendor_stats['price_diff_pct'] > self.vendor_overprice_threshold
        self.overpriced_vendors = vendor_stats[overpriced_mask].copy()
        self.overpriced_vendors['issue_type'] = 'Vendor Cost Inefficiency'

        # store all vendor stats for reference
        self.vendor_stats = vendor_stats

    def _generate_recommendations(self):
        """
        Create actionable recommendations based on findings.
        Keep them practical and specific.
        """
        self.recommendations = []

        # duplicate-related recommendations
        if len(self.duplicates) > 0:
            dup_amount = self.duplicates['amount'].sum()
            self.recommendations.append({
                'priority': 'HIGH',
                'category': 'Invoice Processing',
                'finding': f"Found {len(self.duplicates)} duplicate invoices totaling ₹{dup_amount:,.0f}",
                'action': "Implement invoice deduplication checks before payment processing. "
                         "Consider adding vendor+amount+date validation in your AP system."
            })

        # anomaly-related recommendations
        if len(self.anomalies) > 0:
            anom_vendors = self.anomalies['vendor'].unique().tolist()
            self.recommendations.append({
                'priority': 'MEDIUM',
                'category': 'Spend Monitoring',
                'finding': f"Detected {len(self.anomalies)} unusual spending spikes",
                'action': f"Review transactions with: {', '.join(anom_vendors[:3])}. "
                         "Set up spending thresholds and alerts for large purchases."
            })

        # vendor pricing recommendations
        if len(self.overpriced_vendors) > 0:
            expensive_vendors = self.overpriced_vendors['vendor'].tolist()
            self.recommendations.append({
                'priority': 'MEDIUM',
                'category': 'Vendor Management',
                'finding': f"{len(expensive_vendors)} vendor(s) charging above-market rates",
                'action': f"Initiate contract renegotiation with: {', '.join(expensive_vendors[:3])}. "
                         "Consider running competitive bidding for next renewal cycle."
            })

        # general best practice (always useful)
        self.recommendations.append({
            'priority': 'LOW',
            'category': 'Process Improvement',
            'finding': "Ongoing monitoring recommended",
            'action': "Set up monthly spend reviews and automated threshold alerts "
                     "to catch issues early."
        })

    def _compile_results(self):
        """
        Put together all the analysis results in a clean format.
        """
        # calculate savings opportunities
        duplicate_loss = self.duplicates['amount'].sum() if len(self.duplicates) > 0 else 0
        anomaly_loss = self.anomalies['amount'].sum() if len(self.anomalies) > 0 else 0
        recoverable_anomaly = anomaly_loss * self.anomaly_recovery_rate

        total_savings = duplicate_loss + recoverable_anomaly

        # summary stats
        summary = {
            'total_transactions': len(self.data),
            'total_spend': self.data['amount'].sum(),
            'unique_vendors': self.data['vendor'].nunique(),
            'date_range': f"{self.data['date'].min()} to {self.data['date'].max()}",
        }

        # issue counts
        issues = {
            'duplicate_count': len(self.duplicates),
            'duplicate_amount': duplicate_loss,
            'anomaly_count': len(self.anomalies),
            'anomaly_amount': anomaly_loss,
            'overpriced_vendor_count': len(self.overpriced_vendors),
        }

        # savings breakdown with detailed math for transparency
        savings = {
            'from_duplicates': duplicate_loss,  # 100% recoverable
            'from_anomalies': recoverable_anomaly,  # partial
            'total_opportunity': total_savings,
            # show the math breakdown
            'calculation': {
                'duplicate_formula': f"{len(self.duplicates)} duplicates × avg ₹{duplicate_loss/max(len(self.duplicates),1):,.0f} = ₹{duplicate_loss:,.0f}",
                'anomaly_formula': f"₹{anomaly_loss:,.0f} flagged × 30% recovery = ₹{recoverable_anomaly:,.0f}",
                'total_formula': f"₹{duplicate_loss:,.0f} + ₹{recoverable_anomaly:,.0f} = ₹{total_savings:,.0f}"
            }
        }

        # generate approval workflow actions
        action_items = self._generate_action_items()

        return {
            'summary': summary,
            'issues': issues,
            'savings': savings,
            'duplicates': self.duplicates,
            'anomalies': self.anomalies,
            'overpriced_vendors': self.overpriced_vendors,
            'vendor_stats': self.vendor_stats,
            'recommendations': self.recommendations,
            'action_items': action_items,
        }

    def _generate_action_items(self):
        """
        Generate specific action items for enterprise approval workflows.
        Each action has owner, priority, and estimated impact.
        """
        actions = []

        # Duplicate recovery actions
        if len(self.duplicates) > 0:
            dup_amount = self.duplicates['amount'].sum()
            for _, row in self.duplicates.head(10).iterrows():  # top 10 for action
                actions.append({
                    'action_id': f"DUP-{row['invoice_id']}",
                    'type': 'Payment Recovery',
                    'description': f"Recover duplicate payment to {row['vendor']}",
                    'vendor': row['vendor'],
                    'amount': row['amount'],
                    'invoice_id': row['invoice_id'],
                    'status': 'Pending Review',
                    'assigned_to': 'Accounts Payable',
                    'approval_required': 'Finance Manager' if row['amount'] > 50000 else 'AP Supervisor',
                    'priority': 'High',
                    'sla_days': 7
                })

        # Anomaly investigation actions
        if len(self.anomalies) > 0:
            for _, row in self.anomalies.head(5).iterrows():  # top 5 anomalies
                actions.append({
                    'action_id': f"ANO-{row['invoice_id']}",
                    'type': 'Spend Investigation',
                    'description': f"Investigate unusual spend with {row['vendor']}",
                    'vendor': row['vendor'],
                    'amount': row['amount'],
                    'invoice_id': row['invoice_id'],
                    'deviation_score': round(row['zscore'], 2),
                    'status': 'Pending Investigation',
                    'assigned_to': 'Procurement',
                    'approval_required': 'Category Manager',
                    'priority': 'Medium',
                    'sla_days': 14
                })

        # Vendor renegotiation actions
        if len(self.overpriced_vendors) > 0:
            for _, row in self.overpriced_vendors.iterrows():
                potential_savings = row['total_spend'] * 0.15  # assume 15% negotiable
                actions.append({
                    'action_id': f"VEN-{row['vendor'][:8].upper().replace(' ','')}",
                    'type': 'Contract Renegotiation',
                    'description': f"Renegotiate contract with {row['vendor']}",
                    'vendor': row['vendor'],
                    'current_spend': row['total_spend'],
                    'potential_savings': potential_savings,
                    'price_premium': f"{row['price_diff_pct']*100:.1f}%",
                    'status': 'Pending Approval',
                    'assigned_to': 'Strategic Sourcing',
                    'approval_required': 'Procurement Director',
                    'priority': 'Medium',
                    'sla_days': 30
                })

        return actions


def run_analysis(df):
    """
    Convenience function to run analysis on a dataframe.
    Use this instead of instantiating the class directly if you prefer.
    """
    analyzer = SpendAnalyzer(df)
    return analyzer.analyze()


# quick test if running directly
if __name__ == "__main__":
    from utils import load_spend_data, clean_dataframe

    # load sample data
    test_data = load_spend_data("data/enterprise_spend.csv")
    if test_data is not None:
        test_data = clean_dataframe(test_data)
        results = run_analysis(test_data)

        print("\n=== SPEND ANALYSIS RESULTS ===\n")
        print(f"Total transactions: {results['summary']['total_transactions']}")
        print(f"Total spend: Rs {results['summary']['total_spend']:,.0f}")
        print(f"Duplicates found: {results['issues']['duplicate_count']}")
        print(f"Anomalies found: {results['issues']['anomaly_count']}")
        print(f"\nEstimated savings: Rs {results['savings']['total_opportunity']:,.0f}")
