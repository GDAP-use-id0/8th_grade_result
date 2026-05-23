import streamlit as st
import plotly.express as px

st.set_page_config(page_title="District Analysis", page_icon="🗺️", layout="wide")

if 'df' not in st.session_state:
    st.warning("Please go to the main page to load the data first.")
    st.stop()

df = st.session_state['df']
st.title("🗺️ District Analysis")

districts = df['District Name'].unique()
selected_district = st.selectbox("Select a District", districts)

# Filter data
dist_df = df[df['District Name'] == selected_district]

# Metrics
st.subheader(f"Performance in {selected_district}")
students_in_dist = dist_df['Roll No'].nunique()
st.metric("Total Students in District", students_in_dist)

# Filter for subjects only
subj_dist_df = dist_df[dist_df['Subject'] != 'Total Marks']

# Average Percentage by School in this District
st.subheader("Average Percentage by School")
school_perf = subj_dist_df.groupby('School')['Percentage'].mean().reset_index()
school_perf = school_perf.sort_values('Percentage', ascending=False)

fig_school = px.bar(school_perf, x='Percentage', y='School', orientation='h', 
                    title=f"School Rankings in {selected_district}", color='Percentage',
                    color_continuous_scale='Blues')
st.plotly_chart(fig_school, use_container_width=True)