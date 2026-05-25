import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Subject Analysis", layout="wide")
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

st.title("📚 Subject Deep-Dive")

subjects = [sub for sub in df['Subject'].unique() if sub != 'Total Marks']
selected_subject = st.selectbox("Select a Subject", subjects)

# Clean duplicates for accurate counts
subj_df = df[df['Subject'] == selected_subject].drop_duplicates(subset=['Roll No'])

# --- KPI CARDS ---
s_students = len(subj_df)
s_avg = subj_df['Percentage'].mean()
top_dist_name = subj_df.groupby('District Name')['Percentage'].mean().idxmax()
a_plus_count = len(subj_df[subj_df['Grade'] == 'A+'])

c1, c2, c3, c4 = st.columns(4)
c1.markdown(f'<div class="card"><div class="card-title">Students Tested</div><div class="card-value">{s_students:,}</div></div>', unsafe_allow_html=True)
c2.markdown(f'<div class="card"><div class="card-title">Subject Avg</div><div class="card-value">{s_avg:.1f}%</div></div>', unsafe_allow_html=True)
c3.markdown(f'<div class="card"><div class="card-title">Best District</div><div class="card-value" style="font-size:1.5rem;">{top_dist_name}</div></div>', unsafe_allow_html=True)
c4.markdown(f'<div class="card"><div class="card-title">A+ Grades</div><div class="card-value">{a_plus_count:,}</div></div>', unsafe_allow_html=True)

st.divider()

# --- Graph 1: District Comparison ---
st.subheader(f"1. Average {selected_subject} Score by District")
dist_avg = subj_df.groupby('District Name')['Percentage'].mean().reset_index()
fig_dist = px.bar(dist_avg, x='District Name', y='Percentage', color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
st.plotly_chart(fig_dist, use_container_width=True, config={'displayModeBar': False})

# --- Graph 2: Score Distribution (Made FULL WIDTH & BIGGER) ---
st.subheader(f"2. Score Distribution")
fig_hist = px.histogram(subj_df, x='Percentage', nbins=20, color_discrete_sequence=['#A3C1AD'], opacity=0.8, template="plotly_dark")
fig_hist.update_layout(yaxis_title="Number of Students", height=500) # Increased height
st.plotly_chart(fig_hist, use_container_width=True, config={'displayModeBar': False})

# --- Graph 3: Top 10 Schools (MADE FULL WIDTH & TALLER) ---
st.subheader(f"3. Top 10 Schools in {selected_subject}")
top_schools = subj_df.groupby('School')['Percentage'].mean().nlargest(10).index
top_school_df = subj_df[subj_df['School'].isin(top_schools)]

fig_top_sch = px.box(top_school_df, x='School', y='Percentage', color_discrete_sequence=['#8A9A5B'], template="plotly_dark")
# Added height=600 to make it much taller
fig_top_sch.update_layout(height=600, xaxis={'categoryorder':'mean descending'}, xaxis_title="")
st.plotly_chart(fig_top_sch, use_container_width=True, config={'displayModeBar': False})

st.divider()

# --- Graph 4: Top 10 Students in this Subject (MADE FULL WIDTH) ---
st.subheader(f"4. Top 10 Students in {selected_subject}")
top_studs = subj_df.nlargest(10, 'Percentage')
top_studs['Label'] = top_studs['Student Name'].str.title() + " (" + top_studs['Roll No'].astype(str) + ")"
top_studs = top_studs.sort_values('Percentage', ascending=True)

fig_top_std = px.bar(top_studs, x='Percentage', y='Label', orientation='h', color_discrete_sequence=['#A3C1AD'], template="plotly_dark")
fig_top_std.update_layout(height=500, xaxis_title="Percentage", yaxis_title="")
st.plotly_chart(fig_top_std, use_container_width=True, config={'displayModeBar': False})