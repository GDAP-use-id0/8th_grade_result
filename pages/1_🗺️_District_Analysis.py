import streamlit as st
import plotly.express as px

st.set_page_config(page_title="District Analysis", page_icon="🗺️", layout="wide")
st.logo("logo.png")

df = st.session_state.get('df')
olive_colors = ['#8A9A5B', '#A3C1AD', '#4B5320', '#6B8E23', '#D0F0C0']
st.markdown("""
<style>
    .card { background-color: #121212; border-radius: 10px; padding: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.5); text-align: center; margin-bottom: 20px; border-top: 4px solid #8A9A5B; }
    .card-title { color: #A3C1AD; font-size: 1.1rem; font-weight: 600; text-transform: uppercase; }
    .card-value { color: #FFFFFF; font-size: 2.5rem; font-weight: 800; margin: 10px 0; }
</style>
""", unsafe_allow_html=True)

st.title("🗺️ District Performance Hub")

# Global Comparison
col_g1, col_g2 = st.columns(2)
with col_g1:
    dist_avg_global = df[df['Subject'] != 'Total Marks'].groupby('District Name')['Percentage'].mean().reset_index().sort_values('Percentage', ascending=False)
    fig_g1 = px.bar(dist_avg_global, x='District Name', y='Percentage', color_discrete_sequence=['#8A9A5B'], template="plotly_dark", title="Average Score by District")
    fig_g1.update_layout(xaxis_title="", yaxis_title="Average Percentage")
    st.plotly_chart(fig_g1, use_container_width=True, config={'displayModeBar': False})
with col_g2:
    fig_g2 = px.box(df[df['Subject'] != 'Total Marks'], x='District Name', y='Percentage', color='District Name', color_discrete_sequence=olive_colors, template="plotly_dark", title="Score Distribution per District")
    fig_g2.update_layout(showlegend=False, xaxis_title="", yaxis_title="Percentage Spread")
    st.plotly_chart(fig_g2, use_container_width=True, config={'displayModeBar': False})

st.divider()

# Specific District
selected_district = st.selectbox("📍 Select a District to Analyze Closely", df['District Name'].unique())
dist_df = df[df['District Name'] == selected_district]

# --- KPI CARDS ---
d_students = dist_df['Roll No'].nunique()
d_schools = dist_df['School'].nunique()
d_avg = dist_df[dist_df['Subject'] != 'Total Marks']['Percentage'].mean()
best_sub = dist_df[dist_df['Subject'] != 'Total Marks'].groupby('Subject')['Percentage'].mean().idxmax()

c1, c2, c3, c4 = st.columns(4)
c1.markdown(f'<div class="card"><div class="card-title">Students</div><div class="card-value">{d_students:,}</div></div>', unsafe_allow_html=True)
c2.markdown(f'<div class="card"><div class="card-title">Schools</div><div class="card-value">{d_schools:,}</div></div>', unsafe_allow_html=True)
c3.markdown(f'<div class="card"><div class="card-title">District Avg</div><div class="card-value">{d_avg:.1f}%</div></div>', unsafe_allow_html=True)
c4.markdown(f'<div class="card"><div class="card-title">Top Subject</div><div class="card-value" style="font-size:1.8rem;">{best_sub}</div></div>', unsafe_allow_html=True)

st.divider()

col_a, col_b = st.columns(2)

# --- Graph 1: Top 10 Schools ---
with col_a:
    st.subheader("1. Top 10 Schools (Average %)")
    # Filter to top 10 to keep it clean
    school_avg = dist_df[dist_df['Subject'] != 'Total Marks'].groupby('School')['Percentage'].mean().reset_index().nlargest(10, 'Percentage').sort_values('Percentage', ascending=True)
    fig_bar = px.bar(school_avg, x='Percentage', y='School', orientation='h', color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
    fig_bar.update_layout(xaxis_title="Average Percentage", yaxis_title="")
    st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})

# --- Graph 2: Top 10 Students ---
with col_b:
    st.subheader("2. Top 10 Students Overall")
    # Drop duplicates to prevent double counting, then get top 10
    top_students = dist_df[dist_df['Subject'] == 'Total Marks'].drop_duplicates(subset=['Roll No']).nlargest(10, 'Percentage')
    # Combine name and roll number for unique labels
    top_students['Label'] = top_students['Student Name'].str.title() + " (" + top_students['Roll No'].astype(str) + ")"
    top_students = top_students.sort_values('Percentage', ascending=True)
    
    fig_stud = px.bar(top_students, x='Percentage', y='Label', orientation='h', color_discrete_sequence=['#A3C1AD'], template="plotly_dark")
    fig_stud.update_layout(xaxis_title="Total Percentage", yaxis_title="")
    st.plotly_chart(fig_stud, use_container_width=True, config={'displayModeBar': False})

col_c, col_d = st.columns(2)

# --- Graph 3: Subject Spread ---
with col_c:
    st.subheader("3. Subject Spread")
    subj_df = dist_df[dist_df['Subject'] != 'Total Marks']
    fig_box = px.box(subj_df, x='Subject', y='Percentage', color='Subject', color_discrete_sequence=olive_colors, template="plotly_dark")
    fig_box.update_layout(showlegend=False)
    st.plotly_chart(fig_box, use_container_width=True, config={'displayModeBar': False})

# --- Graph 4: Grade Distribution ---
with col_d:
    st.subheader("4. Overall Grade Distribution")
    grade_df = dist_df[dist_df['Subject'] == 'Total Marks'].drop_duplicates(subset=['Roll No']).dropna(subset=['Grade'])
    grade_counts = grade_df['Grade'].value_counts().reset_index()
    grade_counts.columns = ['Grade', 'Count']
    grade_counts = grade_counts.sort_values('Grade')
    
    fig_pie = px.pie(grade_counts, values='Count', names='Grade', hole=0.5, color_discrete_sequence=olive_colors, template="plotly_dark")
    st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})