"""
Spend Intelligence Agent - Streamlit Dashboard
Upload your spend data, get instant insights and savings opportunities
"""

import streamlit as st
import pandas as pd
import os

from utils import load_spend_data, clean_dataframe, validate_columns, format_inr_full, get_date_range
from analyzer import run_analysis


# page config
st.set_page_config(
    page_title="Spend Intelligence Agent",
    page_icon="💰",
    layout="wide"
)


def main():
    st.title("💰 Spend Intelligence Agent")
    st.markdown("*AI-powered cost optimization for enterprise procurement*")

    st.markdown("---")

    # sidebar for file upload
    with st.sidebar:
        st.header("📂 Data Upload")

        uploaded_file = st.file_uploader(
            "Upload your spend data (CSV)",
            type=['csv'],
            help="CSV should have: invoice_id, vendor, category, amount, date"
        )

        st.markdown("---")

        # option to use sample data
        use_sample = st.checkbox("Use sample dataset instead", value=False)

        if use_sample:
            st.info("Using built-in sample dataset")

        st.markdown("---")
        st.markdown("### Required Columns")
        st.markdown("""
        - `invoice_id`
        - `vendor`
        - `category`
        - `amount`
        - `date`
        """)

    # main content area
    spend_data = None

    if use_sample:
        sample_path = os.path.join(os.path.dirname(__file__), "data", "enterprise_spend.csv")
        if os.path.exists(sample_path):
            spend_data = load_spend_data(sample_path)
        else:
            st.error("Sample file not found. Please upload your own CSV.")
    elif uploaded_file is not None:
        spend_data = load_spend_data(uploaded_file)

    if spend_data is None:
        # show landing state
        st.markdown("## Getting Started")
        st.markdown("""
        Upload your enterprise spend data to get started. The system will automatically:

        1. **Detect duplicate payments** - Same vendor, amount, and date entries
        2. **Flag spending anomalies** - Unusually high transactions
        3. **Identify overpriced vendors** - Vendors charging above market rates
        4. **Calculate savings opportunities** - Quantified in ₹

        👈 Use the sidebar to upload your data or try the sample dataset.
        """)
        return

    # validate the data
    is_valid, missing_cols = validate_columns(spend_data)
    if not is_valid:
        st.error(f"Missing required columns: {', '.join(missing_cols)}")
        st.info("Make sure your CSV has all required columns.")
        return

    # clean and process
    spend_data = clean_dataframe(spend_data)

    # show data preview
    with st.expander("📊 Data Preview", expanded=False):
        st.dataframe(spend_data.head(10), use_container_width=True)
        st.caption(f"Showing first 10 of {len(spend_data)} records")

    # run analysis
    with st.spinner("Analyzing your spend data..."):
        results = run_analysis(spend_data)

    st.markdown("---")

    # === SUMMARY METRICS ===
    st.header("📈 Summary Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Transactions",
            f"{results['summary']['total_transactions']:,}"
        )

    with col2:
        st.metric(
            "Total Spend",
            format_inr_full(results['summary']['total_spend'])
        )

    with col3:
        st.metric(
            "Unique Vendors",
            results['summary']['unique_vendors']
        )

    with col4:
        st.metric(
            "Issues Found",
            results['issues']['duplicate_count'] + results['issues']['anomaly_count']
        )

    st.markdown("---")

    # === RISK ALERTS ===
    st.header("⚠️ Risk Alerts")

    alert_col1, alert_col2, alert_col3 = st.columns(3)

    with alert_col1:
        dup_count = results['issues']['duplicate_count']
        if dup_count > 0:
            st.error(f"🔴 **{dup_count} Duplicate Invoices**")
            st.caption(f"Amount at risk: {format_inr_full(results['issues']['duplicate_amount'])}")
        else:
            st.success("✅ No duplicate invoices detected")

    with alert_col2:
        anom_count = results['issues']['anomaly_count']
        if anom_count > 0:
            st.warning(f"🟠 **{anom_count} Spending Anomalies**")
            st.caption(f"Flagged amount: {format_inr_full(results['issues']['anomaly_amount'])}")
        else:
            st.success("✅ No spending anomalies detected")

    with alert_col3:
        vendor_count = results['issues']['overpriced_vendor_count']
        if vendor_count > 0:
            st.warning(f"🟠 **{vendor_count} Overpriced Vendors**")
            st.caption("Charging >50% above average")
        else:
            st.success("✅ No vendor pricing issues")

    st.markdown("---")

    # === DETAILED FINDINGS ===
    st.header("🔍 Detailed Findings")

    tab1, tab2, tab3 = st.tabs(["Duplicate Invoices", "Spending Anomalies", "Vendor Analysis"])

    with tab1:
        if len(results['duplicates']) > 0:
            dup_display = results['duplicates'][['invoice_id', 'vendor', 'category', 'amount', 'date']].copy()
            dup_display['amount'] = dup_display['amount'].apply(lambda x: f"₹{x:,.0f}")
            st.dataframe(dup_display, use_container_width=True, hide_index=True)
        else:
            st.info("No duplicate invoices found in your data.")

    with tab2:
        if len(results['anomalies']) > 0:
            anom_display = results['anomalies'][['invoice_id', 'vendor', 'category', 'amount', 'date', 'zscore']].copy()
            anom_display['amount'] = anom_display['amount'].apply(lambda x: f"₹{x:,.0f}")
            anom_display['zscore'] = anom_display['zscore'].apply(lambda x: f"{x:.2f}")
            anom_display = anom_display.rename(columns={'zscore': 'Deviation Score'})
            st.dataframe(anom_display, use_container_width=True, hide_index=True)
        else:
            st.info("No spending anomalies detected.")

    with tab3:
        vendor_df = results['vendor_stats'].copy()
        vendor_df['avg_amount'] = vendor_df['avg_amount'].apply(lambda x: f"₹{x:,.0f}")
        vendor_df['total_spend'] = vendor_df['total_spend'].apply(lambda x: f"₹{x:,.0f}")
        vendor_df['price_diff_pct'] = vendor_df['price_diff_pct'].apply(lambda x: f"{x*100:.1f}%")
        vendor_df = vendor_df.rename(columns={
            'vendor': 'Vendor',
            'avg_amount': 'Avg Invoice',
            'total_spend': 'Total Spend',
            'invoice_count': 'Invoices',
            'price_diff_pct': 'vs Average'
        })
        vendor_df = vendor_df.drop(columns=['overall_avg'])
        st.dataframe(vendor_df, use_container_width=True, hide_index=True)

    st.markdown("---")

    # === SAVINGS POTENTIAL ===
    st.header("💵 Savings Potential")

    savings_col1, savings_col2, savings_col3 = st.columns(3)

    with savings_col1:
        st.metric(
            "From Duplicate Recovery",
            format_inr_full(results['savings']['from_duplicates']),
            help="100% of duplicate payment amounts can be recovered"
        )

    with savings_col2:
        st.metric(
            "From Anomaly Review",
            format_inr_full(results['savings']['from_anomalies']),
            help="Estimated 30% of anomaly spend may be recoverable"
        )

    with savings_col3:
        st.metric(
            "Total Opportunity",
            format_inr_full(results['savings']['total_opportunity']),
            delta="Potential savings"
        )

    st.success(f"**Estimated Savings Opportunity: {format_inr_full(results['savings']['total_opportunity'])}**")

    # Show the math breakdown
    with st.expander("📐 See Calculation Breakdown", expanded=False):
        calc = results['savings']['calculation']
        st.markdown("**How we calculated savings:**")
        st.code(f"""
1. DUPLICATE RECOVERY (100% recoverable)
   {calc['duplicate_formula']}

2. ANOMALY RECOVERY (30% estimated recoverable)
   {calc['anomaly_formula']}

3. TOTAL SAVINGS OPPORTUNITY
   {calc['total_formula']}
        """)
        st.caption("Note: Anomaly recovery rate of 30% is conservative estimate based on industry benchmarks")

    st.markdown("---")

    # === ACTION ITEMS (Enterprise Workflow) ===
    st.header("📋 Action Items for Approval")

    if results['action_items']:
        # Group by type
        action_df = pd.DataFrame(results['action_items'])

        # Summary counts
        act_col1, act_col2, act_col3 = st.columns(3)
        with act_col1:
            payment_actions = len([a for a in results['action_items'] if a['type'] == 'Payment Recovery'])
            st.metric("Payment Recovery", payment_actions, help="Duplicate payments to recover")
        with act_col2:
            invest_actions = len([a for a in results['action_items'] if a['type'] == 'Spend Investigation'])
            st.metric("Investigations", invest_actions, help="Anomalies to investigate")
        with act_col3:
            vendor_actions = len([a for a in results['action_items'] if a['type'] == 'Contract Renegotiation'])
            st.metric("Renegotiations", vendor_actions, help="Vendor contracts to review")

        # Action items table
        st.markdown("### Pending Actions")

        for action in results['action_items'][:15]:  # show top 15
            with st.container():
                col_a, col_b, col_c = st.columns([3, 2, 1])

                with col_a:
                    st.markdown(f"**{action['action_id']}**: {action['description']}")
                    if 'amount' in action:
                        st.caption(f"Amount: {format_inr_full(action['amount'])}")
                    elif 'potential_savings' in action:
                        st.caption(f"Potential savings: {format_inr_full(action['potential_savings'])}")

                with col_b:
                    st.markdown(f"**Assigned:** {action['assigned_to']}")
                    st.caption(f"Approver: {action['approval_required']}")

                with col_c:
                    if action['priority'] == 'High':
                        st.error(f"⚡ {action['sla_days']}d SLA")
                    else:
                        st.warning(f"📅 {action['sla_days']}d SLA")

                st.markdown("---")
    else:
        st.info("No action items generated - data looks clean!")

    st.markdown("---")

    # === RECOMMENDATIONS ===
    st.header("💡 Recommendations")

    for rec in results['recommendations']:
        # color code by priority
        if rec['priority'] == 'HIGH':
            icon = "🔴"
        elif rec['priority'] == 'MEDIUM':
            icon = "🟠"
        else:
            icon = "🟢"

        with st.container():
            st.markdown(f"### {icon} {rec['category']}")
            st.markdown(f"**Finding:** {rec['finding']}")
            st.markdown(f"**Action:** {rec['action']}")
            st.markdown("---")

    # footer
    st.markdown("---")
    st.caption("Spend Intelligence Agent v1.0 | Built for enterprise cost optimization")


if __name__ == "__main__":
    main()
