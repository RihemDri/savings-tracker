# ==============================
# SAVINGS TRACKER STREAMLIT APP
# Goal:   TND
# Author: Rihem
# ==============================

import streamlit as st
import pandas as pd
import json
import os
from datetime import date
from datetime import date, datetime, timedelta
import plotly.graph_objects as go
from io import BytesIO

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Savings Tracker Pro",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 1rem;
    }
    .goal-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
    }
    .saved-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .guide-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #4CAF50;
    }
    .stProgress > div > div > div > div {
        background-image: linear-gradient(90deg, #4CAF50, #8BC34A);
    }
</style>
""", unsafe_allow_html=True)
# ---------------- SETTINGS ----------------
GOAL = 6000  # TND
CURRENCY = "TND"
DATA_FILE = "savings.json"

# ---------------- FUNCTIONS ----------------
def load_data():
    """Load savings data from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def calculate_guides(goal, days=90):
    """
    Calculate how much to save based on different time periods
    Default plan: 3 months (90 days)
    """
    return {
        "Per day": round(goal / days, 2),
        "Every 2 days": round(goal / (days / 2), 2),
        "Every 3 days": round(goal / (days / 3), 2),
        "Per week": round(goal / (days / 7), 2),
        "Per 2 weeks": round(goal / (days / 14), 2),
        "Per month": round(goal / 3, 2),
    }


def estimate_completion(df, remaining):
    """Estimate how many days are left based on average saving"""
    if df.empty:
        return None

    avg_daily = df["amount"].sum() / len(df)
    if avg_daily <= 0:
        return None

    return int(remaining / avg_daily)


# ---------------- LOAD DATA ----------------
data = load_data()
df = pd.DataFrame(data)

total_saved = df["amount"].sum() if not df.empty else 0
remaining = max(GOAL - total_saved, 0)
progress = total_saved / GOAL

# ------------------------------
# STREAMLIT UI
# ------------------------------


st.markdown('<h1 class="main-header">💰 Savings Tracker Pro</h1>', unsafe_allow_html=True)
#st.subheader("Goal: 6000 TND")
# Progress Bar
st.markdown(f"### Progress: {total_saved:.2f} / {GOAL} {CURRENCY}")
st.progress(min(progress, 1.0))

# st.divider()
 # ------------------------------
# SIDEBAR
# ------------------------------
with st.sidebar:
    st.markdown("### 🎯 Savings Goal")
    st.markdown(f"""
    <div class="goal-card">
        <h2>{GOAL:,} {CURRENCY}</h2>
    </div>
    """, unsafe_allow_html=True)

# ------------------------------
# METRICS & PROGRESS
# ------------------------------
# Metrics in cards
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="saved-card">
        <h4>💵 Total Saved</h4>
        <h3>{total_saved:.2f} {CURRENCY}</h3>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="saved-card" style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);">
        <h4>⏳ Remaining</h4>
        <h3>{remaining:.2f} {CURRENCY}</h3>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="saved-card" style="background: linear-gradient(135deg, #d299c2 0%, #fef9d7 100%);">
        <h4>Progress</h4>
        <h3>{progress*100:.1f}%</h3>
    </div>
    """, unsafe_allow_html=True)

# ------------------------------
 


 

# ------------------------------
# Celebrate if goal reached
if total_saved >= GOAL:
    st.balloons()
    st.success("🎉 Congratulations! You achieved your savings goal!")




# ---------------- INPUT ----------------
st.markdown("---")
st.header("➕ Add New Saving")
with st.form("add_saving_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        saving_date = st.date_input("Date", value=date.today())
        amount = st.number_input("Amount saved (TND)", min_value=0.0, step=10.0)

    with col2:
        note = st.text_area("Note (optional)",  placeholder="e.g., Weekly savings, Bonus, etc.")
    
    submitted = st.form_submit_button("💾 Save Entry", use_container_width=True, type="primary")
    
    if submitted:
        if amount <= 0:
            st.warning("Please enter a valid amount")
        else:
            new_entry = {
                "date": str(saving_date),
                "amount": amount,
                "note": note if note else ""
            }
            data.append(new_entry)
            save_data(data)
            st.success("Saved successfully! ✅")
            st.rerun()


st.markdown("---")

# ---------------- SIDEBAR ESTIMATION ----------------
st.sidebar.header("⏳ Goal Estimation")
estimated_days = estimate_completion(df, remaining)
if estimated_days is not None:
    st.sidebar.info(f"At your current saving rate, you will reach your goal in approximately **{estimated_days} days**.")

# ---------------- SIDEBAR GUIDE ----------------
st.sidebar.header("📌 Saving Guide")
guide = calculate_guides(remaining)
if guide:
    # Create dropdown list
    selected_plan = st.sidebar.selectbox(
        "Choose your saving frequency",
        list(guide.keys())
    )

    # Display selected value
    st.sidebar.info(
        f"You need to save **{guide[selected_plan]} TND** {selected_plan.lower()}"
    )
else:
    st.sidebar.success("Goal completed 🎯")

# ------------------------------
# SAVINGS STATUS
# ------------------------------
st.sidebar.header("📌 Savings Status")

if not df.empty:
    avg_daily = df["amount"].mean()
    expected_daily = GOAL / 90  # 3-month plan

    if avg_daily >= expected_daily:
        st.sidebar.success("✅ You are ON TRACK to reach your goal")
    else:
        st.sidebar.warning("⚠️ You are BEHIND your target pace")
# ------------------------------



# ------------------------------
# DATA VISUALIZATION
# ------------------------------
st.markdown("### 📊 Savings Analytics")

if not df.empty:
    # Prepare data
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    df["cumulative"] = df["amount"].cumsum()
    df['Daily'] = df['amount'].cumsum()

    tab1, tab2, tab3 = st.tabs(["📈 Progress Chart", "📅 Monthly View", "📋 Statistics"])

    with tab1:
        fig = go.Figure()
        fig.add_trace (go.Scatter(
            x=df['date'],
            y=df['cumulative'],
            mode="lines+markers",
            name="Cumulative Savings",
            line=dict(color='#667eea', width=3),
            marker=dict(size=8, color='#764ba2'),
            fill='tozeroy',
            fillcolor='rgba(102, 126, 234, 0.2)'
        ))

        fig.add_hline(
            y=GOAL,
            line_dash="dash",
            line_color="red",
            annotation_text="Goal",
            annotation_position="top right" 
        )
        fig.update_layout(
            title="Savings Progress Over Time",
            xaxis_title="Date",
            yaxis_title="Total Saved (TND)",
            template="plotly_white",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab2:

        df['Month'] = df['date'].dt.to_period('M')
        
        monthly_summary = df.groupby('Month')['amount'].sum().reset_index()
        monthly_summary['Month'] = monthly_summary['Month'].dt.to_timestamp().dt.strftime('%B %Y')

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=monthly_summary['Month'],
            y=monthly_summary['amount'],
            name="Monthly Savings",
            text=monthly_summary['amount'].round(2),
            textposition='auto',
            marker_color='#2196F3',
            
        ))
        fig2.update_layout(
            
            title="Monthly Savings Summary",
            xaxis_title="Month",
            yaxis_title="Amount (TND)",
            template="plotly_white"
        )
        st.plotly_chart(fig2, use_container_width=True)
    with tab3:
        st.markdown(f"- **Average Saving per Entry:** {df['amount'].mean():.2f} TND")
        st.markdown(f"- **Maximum Single Saving:** {df['amount'].max():.2f} TND")
        st.markdown(f"- **Minimum Single Saving:** {df['amount'].min():.2f} TND")
        st.markdown(f"- **Total Entries:** {len(df)}")
else:
    st.info("No savings data available yet. Please add some entries to see analytics.")
    
 



 



# ---------------- VIEW DETAILS ----------------
st.markdown("---")
st.markdown("### 📋 Savings Details & Export")
st.markdown(
    '<style>div.stButton > button:first-child {background-color: #4CAF50; color: white;}</style>',
    unsafe_allow_html=True
)
if st.button("View details",use_container_width=True):
    if df.empty:
        st.warning("No data available yet")
    else:
        df_display = df[["date", "amount", "note"]].copy()
        df_display["date"] = df_display["date"].dt.strftime("%Y-%m-%d")
        df_display["amount"] = df_display["amount"].apply(lambda x: f"{x:.2f} {CURRENCY}")
        st.dataframe(df_display, use_container_width=True, height=400
                     ,hide_index=True,
                       column_config={
                    "date": st.column_config.TextColumn("Date", width="medium"),
                    "amount": st.column_config.TextColumn("Amount", width="medium"),
                    "note": st.column_config.TextColumn("Note", width="large")
                })
        
 

# ---------------- DOWNLOAD EXCEL ----------------
# if not df.empty:
#     excel_file = "savings.xlsx"
#     df.to_excel(excel_file, index=False)

#     with open(excel_file, "rb") as f:
#         st.download_button(
#             "📥 Download Excel",
#             f,
#             file_name="savings.xlsx"
#         )

# # ---------------- DOWNLOAD TEXT REPORT ----------------
# if not df.empty:
#     report = f"""
# SAVINGS REPORT
# ==============
# Goal: {GOAL} TND
# Total Saved: {total_saved:.2f} TND
# Remaining: {remaining:.2f} TND

