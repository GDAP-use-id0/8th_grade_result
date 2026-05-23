import streamlit as st
import pandas as pd
import plotly.express as px

# Set page configuration
st.set_page_config(page_title="Education Dashboard", page_icon="📊", layout="wide")

# Function to load and clean data
@st.cache_data
def load_data():
    # Load the CSV file
    df = pd.read_csv("student_data.csv")
    
    # Robustly clean the 'Percentage' column
    # 1. Force it to be a string (just in case)
    # 2. Replace the '%' sign
    # 3. Convert to numeric (errors='coerce' will turn any completely broken text into NaN/blank)
    df['Percentage'] = df['Percentage'].astype(str).str.replace('%', '', regex=False)
    df['Percentage'] = pd.to_numeric(df['Percentage'], errors='coerce')
        
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("Dataset not found. Please upload 'student_data.csv' to the repository.")
    st.stop()

# --- MAIN DASHBOARD ---
st.title("📊 Education Executive Summary")
# ... (rest of your app.py code remains exactly the same below this point)

# Calculate KPIs
total_students = df['Roll No'].nunique()
total_schools = df['School'].nunique()
total_districts = df['District Name'].nunique()

# For overall performance, we filter out "Total Marks" rows to get average subject percentage
subject_df = df[df['Subject'] != 'Total Marks']
avg_percentage = subject_df['Percentage'].mean()

# Display KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Students", f"{total_students:,}")
col2.metric("Total Schools", f"{total_schools:,}")
col3.metric("Districts", f"{total_districts:,}")
col4.metric("Avg Percentage", f"{avg_percentage:.2f}%")

st.divider()

# Grade Distribution Chart
st.subheader("Overall Grade Distribution")
grade_counts = df[df['Subject'] == 'Total Marks']['Grade'].value_counts().reset_index()
grade_counts.columns = ['Grade', 'Count']
# Sort grades logically
grade_counts = grade_counts.sort_values(by='Grade')

fig_grades = px.bar(grade_counts, x='Grade', y='Count', text='Count', 
                    color='Grade', title="Number of Students per Final Grade")
st.plotly_chart(fig_grades, use_container_width=True)

# Save the dataframe to session state so other pages can use it without reloading
st.session_state['df'] = df