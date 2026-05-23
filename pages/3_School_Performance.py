import streamlit as st
import pandas as pd # <--- ADDED THIS CRITICAL IMPORT
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Student Report", layout="wide")

# CSS for Dark/Olive Student Profile Card
st.markdown("""
<style>
    .profile-card {
        background: #111111;
        border: 2px solid #8A9A5B;
        padding: 25px;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.5);
    }
    .profile-text { font-size: 1.2rem; margin: 5px 0; color: #A3C1AD; }
    .profile-val { color: #FFFFFF; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

df = st.session_state.get('df')
st.title("🧑‍🎓 Individual Student Profile")

search_roll = st.selectbox("Search by Roll Number", [""] + list(df['Roll No'].unique()))

if search_roll:
    student_data = df[df['Roll No'] == search_roll]
    name = student_data['Student Name'].iloc[0]
    father = student_data['Father Name'].iloc[0]
    school = student_data['School'].iloc[0]
    dob = student_data['DOB'].iloc[0]
    district = student_data['District Name'].iloc[0]
    
    # Profile Card
    st.markdown(f"""
    <div class="profile-card">
        <h2 style="color: #8A9A5B; margin-top: 0;">{name.title()}</h2>
        <div class="profile-text">Roll No: <span class="profile-val">{search_roll}</span> | DOB: <span class="profile-val">{dob}</span></div>
        <div class="profile-text">Guardian: <span class="profile-val">{father.title()}</span></div>
        <div class="profile-text">School: <span class="profile-val">{school}</span></div>
    </div>
    <br>
    """, unsafe_allow_html=True)
    
    subjects_df = student_data[student_data['Subject'] != 'Total Marks']
    totals_df = student_data[student_data['Subject'] == 'Total Marks']
    
    col1, col2, col3 = st.columns(3)
    
    # --- Graph 1: Academic Radar ---
    with col1:
        st.markdown("<h4 style='text-align:center;'>1. Skill Radar</h4>", unsafe_allow_html=True)
        fig_radar = px.line_polar(subjects_df, r='Percentage', theta='Subject', line_close=True,
                                  range_r=[0, 100], color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
        fig_radar.update_traces(fill='toself', line_shape='spline')
        st.plotly_chart(fig_radar, use_container_width=True, config={'displayModeBar': False})

    # --- Graph 2: Overall Score Gauge ---
    with col2:
        st.markdown("<h4 style='text-align:center;'>2. Overall Performance</h4>", unsafe_allow_html=True)
        final_pct = totals_df['Percentage'].iloc[0] if not totals_df.empty else 0
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = final_pct,
            domain = {'x': [0, 1], 'y': [0, 1]},
            gauge = {
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "white"},
                'bar': {'color': "#8A9A5B"},
                'bgcolor': "#111111",
                'borderwidth': 2,
                'bordercolor': "#333333",
            }))
        fig_gauge.update_layout(template="plotly_dark", height=300, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True, config={'displayModeBar': False})

    # --- Graph 3: Student vs District Average ---
    with col3:
        st.markdown("<h4 style='text-align:center;'>3. Vs District Average</h4>", unsafe_allow_html=True)
        # Calculate district averages for the same subjects
        dist_avg = df[(df['District Name'] == district) & (df['Subject'] != 'Total Marks')]
        dist_avg = dist_avg.groupby('Subject')['Percentage'].mean().reset_index()
        dist_avg['Type'] = 'District Average'
        
        # Format student data
        stud_scores = subjects_df[['Subject', 'Percentage']].copy()
        stud_scores['Type'] = 'Student'
        
        # This will now work perfectly because 'pandas' is imported
        comp_df = pd.concat([stud_scores, dist_avg])
        
        fig_comp = px.bar(comp_df, x='Subject', y='Percentage', color='Type', barmode='group',
                          color_discrete_map={'Student': '#8A9A5B', 'District Average': '#444444'},
                          template="plotly_dark")
        fig_comp.update_layout(xaxis_title="", yaxis_title="Percentage")
        st.plotly_chart(fig_comp, use_container_width=True, config={'displayModeBar': False})
        
    st.markdown("### Raw Marks Breakdown")
    display_cols = ['Subject', 'Obtained Marks', 'Max Marks', 'Percentage', 'Grade']
    st.dataframe(subjects_df[display_cols], hide_index=True, use_container_width=True)