# Details:
# """
#     for _, row in df.iterrows():
#         report += f"- {row['date']} | {row['amount']} TND | {row['note']}\n"

#     st.download_button(
#         "📄 Download Text Report",
#         report,
#         file_name="savings_report.txt"
#     )

 
# Download buttons
if not df.empty:
        download_col1, download_col2, download_col3 = st.columns(3)
        
        with download_col1:
            # Excel export
            excel_df = df[["date", "amount", "note"]].copy()
            excel_df["date"] = excel_df["date"].dt.strftime("%Y-%m-%d")
            #excel_df["amount"] = excel_df["amount"].apply(lambda x: f"{x:.2f} {CURRENCY}")
            excel_file = "savings_tracker.xlsx"
            excel_df.to_excel(excel_file, index=False, sheet_name="Savings")
            
            with open(excel_file, "rb") as f:
                st.download_button(
                    "📥 Download Excel",
                    f,
                    file_name=f"savings_tracker_{date.today()}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
        
        with download_col2:
            # Text report
            report = f"""
╔════════════════════════════════════════╗
║      SAVINGS TRACKER REPORT            ║
╚════════════════════════════════════════╝

📅 Report Date: {date.today().strftime("%B %d, %Y")}

🎯 GOAL SUMMARY
{'─' * 40}
Target Goal:        {GOAL:,.2f} {CURRENCY}
Total Saved:        {total_saved:,.2f} {CURRENCY}
Remaining:          {remaining:,.2f} {CURRENCY}
Progress:           {progress*100:.2f} %
Status:             {"✅ COMPLETED!" if total_saved >= GOAL else "🔄 In Progress"}

📊 STATISTICS
{'─' * 40}
Total Entries:      {len(df)}
Average Saving:     {df['amount'].mean():.2f} {CURRENCY}
Largest Deposit:    {df['amount'].max():.2f} {CURRENCY}
Smallest Deposit:   {df['amount'].min():.2f} {CURRENCY}
Days Active:        {(df['date'].max() - df['date'].min()).days + 1}

📝 TRANSACTION HISTORY
{'─' * 40}
"""
            for _, row in df.iterrows():
                report += f"{row['date'].strftime('%Y-%m-%d')} │ {row['amount']:>8.2f} {CURRENCY} │ {row['note']}\n"
            
            report += f"\n{'─' * 40}\nTotal: {total_saved:,.2f} {CURRENCY}\n"
            
            st.download_button(
                "📄 Download Report",
                report,
                file_name=f"savings_report_{date.today()}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with download_col3:
            # clear data button
            if st.button("🗑️ Clear All Data", type="secondary", use_container_width=True):
                if st.warning("Are you sure you want to delete all savings data? This action cannot be undone."):
                    os.remove(DATA_FILE)
                    st.success("All data cleared successfully!")
                    st.rerun()



# Milestones
st.markdown("---")
st.header("🏆 Milestones") 
if not df.empty:
        st.divider()
        st.subheader("🏆 Milestones")
        milestones = [1000, 2000, 3000, 4000, 5000, 6000]
        
        for milestone in milestones:
            if total_saved >= milestone:
                st.success(f"✅ {milestone} {CURRENCY}")
            else:
                remaining_to_milestone = milestone - total_saved
                st.info(f"🎯 {milestone} {CURRENCY} ({remaining_to_milestone:.0f} to go)")
else:
        st.info("No savings data available yet. Please add some entries to see milestones.")


# ---------------- FOOTER ----------------

st.divider()
st.markdown(
    "<p style='text-align: center; color: #888;'>Made with ❤️ by Rihem | Keep saving! 💪</p>",
    unsafe_allow_html=True
)