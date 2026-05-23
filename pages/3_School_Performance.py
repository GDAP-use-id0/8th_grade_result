import streamlit as st
import plotly.express as px

st.set_page_config(page_title="School Performance", page_icon="🏫", layout="wide")

if 'df' not in st.session_state:
    st.warning("Please go to the main page to load the data first.")
    st.stop()

df = st.session_state['df']
st.title("🏫 School Performance")

# Get overall totals for each school
totals_df = df[df['Subject'] == 'Total Marks']

# Top Schools
st.subheader("Top 10 Schools Overall")
top_schools = totals_df.groupby('School')['Percentage'].mean().reset_index()
top_schools = top_schools.sort_values('Percentage', ascending=False).head(10)

fig_top = px.bar(top_schools, x='School', y='Percentage', 
                 color='Percentage', color_continuous_scale='Viridis',
                 title="Top 10 Schools by Average Student Percentage")
st.plotly_chart(fig_top, use_container_width=True)

# Compare Specific Schools
st.subheader("Compare Specific Schools")
all_schools = sorted(df['School'].unique())
selected_schools = st.multiselect("Select schools to compare", all_schools, default=all_schools[:2])

if selected_schools:
    comp_df = df[(df['School'].isin(selected_schools)) & (df['Subject'] != 'Total Marks')]
    fig_comp = px.box(comp_df, x='School', y='Percentage', color='School',
                      title="Spread of Student Percentages by School")
    st.plotly_chart(fig_comp, use_container_width=True)