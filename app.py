import streamlit as st
import pandas as pd
import plotly.express as px

# Set page configuration FIRST
st.set_page_config(page_title="Edu-Analytics Portal", page_icon="🎓", layout="wide")

# --- CUSTOM CSS FOR "WOW FACTOR" CARDS ---
st.markdown("""
<style>
    .css-18e3th9 { padding-top: 2rem; }
    .card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
        margin-bottom: 20px;
        border-top: 4px solid #4C51BF;
    }
    .card-title { color: #718096; font-size: 1.1rem; font-weight: 600; text-transform: uppercase; }
    .card-value { color: #2D3748; font-size: 2.5rem; font-weight: 800; margin: 10px 0; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv("student_data.csv")
    df['Percentage'] = df['Percentage'].astype(str).str.replace('%', '', regex=False)
    df['Percentage'] = pd.to_numeric(df['Percentage'], errors='coerce')
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("Dataset not found. Please upload 'student_data.csv'.")
    st.stop()

st.session_state['df'] = df

# --- HEADER ---
st.title("🎓 Education Analytics Portal")
st.markdown("Welcome to the interactive student performance dashboard. Explore metrics across districts, schools, and subjects.")

# --- DATASET OVERVIEW ---
with st.expander("📖 About the Dataset (Click to Expand)", expanded=False):
    st.markdown("""
    **Dataset Overview:**
    This dataset contains academic performance records for students across various districts and schools.
    * **Demographics:** Roll No, Student Name, Father Name, Date of Birth (DOB).
    * **Geography:** District ID, Center ID, District Name, School.
    * **Academics:** Subject-wise breakdown (Urdu, English, Mathematics, Science) along with Total Marks.
    * **Scoring:** Max Marks, Obtained Marks, Percentage, and Final Grade.
    """)
    st.dataframe(df.head(5), use_container_width=True)

# --- KPI CARDS ---
subject_df = df[df['Subject'] != 'Total Marks']
avg_pct = subject_df['Percentage'].mean()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f'<div class="card"><div class="card-title">Total Students</div><div class="card-value">{df["Roll No"].nunique():,}</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="card"><div class="card-title">Districts</div><div class="card-value">{df["District Name"].nunique():,}</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="card"><div class="card-title">Schools Evaluated</div><div class="card-value">{df["School"].nunique():,}</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown(f'<div class="card"><div class="card-title">Global Average</div><div class="card-value">{avg_pct:.1f}%</div></div>', unsafe_allow_html=True)

st.divider()

# --- SMOOTH VISUALS ---
col_v1, col_v2 = st.columns(2)

with col_v1:
    st.subheader("Regional Hierarchy")
    # Sunburst is amazing for wow factor - shows District -> School -> Grade
    sunburst_df = df[df['Subject'] == 'Total Marks'].dropna(subset=['Grade'])
    fig_sun = px.sunburst(sunburst_df, path=['District Name', 'School', 'Grade'], 
                          title="Distribution by District & School",
                          color='Percentage', color_continuous_scale='Purp')
    # Make it smooth by removing the modebar
    st.plotly_chart(fig_sun, use_container_width=True, config={'displayModeBar': False})

with col_v2:
    st.subheader("Overall Grade Spread")
    grade_counts = df[df['Subject'] == 'Total Marks']['Grade'].value_counts().reset_index()
    grade_counts.columns = ['Grade', 'Count']
    grade_counts = grade_counts.sort_values(by='Grade')
    
    # Using an area chart with spline interpolation for a smooth, non-pixely look
    fig_grades = px.area(grade_counts, x='Grade', y='Count', title="Grade Frequencies", 
                         markers=True, color_discrete_sequence=['#4C51BF'])
    fig_grades.update_traces(line_shape='spline', fill='tozeroy') # Makes the line curvy and smooth
    st.plotly_chart(fig_grades, use_container_width=True, config={'displayModeBar': False})