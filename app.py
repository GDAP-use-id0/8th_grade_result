import streamlit as st
import pandas as pd
import plotly.express as px

olive_colors = ['#8A9A5B', '#A3C1AD', '#4B5320', '#6B8E23', '#D0F0C0', '#556B2F']

# Set page configuration
st.set_page_config(page_title="Grade 8 Edu-Analytics", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")

st.logo("logo.png")

# --- CUSTOM CSS FOR BLACK & OLIVE THEME ---
st.markdown("""
<style>
    /* Your existing card CSS */
    .card { background-color: #121212; border-radius: 10px; padding: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.5); text-align: center; margin-bottom: 20px; border-top: 4px solid #8A9A5B; }
    .card-title { color: #A3C1AD; font-size: 1.1rem; font-weight: 600; text-transform: uppercase; }
    .card-value { color: #FFFFFF; font-size: 2.5rem; font-weight: 800; margin: 10px 0; }
    
    /* NEW: Rename "App" to "Overview" in the sidebar */
    [data-testid="stSidebarNav"] ul li:first-child a span:last-child {
        font-size: 0px; /* Hides the original "App" text */
    }
    [data-testid="stSidebarNav"] ul li:first-child a span:last-child::before {
        content: "📊 Overview"; /* Replaces it with your custom text and emoji */
        font-size: 16px; /* Restores the font size */
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv("student_data.csv")
    
    # --- GLOBAL DEDUPLICATION ---
    # This guarantees we only have ONE entry per student per subject 
    # (including one 'Total Marks' row per student) across the whole app.
    df = df.drop_duplicates(subset=['Roll No', 'Subject'], keep='first')
    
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
st.title("🎓 Grade 8 Education Analytics Portal")
st.markdown("Welcome to the **Grade 8** interactive student performance dashboard. Use the sidebar to navigate through detailed district, subject, and individual student reports.")

# --- DATASET OVERVIEW ---
with st.expander("📖 About the Grade 8 Dataset (Click to Expand)", expanded=False):
    st.markdown("""
    **Dataset Overview:**
    This dataset contains academic performance records specifically for **Grade 8** students across various districts and schools.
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
    st.markdown(f'<div class="card"><div class="card-title">Total Grade 8 Students</div><div class="card-value">{df["Roll No"].nunique():,}</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="card"><div class="card-title">Districts</div><div class="card-value">{df["District Name"].nunique():,}</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="card"><div class="card-title">Schools Evaluated</div><div class="card-value">{df["School"].nunique():,}</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown(f'<div class="card"><div class="card-title">Global Average</div><div class="card-value">{avg_pct:.1f}%</div></div>', unsafe_allow_html=True)

st.markdown("<br><h4 style='text-align: center; color: #8A9A5B;'>👈 Select a module from the sidebar to view analytical charts.</h4>", unsafe_allow_html=True)

# --- EXECUTIVE VISUALS ---
st.header("Executive Summary")

totals_df = df[df['Subject'] == 'Total Marks'].dropna(subset=['Grade'])

col_v1, col_v2 = st.columns(2)

# Graph 1: Smooth Area Chart for Global Grades
with col_v1:
    st.subheader("Global Grade Distribution")
    grade_counts = totals_df['Grade'].value_counts().reset_index()
    grade_counts.columns = ['Grade', 'Count']
    grade_counts = grade_counts.sort_values(by='Grade')
    
    fig_grades = px.area(grade_counts, x='Grade', y='Count', 
                         color_discrete_sequence=['#8A9A5B'], template="plotly_dark", markers=True)
    fig_grades.update_traces(line_shape='spline', fill='tozeroy', marker=dict(size=8, color='#FFFFFF'))
    fig_grades.update_layout(xaxis_title="", yaxis_title="Number of Students")
    st.plotly_chart(fig_grades, use_container_width=True, config={'displayModeBar': False})

# Graph 2: Top 5 Districts
with col_v2:
    st.subheader("Top 5 Districts (Overall %)")
    top_dist = subject_df.groupby('District Name')['Percentage'].mean().reset_index().nlargest(5, 'Percentage')
    
    fig_top_dist = px.bar(top_dist, x='Percentage', y='District Name', orientation='h',
                          color_discrete_sequence=['#A3C1AD'], template="plotly_dark", text=top_dist['Percentage'].apply(lambda x: f'{x:.1f}%'))
    fig_top_dist.update_traces(textposition='inside')
    fig_top_dist.update_layout(yaxis={'categoryorder':'total ascending'}, xaxis_title="", yaxis_title="")
    st.plotly_chart(fig_top_dist, use_container_width=True, config={'displayModeBar': False})

st.divider()

# --- NEW GRAPH 3 & 4: Hierarchical Breakdown Replacement ---
st.header("Performance Breakdown")
col_v3, col_v4 = st.columns(2)

# Graph 3: District Grade Composition (100% Stacked Bar)
with col_v3:
    st.subheader("District Grade Quality")
    st.markdown("<span style='color:#A3C1AD; font-size:0.9em;'>Proportion of final grades produced within each district.</span>", unsafe_allow_html=True)
    
    # Calculate 100% stacked percentages for accuracy
    grade_counts = totals_df.groupby(['District Name', 'Grade']).size().reset_index(name='Count')
    dist_totals = totals_df.groupby('District Name').size().reset_index(name='Total')
    grade_dist = pd.merge(grade_counts, dist_totals, on='District Name')
    grade_dist['Percentage_100'] = (grade_dist['Count'] / grade_dist['Total']) * 100
    
    fig_dist_grades = px.bar(grade_dist, x='District Name', y='Percentage_100', color='Grade',
                             color_discrete_sequence=olive_colors, template="plotly_dark", barmode='stack')
    fig_dist_grades.update_layout(height=450, yaxis_title="Percentage of Students (%)", xaxis_title="")
    st.plotly_chart(fig_dist_grades, use_container_width=True, config={'displayModeBar': False})

# Graph 4: Global Subject Strengths (Radar Chart)
with col_v4:
    st.subheader("Global Subject Averages")
    st.markdown("<span style='color:#A3C1AD; font-size:0.9em;'>Overall student proficiency across the 4 core subjects.</span>", unsafe_allow_html=True)
    
    # Calculate global average for each subject
    global_subj = df[df['Subject'] != 'Total Marks'].groupby('Subject')['Percentage'].mean().reset_index()
    
    fig_radar_global = px.line_polar(global_subj, r='Percentage', theta='Subject', line_close=True,
                                     range_r=[0, 100], color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
    fig_radar_global.update_traces(fill='toself', opacity=0.7, line_shape='spline')
    fig_radar_global.update_layout(height=450)
    st.plotly_chart(fig_radar_global, use_container_width=True, config={'displayModeBar': False})