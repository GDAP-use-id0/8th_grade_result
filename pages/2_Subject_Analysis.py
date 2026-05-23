import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Subject Analysis", layout="wide")
df = st.session_state.get('df')

st.title("📚 Subject Deep-Dive")

subjects = [sub for sub in df['Subject'].unique() if sub != 'Total Marks']
selected_subject = st.selectbox("Select a Subject", subjects)
subj_df = df[df['Subject'] == selected_subject]

olive_colors = ['#8A9A5B', '#A3C1AD', '#4B5320', '#6B8E23', '#D0F0C0']

# --- Graph 1: District Comparison (Bar) ---
st.subheader(f"1. Average {selected_subject} Score by District")
dist_avg = subj_df.groupby('District Name')['Percentage'].mean().reset_index()
fig_dist = px.bar(dist_avg, x='District Name', y='Percentage', 
                  color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
st.plotly_chart(fig_dist, use_container_width=True, config={'displayModeBar': False})

col1, col2 = st.columns(2)

# --- Graph 2: Score Distribution (Smooth Histogram) ---
with col1:
    st.subheader(f"2. Score Distribution")
    fig_hist = px.histogram(subj_df, x='Percentage', nbins=15,
                            color_discrete_sequence=['#A3C1AD'], opacity=0.8,
                            template="plotly_dark")
    fig_hist.update_layout(yaxis_title="Number of Students")
    st.plotly_chart(fig_hist, use_container_width=True, config={'displayModeBar': False})

# --- Graph 3: Top 10 Schools in this Subject (Box Plot) ---
with col2:
    st.subheader(f"3. Top 10 Schools in {selected_subject}")
    # Find top 10 schools by average
    top_schools = subj_df.groupby('School')['Percentage'].mean().nlargest(10).index
    top_school_df = subj_df[subj_df['School'].isin(top_schools)]
    
    fig_top = px.box(top_school_df, x='School', y='Percentage', 
                     color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
    fig_top.update_layout(xaxis={'categoryorder':'mean descending'})
    st.plotly_chart(fig_top, use_container_width=True, config={'displayModeBar': False})