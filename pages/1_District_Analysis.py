import streamlit as st
import plotly.express as px

st.set_page_config(page_title="District Analysis", layout="wide")
df = st.session_state.get('df')

st.title("🗺️ District Performance Hub")

selected_district = st.selectbox("Select a District", df['District Name'].unique())
dist_df = df[(df['District Name'] == selected_district) & (df['Subject'] != 'Total Marks')]

st.markdown("### Score Distribution Across Schools")
# Violin plots look incredibly premium and smooth compared to box plots
fig_violin = px.violin(dist_df, x="School", y="Percentage", color="School", 
                       box=True, points="all", hover_data=["Student Name", "Subject"],
                       title=f"Detailed Score Density in {selected_district}",
                       template="plotly_white")
fig_violin.update_layout(showlegend=False)
st.plotly_chart(fig_violin, use_container_width=True, config={'displayModeBar': False})