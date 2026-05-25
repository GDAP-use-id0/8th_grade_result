import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="School Performance", layout="wide")
st.logo("logo.png")
df = st.session_state.get('df')
olive_colors = ['#8A9A5B', '#A3C1AD', '#4B5320', '#6B8E23', '#D0F0C0', '#556B2F']
st.markdown("""
<style>
    .card { background-color: #121212; border-radius: 10px; padding: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.5); text-align: center; margin-bottom: 20px; border-top: 4px solid #8A9A5B; }
    .card-title { color: #A3C1AD; font-size: 1.1rem; font-weight: 600; text-transform: uppercase; }
    .card-value { color: #FFFFFF; font-size: 2.5rem; font-weight: 800; margin: 10px 0; }
</style>
""", unsafe_allow_html=True)

st.title("🏫 School Performance & Comparison")

# --- NEW: District Filter ---
selected_district = st.selectbox("📍 Select a District First", df['District Name'].unique())
dist_df = df[df['District Name'] == selected_district]

# Clean duplicates for accurate tracking
totals_df = dist_df[dist_df['Subject'] == 'Total Marks'].drop_duplicates(subset=['Roll No']).dropna(subset=['Grade'])
subj_df = dist_df[dist_df['Subject'] != 'Total Marks'].drop_duplicates(subset=['Roll No', 'Subject'])

# --- KPI CARDS ---
sch_count = totals_df['School'].nunique()
dist_avg = subj_df['Percentage'].mean()
best_school = totals_df.groupby('School')['Percentage'].mean().idxmax()
best_school_avg = totals_df.groupby('School')['Percentage'].mean().max()

c1, c2, c3 = st.columns(3)
c1.markdown(f'<div class="card"><div class="card-title">Schools in District</div><div class="card-value">{sch_count:,}</div></div>', unsafe_allow_html=True)
c2.markdown(f'<div class="card"><div class="card-title">District Avg</div><div class="card-value">{dist_avg:.1f}%</div></div>', unsafe_allow_html=True)
c3.markdown(f'<div class="card"><div class="card-title">Top School Avg</div><div class="card-value">{best_school_avg:.1f}%</div></div>', unsafe_allow_html=True)

st.markdown(f"<p style='text-align:center; color:#A3C1AD; font-size:1.2rem;'>🏆 <b>Top School in {selected_district}:</b> {best_school}</p>", unsafe_allow_html=True)
st.divider()

# --- Graph 1: School Leaderboard (Bubble Chart) ---
st.subheader(f"1. School Leaderboard in {selected_district}")
school_stats = totals_df.groupby('School').agg(
    Avg_Percentage=('Percentage', 'mean'),
    Student_Count=('Roll No', 'nunique')
).reset_index().sort_values('Avg_Percentage', ascending=False).head(20)

fig_bubble = px.scatter(school_stats, x='Avg_Percentage', y='School', 
                        size='Student_Count', color='Avg_Percentage',
                        color_continuous_scale=['#4B5320', '#A3C1AD'], 
                        template="plotly_dark", size_max=50)
fig_bubble.update_layout(height=600, yaxis={'categoryorder':'total ascending'}, xaxis_title="Average Overall Percentage", yaxis_title="")
st.plotly_chart(fig_bubble, use_container_width=True, config={'displayModeBar': False})

st.divider()

# --- COMPARISON SECTION ---
st.subheader("Head-to-Head School Comparison")
all_schools = sorted(dist_df['School'].unique())
selected_schools = st.multiselect("Select 2 or more schools to compare:", all_schools, default=all_schools[:2] if len(all_schools) >= 2 else all_schools)

if selected_schools:
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<h4 style='text-align:center;'>2. Subject-by-Subject Averages</h4>", unsafe_allow_html=True)
        comp_subj = subj_df[subj_df['School'].isin(selected_schools)]
        radar_data = comp_subj.groupby(['School', 'Subject'])['Percentage'].mean().reset_index()
        
        fig_radar = px.line_polar(radar_data, r='Percentage', theta='Subject', color='School',
                                  line_close=True, range_r=[0, 100], color_discrete_sequence=olive_colors, template="plotly_dark")
        fig_radar.update_traces(fill='toself', opacity=0.6, line_shape='spline')
        fig_radar.update_layout(height=500)
        st.plotly_chart(fig_radar, use_container_width=True, config={'displayModeBar': False})
        
    with col2:
        st.markdown("<h4 style='text-align:center;'>3. Grade Composition</h4>", unsafe_allow_html=True)
        comp_totals = totals_df[totals_df['School'].isin(selected_schools)]
        if not comp_totals.empty:
            grade_counts = comp_totals.groupby(['School', 'Grade']).size().reset_index(name='Count')
            school_totals = comp_totals.groupby('School').size().reset_index(name='Total')
            grade_dist = pd.merge(grade_counts, school_totals, on='School')
            grade_dist['Percentage_100'] = (grade_dist['Count'] / grade_dist['Total']) * 100
            
            fig_stack = px.bar(grade_dist, x='School', y='Percentage_100', color='Grade', 
                               color_discrete_sequence=olive_colors, template="plotly_dark", barmode='stack', text=grade_dist['Percentage_100'].apply(lambda x: f'{x:.1f}%'))
            fig_stack.update_traces(textposition='inside')
            fig_stack.update_layout(height=500, yaxis_title="Percentage of Students (%)", xaxis_title="")
            st.plotly_chart(fig_stack, use_container_width=True, config={'displayModeBar': False})