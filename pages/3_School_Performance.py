import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="School Performance", layout="wide")

if 'df' not in st.session_state:
    st.warning("Please go to the main page to load the data first.")
    st.stop()

df = st.session_state['df']
st.title("🏫 School Performance & Comparison")
st.markdown("Analyze overall school rankings, compare specific institutions head-to-head, and break down their grade quality.")

olive_colors = ['#8A9A5B', '#A3C1AD', '#4B5320', '#6B8E23', '#D0F0C0', '#556B2F']

totals_df = df[df['Subject'] == 'Total Marks'].dropna(subset=['Grade'])
subj_df = df[df['Subject'] != 'Total Marks']

# --- Graph 1: School Leaderboard (Bubble Chart) ---
st.subheader("1. District-Wide School Leaderboard")
st.markdown("<span style='color:#A3C1AD; font-size:0.9em;'>Hover over bubbles to see student count and exact average. Larger bubbles mean more students.</span>", unsafe_allow_html=True)

school_stats = totals_df.groupby('School').agg(
    Avg_Percentage=('Percentage', 'mean'),
    Student_Count=('Roll No', 'nunique')
).reset_index().sort_values('Avg_Percentage', ascending=False).head(15)

fig_bubble = px.scatter(school_stats, x='Avg_Percentage', y='School', 
                        size='Student_Count', color='Avg_Percentage',
                        color_continuous_scale=['#4B5320', '#A3C1AD'], 
                        template="plotly_dark", size_max=40)
fig_bubble.update_layout(yaxis={'categoryorder':'total ascending'}, xaxis_title="Average Overall Percentage", yaxis_title="")
st.plotly_chart(fig_bubble, use_container_width=True, config={'displayModeBar': False})

st.divider()

# --- COMPARISON SECTION ---
st.subheader("Head-to-Head School Comparison")
all_schools = sorted(df['School'].unique())
selected_schools = st.multiselect("Select 2 or more schools to compare:", all_schools, default=all_schools[:2])

if selected_schools:
    col1, col2 = st.columns(2)
    
    # Graph 2: Subject Strength (Radar Chart)
    with col1:
        st.markdown("<h4 style='text-align:center;'>2. Subject-by-Subject Averages</h4>", unsafe_allow_html=True)
        comp_subj = subj_df[subj_df['School'].isin(selected_schools)]
        radar_data = comp_subj.groupby(['School', 'Subject'])['Percentage'].mean().reset_index()
        
        fig_radar = px.line_polar(radar_data, r='Percentage', theta='Subject', color='School',
                                  line_close=True, range_r=[0, 100], 
                                  color_discrete_sequence=olive_colors, template="plotly_dark")
        fig_radar.update_traces(fill='toself', opacity=0.6, line_shape='spline')
        st.plotly_chart(fig_radar, use_container_width=True, config={'displayModeBar': False})
        
    # Graph 3: Grade Quality (Calculated 100% Stacked Bar)
    with col2:
        st.markdown("<h4 style='text-align:center;'>3. Grade Composition</h4>", unsafe_allow_html=True)
        comp_totals = totals_df[totals_df['School'].isin(selected_schools)]
        
        if not comp_totals.empty:
            # Step 1: Count grades per school
            grade_counts = comp_totals.groupby(['School', 'Grade']).size().reset_index(name='Count')
            # Step 2: Get total students per school
            school_totals = comp_totals.groupby('School').size().reset_index(name='Total')
            # Step 3: Merge and calculate percentage mathematically
            grade_dist = pd.merge(grade_counts, school_totals, on='School')
            grade_dist['Percentage_100'] = (grade_dist['Count'] / grade_dist['Total']) * 100
            
            fig_stack = px.bar(grade_dist, x='School', y='Percentage_100', color='Grade', 
                               color_discrete_sequence=olive_colors, template="plotly_dark",
                               barmode='stack', text=grade_dist['Percentage_100'].apply(lambda x: f'{x:.1f}%'))
            fig_stack.update_traces(textposition='inside')
            fig_stack.update_layout(yaxis_title="Percentage of Students (%)", xaxis_title="")
            st.plotly_chart(fig_stack, use_container_width=True, config={'displayModeBar': False})
        else:
            st.info("No grade data available for selected schools.")
else:
    st.info("👆 Please select at least one school from the dropdown to view comparison charts.")