import streamlit as st
import pandas as pd
import pymongo
import plotly.express as px

# Set page configuration
st.set_page_config(page_title="Grade 8 Edu-Analytics", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")

st.logo("logo.png")
st.sidebar.markdown("## 📊 Overview") 

# --- CUSTOM CSS FOR BLACK & OLIVE THEME ---
st.markdown("""
<style>
    .card {
        background-color: #121212;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.5);
        text-align: center;
        margin-bottom: 20px;
        border-top: 4px solid #8A9A5B; 
    }
    .card-title { color: #A3C1AD; font-size: 1.1rem; font-weight: 600; text-transform: uppercase; }
    .card-value { color: #FFFFFF; font-size: 2.5rem; font-weight: 800; margin: 10px 0; }
</style>
""", unsafe_allow_html=True)

# Shared color palette
olive_colors = ['#8A9A5B', '#A3C1AD', '#4B5320', '#6B8E23', '#D0F0C0', '#556B2F']

@st.cache_data(ttl=600)
def load_data():
    client = pymongo.MongoClient(st.secrets["MONGO_URI"])
    db = client["education_db"] 
    collection = db["student_marks"]
    
    data = list(collection.find())
    
    if not data:
        raise ValueError("Successfully connected to MongoDB, but the collection is empty! Please run the upload script.")
        
    df = pd.DataFrame(data)
    
    if '_id' in df.columns:
        df = df.drop(columns=['_id'])
        
    # Global Deduplication & Cleaning
    df = df.drop_duplicates(subset=['Roll No', 'Subject'], keep='first')
    df['Percentage'] = df['Percentage'].astype(str).str.replace('%', '', regex=False)
    df['Percentage'] = pd.to_numeric(df['Percentage'], errors='coerce')
    
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Failed to load Data: {e}")
    st.stop()

st.session_state['df'] = df

# --- HEADER ---
st.title("🎓 Grade 8 Education Analytics Portal")
st.markdown("Welcome to the **Grade 8** interactive student performance dashboard. Use the sidebar to navigate through detailed district, subject, and individual student reports.")

# --- DATASET OVERVIEW (Expander) ---
with st.expander("📖 About the Grade 8 Dataset (Click to Expand)", expanded=False):
    st.markdown("""
    **Dataset Overview:**
    This dataset contains academic performance records specifically for **Grade 8** students across various districts and schools.
    * **Demographics:** Roll No, Student Name, Father Name, Date of Birth (DOB).
    * **Geography:** District ID, Center ID, District Name, School.
    * **Academics:** Subject-wise breakdown (Urdu, English, Mathematics, Science) along with Total Marks.
    * **Scoring:** Max Marks, Obtained Marks, Percentage, and Final Grade.
    """)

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

st.divider()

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

# Graph 3: The Sunburst
st.subheader("Hierarchical Performance Spread")
st.markdown("<span style='color:#A3C1AD; font-size:0.9em;'>Click on a District or School to zoom in. Click the center to zoom back out.</span>", unsafe_allow_html=True)

# We use the totals_df to show where grades are coming from geographically
fig_sun = px.sunburst(totals_df, path=['District Name', 'School', 'Grade'], 
                      color_discrete_sequence=olive_colors, template="plotly_dark")
fig_sun.update_layout(height=600, margin=dict(t=10, l=10, r=10, b=10))
st.plotly_chart(fig_sun, use_container_width=True, config={'displayModeBar': False})