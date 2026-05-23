import streamlit as st
import plotly.express as px

st.set_page_config(page_title="District Analysis", layout="wide")
df = st.session_state.get('df')

st.title("🗺️ District Performance Hub")

selected_district = st.selectbox("Select a District", df['District Name'].unique())
dist_df = df[df['District Name'] == selected_district]

# Base color sequence for the Olive theme
olive_colors = ['#8A9A5B', '#A3C1AD', '#4B5320', '#6B8E23', '#D0F0C0']

# --- Graph 1: Average Percentage by School (Bar Chart) ---
st.subheader("1. School Leaderboard (Average %)")
school_avg = dist_df[dist_df['Subject'] != 'Total Marks'].groupby('School')['Percentage'].mean().reset_index()
school_avg = school_avg.sort_values('Percentage', ascending=True)

fig_bar = px.bar(school_avg, x='Percentage', y='School', orientation='h',
                 color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
fig_bar.update_layout(xaxis_title="Average Percentage", yaxis_title="")
st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})

col1, col2 = st.columns(2)

# --- Graph 2: Subject Performance Spread (Box Plot) ---
with col1:
    st.subheader("2. Subject Spread")
    subj_df = dist_df[dist_df['Subject'] != 'Total Marks']
    fig_box = px.box(subj_df, x='Subject', y='Percentage', color='Subject',
                     color_discrete_sequence=olive_colors, template="plotly_dark")
    fig_box.update_layout(showlegend=False)
    st.plotly_chart(fig_box, use_container_width=True, config={'displayModeBar': False})

# --- Graph 3: Grade Distribution (Donut Chart) ---
with col2:
    st.subheader("3. Overall Grade Distribution")
    grade_df = dist_df[dist_df['Subject'] == 'Total Marks'].dropna(subset=['Grade'])
    grade_counts = grade_df['Grade'].value_counts().reset_index()
    grade_counts.columns = ['Grade', 'Count']
    grade_counts = grade_counts.sort_values('Grade')
    
    fig_pie = px.pie(grade_counts, values='Count', names='Grade', hole=0.5,
                     color_discrete_sequence=olive_colors, template="plotly_dark")
    st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})