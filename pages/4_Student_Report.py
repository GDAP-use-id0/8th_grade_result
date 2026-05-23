import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Student Report", page_icon="🧑‍🎓", layout="wide")

if 'df' not in st.session_state:
    st.warning("Please go to the main page to load the data first.")
    st.stop()

df = st.session_state['df']
st.title("🧑‍🎓 Individual Student Report")

# Search mechanism
all_rolls = df['Roll No'].unique()
search_roll = st.selectbox("Search by Roll Number", [""] + list(all_rolls))

if search_roll:
    student_data = df[df['Roll No'] == search_roll]
    
    # Extract basic info
    name = student_data['Student Name'].iloc[0]
    father = student_data['Father Name'].iloc[0]
    school = student_data['School'].iloc[0]
    dob = student_data['DOB'].iloc[0]
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Name:** {name.title()}")
        st.write(f"**Father's Name:** {father.title()}")
    with col2:
        st.write(f"**School:** {school}")
        st.write(f"**DOB:** {dob}")
        
    st.divider()
    
    # Separate subjects from the "Total Marks" row
    subjects_df = student_data[student_data['Subject'] != 'Total Marks']
    totals_df = student_data[student_data['Subject'] == 'Total Marks']
    
    col_chart, col_table = st.columns([1.5, 1])
    
    with col_chart:
        # Create a Radar Chart for subjects
        fig_radar = px.line_polar(subjects_df, r='Percentage', theta='Subject', line_close=True,
                                  title=f"Academic Profile: {name.title()}",
                                  range_r=[0, 100], markers=True)
        fig_radar.update_traces(fill='toself')
        st.plotly_chart(fig_radar, use_container_width=True)
        
    with col_table:
        st.subheader("Marks Breakdown")
        display_cols = ['Subject', 'Obtained Marks', 'Max Marks', 'Percentage', 'Grade']
        st.dataframe(subjects_df[display_cols], hide_index=True)
        
        if not totals_df.empty:
            total_score = totals_df['Obtained Marks'].iloc[0]
            max_score = totals_df['Max Marks'].iloc[0]
            final_grade = totals_df['Grade'].iloc[0]
            final_pct = totals_df['Percentage'].iloc[0]
            
            st.success(f"**Final Score:** {total_score} / {max_score}")
            st.success(f"**Final Percentage:** {final_pct}%")
            st.info(f"**Overall Grade:** {final_grade}")