# APP/PAGES/3_🏆_County_Performance.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime

from county_scoring import DEFAULT_WEIGHTS, compute_county_scores

# Page configuration (must be first Streamlit command)
st.set_page_config(
    page_title="County Performance | Kenya Health Dashboard",
    page_icon="APP/ASSETS/PNGs/health-svgrepo-com.png",
    layout="wide"
)


def show_county_performance():
    """Main County Performance Dashboard"""
    
    st.title("🏆 County Performance Dashboard")
    st.markdown("""
    <div style='background-color: #1E88E520; padding: 1rem; border-radius: 10px; margin-bottom: 2rem;'>
        <b>📊 Compare and rank county healthcare facility performance</b><br>
        Identifies top-performing counties and provides actionable insights for improvement.
    </div>
    """, unsafe_allow_html=True)
    
    # Check if data is loaded in session state
    if 'dashboard_data' not in st.session_state or st.session_state.dashboard_data is None:
        # st.warning("⚠️ Please load data first using the main dashboard page")
        pass
        
        # Add a button to go to main page
        if st.button("📊 Go to Main Dashboard to Load Data"):
            pass

        
        # Show preview
        st.info("""
        ### 📋 This dashboard will show:
        - **County Rankings** - Which counties perform best
        - **Performance Metrics** - Facilities per 10k, KEPH levels, etc.
        - **Comparison Tools** - Compare multiple counties
        - **Improvement Insights** - Actionable recommendations
        
        👈 Click the button above to load data first
        """)
        return
    
    # Get data from session state
    df = st.session_state.dashboard_data
    pop_df = st.session_state.population_data
    
    # Detect county column
    county_col = None
    for col in df.columns:
        if 'county' in col.lower():
            county_col = col
            break
    
    if county_col is None:
        st.error("No county column found in the data!")
        return
    
    # Sidebar filters
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Metric weights
        st.subheader("📊 Score Weights")
        st.caption("Each score is a 0-100 rank among counties.")
        access_w = st.slider("Access (facilities per 10k people)", 0, 100, DEFAULT_WEIGHTS["Access Score"], key="perf_access")
        referral_w = st.slider("Referral capacity (KEPH 4+ per 100k)", 0, 100, DEFAULT_WEIGHTS["Referral Score"], key="perf_referral")
        reach_w = st.slider("Geographic reach (facilities per 1,000 km²)", 0, 100, DEFAULT_WEIGHTS["Reach Score"], key="perf_reach")
        weights = {"Access Score": access_w, "Referral Score": referral_w, "Reach Score": reach_w}

        if sum(weights.values()) == 0:
            st.error("Set at least one weight above zero.")
            return
        if sum(weights.values()) != 100:
            st.info(f"Weights sum to {sum(weights.values())}; they are rescaled to 100%.")

        st.markdown("---")
        
        # Tier thresholds
        st.subheader("🎯 Tier Thresholds")
        tier1 = st.slider("Tier 1 (Excellent)", 50, 100, 80)
        tier2 = st.slider("Tier 2 (Good)", 30, 90, 60)
        tier3 = st.slider("Tier 3 (Developing)", 0, 80, 40)
        
        st.markdown("---")
        
        # Calculate button
        if st.button("🔄 Calculate Rankings", use_container_width=True):
            st.rerun()
    
    # Calculate performance metrics
    with st.spinner("📊 Calculating county performance..."):
        perf_df = compute_county_scores(
            df, pop_df, county_col=county_col, level_col="keph_level", weights=weights
        )
        if perf_df.attrs.get("unmatched"):
            st.warning("No population data for: " + ", ".join(perf_df.attrs["unmatched"]))

        def assign_tier(score):
            if score >= tier1:
                return "🏆 Excellent"
            if score >= tier2:
                return "✅ Good"
            if score >= tier3:
                return "📊 Developing"
            if score >= 20:
                return "⚠️ Basic"
            return "🚨 Critical"

        perf_df["Tier"] = perf_df["Composite Score"].map(assign_tier)
        perf_df = perf_df.sort_values('Composite Score', ascending=False).reset_index(drop=True)
        perf_df.insert(0, 'Rank', range(1, len(perf_df) + 1))
    
    # ==================== DISPLAY ====================
    
    # Top 3 Performers
    st.header("🏆 Top Performing Counties")
    
    top3 = perf_df.head(3)
    cols = st.columns(3)
    medals = ['🥇', '🥈', '🥉']
    colors = ['#FFD700', '#C0C0C0', '#CD7F32']
    
    for i, (_, row) in enumerate(top3.iterrows()):
        with cols[i]:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {colors[i]}20, {colors[i]}40);
                        border: 2px solid {colors[i]};
                        border-radius: 10px;
                        padding: 20px;
                        text-align: center;">
                <h1 style="font-size: 48px;">{medals[i]}</h1>
                <h2>{row['County']}</h2>
                <h1 style="color: {colors[i]}; font-size: 42px;">{row['Composite Score']:.1f}%</h1>
                <div style="display: flex; justify-content: center; gap: 10px;">
                    <span style="background: #333; color: white; padding: 5px 10px; border-radius: 20px;">🏥 {row['Facilities']}</span>
                    <span style="background: #333; color: white; padding: 5px 10px; border-radius: 20px;">👥 {row['Facilities per 10k']:.2f}/10k</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Leaderboard", 
        "🗺️ Tier Distribution",
        "📊 County Comparison",
        "🎯 Insights"
    ])
    
    with tab1:
        st.subheader("County Performance Leaderboard")
        
        # Display dataframe
        display_cols = ['Rank', 'County', 'Composite Score', 'Tier', 'Facilities', 'Facilities per 10k', 'KEPH 4+ per 100k']
        st.dataframe(
            perf_df[display_cols].style.format({
                'Composite Score': '{:.1f}%',
                'Facilities per 10k': '{:.2f}',
                'KEPH 4+ per 100k': '{:.2f}'
            }),
            use_container_width=True,
            height=500,
            column_config={
                "Composite Score": st.column_config.ProgressColumn("Score", format="%.1f%%", min_value=0, max_value=100)
            }
        )
        
        # Download button
        csv = perf_df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download Performance Data", csv, "county_performance.csv", "text/csv")
    
    with tab2:
        st.subheader("Performance Tier Distribution")
        
        # Pie chart
        tier_counts = perf_df['Tier'].value_counts()
        fig = px.pie(
            values=tier_counts.values,
            names=tier_counts.index,
            title="Counties by Performance Tier",
            color=tier_counts.index,
            color_discrete_map={
                '🏆 Excellent': '#FFD700',
                '✅ Good': '#C0C0C0',
                '📊 Developing': '#CD7F32',
                '⚠️ Basic': '#FF6B6B',
                '🚨 Critical': '#FF0000'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Tier summary table
        st.subheader("Tier Summary")
        summary_data = []
        for tier in ['🏆 Excellent', '✅ Good', '📊 Developing', '⚠️ Basic', '🚨 Critical']:
            count = len(perf_df[perf_df['Tier'] == tier])
            pct = (count / len(perf_df) * 100) if len(perf_df) > 0 else 0
            summary_data.append({'Tier': tier, 'Count': count, 'Percentage': f'{pct:.1f}%'})
        
        st.dataframe(pd.DataFrame(summary_data), use_container_width=True)
    
    with tab3:
        st.subheader("Compare Counties")
        
        # Multi-select for counties
        all_counties = perf_df['County'].tolist()
        compare = st.multiselect(
            "Select counties to compare (2-4 recommended)",
            options=all_counties,
            default=all_counties[:3] if len(all_counties) >= 3 else all_counties,
            max_selections=6
        )
        
        if len(compare) >= 2:
            compare_df = perf_df[perf_df['County'].isin(compare)]
            
            # Bar chart comparison
            fig = make_subplots(rows=1, cols=2, subplot_titles=('Composite Score (%)', 'Facilities per 10k'))
            
            fig.add_trace(
                go.Bar(x=compare_df['County'], y=compare_df['Composite Score'], 
                       marker_color='#1E88E5', text=compare_df['Composite Score'].round(1)),
                row=1, col=1
            )
            
            fig.add_trace(
                go.Bar(x=compare_df['County'], y=compare_df['Facilities per 10k'],
                       marker_color='#2ECC71', text=compare_df['Facilities per 10k'].round(2)),
                row=1, col=2
            )
            
            fig.update_layout(height=400, showlegend=False, title_text="County Comparison")
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
            
            # Comparison table
            st.dataframe(compare_df[['County', 'Composite Score', 'Tier', 'Facilities', 'Facilities per 10k', 'KEPH 4+ per 100k']], 
                        use_container_width=True)
    
    with tab4:
        st.subheader("Improvement Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### ⚠️ Priority Intervention Counties")
            bottom5 = perf_df.tail(5)
            for _, row in bottom5.iterrows():
                with st.expander(f"📍 {row['County']} - {row['Composite Score']:.1f}% ({row['Tier']})"):
                    st.metric("Facilities", row['Facilities'])
                    st.metric("Facilities per 10k", f"{row['Facilities per 10k']:.2f}")
                    st.metric("KEPH 4+ per 100k", f"{row['KEPH 4+ per 100k']:.2f}")

                    # Weakest dimensions relative to other counties
                    st.markdown("**💡 Weakest areas (rank among counties):**")
                    for score, label in [("Access Score", "Access to facilities"),
                                         ("Referral Score", "Referral capacity (KEPH 4+)"),
                                         ("Reach Score", "Geographic reach")]:
                        if row[score] < 25:
                            st.markdown(f"- {label}: {row[score]:.0f}/100")
        
        with col2:
            st.markdown("### 📈 Performance Gaps")
            
            # Calculate gaps on the three 0-100 dimension scores
            score_cols = ['Access Score', 'Referral Score', 'Reach Score']
            top_avg = perf_df.head(5)[score_cols].mean()
            bottom_avg = perf_df.tail(5)[score_cols].mean()

            gaps = pd.DataFrame({
                'Metric': ['Access', 'Referral capacity', 'Geographic reach'],
                'Top 5 Avg': top_avg.values,
                'Bottom 5 Avg': bottom_avg.values
            })

            fig = go.Figure()
            fig.add_trace(go.Bar(name='Top 5 Counties', x=gaps['Metric'], y=gaps['Top 5 Avg'], marker_color='#2ECC71'))
            fig.add_trace(go.Bar(name='Bottom 5 Counties', x=gaps['Metric'], y=gaps['Bottom 5 Avg'], marker_color='#E74C3C'))
            fig.update_layout(title='Performance Gap Analysis (score 0-100)', barmode='group', height=350)
            st.plotly_chart(fig, use_container_width=True)
            
            # National averages
            st.markdown("### 📊 National Averages")
            st.metric("Avg Facilities per County", f"{perf_df['Facilities'].mean():.0f}")
            st.metric("National Avg per 10k", f"{perf_df['Facilities per 10k'].mean():.2f}")
            st.metric("Avg Composite Score", f"{perf_df['Composite Score'].mean():.1f}%")

# Run the page
if __name__ == "__main__":
    show_county_performance()