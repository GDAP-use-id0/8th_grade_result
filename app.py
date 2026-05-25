import streamlit as st
import pandas as pd
import pymongo

# Set page configuration
st.set_page_config(page_title="Grade 8 Edu-Analytics", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")
st.logo("logo.png")

    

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



@st.cache_data(ttl=600) # Cache the data for 10 minutes so it doesn't overload your DB on every click
def load_data():
    # 1. Connect using the secure secret from Hugging Face
    # If you choose not to use secrets, replace st.secrets["MONGO_URI"] with your actual string inside quotes
    client = pymongo.MongoClient(st.secrets["MONGO_URI"])
    
    db = client['EducationResults']
    collection = db['EighthClass_2026']
    
    # 3. Pull the data and convert it to a Pandas DataFrame
    data = list(collection.find())
    # --- NEW SAFETY CATCH ---
    if not data:
        raise ValueError("Successfully connected to MongoDB, but the collection is empty! Please run the upload script.")
        
    df = pd.DataFrame(data)
    
    # MongoDB automatically adds an '_id' column; we drop it to keep the data clean
    if '_id' in df.columns:
        df = df.drop(columns=['_id'])
        
    # --- GLOBAL CLEANING ---
    df = df.drop_duplicates(subset=['Roll No', 'Subject'], keep='first')
    df['Percentage'] = df['Percentage'].astype(str).str.replace('%', '', regex=False)
    df['Percentage'] = pd.to_numeric(df['Percentage'], errors='coerce')
    
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Failed to connect to Database: {e}")
    st.stop()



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