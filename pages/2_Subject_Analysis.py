import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Subject Analysis", page_icon="📚", layout="wide")

if 'df' not in st.session_state:
    st.warning("Please go to the main page to load the data first.")
    st.stop()

df = st.session_state['df']
st.title("📚 Subject Analysis")

# Get list of subjects (excluding Total Marks)
subjects = [sub for sub in df['Subject'].unique() if sub != 'Total Marks']
selected_subject = st.selectbox("Select a Subject", subjects)

# Filter data
subj_df = df[df['Subject'] == selected_subject]

# Distribution of marks for the selected subject
st.subheader(f"Marks Distribution for {selected_subject}")
fig_dist = px.histogram(subj_df, x='Percentage', nbins=20, 
                        title=f"Score Frequencies in {selected_subject}",
                        color_discrete_sequence=['#ff7f0e'])
st.plotly_chart(fig_dist, use_container_width=True)

# Compare this subject across districts
st.subheader("Average Subject Score by District")
dist_subj_perf = subj_df.groupby('District Name')['Percentage'].mean().reset_index()
fig_dist_comp = px.bar(dist_subj_perf, x='District Name', y='Percentage', 
                       color='Percentage', title=f"{selected_subject} Performance Across Districts")
st.plotly_chart(fig_dist_comp, use_container_width=True)