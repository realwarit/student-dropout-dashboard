import streamlit as st
import pandas as pd
import plotly.express as px

# 1. ตั้งค่าหน้าจอ Dashboard
st.set_page_config(page_title="Student Dropout Analytics", page_icon="🎓", layout="wide")

# ==========================================
# 🎨 ตกแต่ง UI ด้วย Custom CSS
# ==========================================
st.markdown("""
<style>
div[data-testid="metric-container"] {
    background-color: #f8f9fa;
    border: 1px solid #e9ecef;
    padding: 15px;
    border-radius: 10px;
    box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

# --- ส่วนของ SIDEBAR (แถบด้านข้าง) ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2941/2941555.png", width=100)
st.sidebar.title("Data Config")
st.sidebar.markdown("---")

st.sidebar.header("📁 1. อัปโหลดข้อมูล")
uploaded_files = st.sidebar.file_uploader(
    "อัปโหลดไฟล์ CSV (2024 และ 2025)", 
    type="csv", 
    accept_multiple_files=True
)

if uploaded_files:
    # อ่านและรวมข้อมูล
    df_list = [pd.read_csv(file) for file in uploaded_files]
    df = pd.concat(df_list, ignore_index=True)

    # ส่วนของ Filter
    st.sidebar.markdown("---")
    st.sidebar.header("🔍 2. ตัวกรองข้อมูล (Filter)")
    years = sorted(df['Year'].unique())
    selected_year = st.sidebar.multiselect("📅 เลือกปีการศึกษา:", years, default=years)
    
    depts = sorted(df['Department'].unique())
    selected_dept = st.sidebar.multiselect("🏢 เลือกคณะ:", depts, default=depts)

    # กรองข้อมูล
    filtered_df = df[(df['Year'].isin(selected_year)) & (df['Department'].isin(selected_dept))]

    # ==========================================
    # 🔝 ส่วนที่ 1: บนสุด - แบนเนอร์ และ สถิติข้อมูล
    # ==========================================
    st.image("https://images.unsplash.com/photo-1523050854058-8df90110c9f1?q=80&w=2070&auto=format&fit=crop", use_container_width=True)
    
    st.title("🎓 Student Dropout Analytics Dashboard")
    st.markdown(f"**กำลังแสดงข้อมูลของปี:** `{', '.join(map(str, selected_year))}` | **จำนวนไฟล์ที่อัปโหลด:** `{len(uploaded_files)} ไฟล์`")
    st.markdown("---")
    
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    total_stu = len(filtered_df)
    dropout_count = filtered_df['Dropout'].sum()
    dropout_rate = (dropout_count / total_stu * 100) if total_stu > 0 else 0
    avg_gpa = filtered_df['GPA'].mean()

    kpi1.metric("👥 นักศึกษาทั้งหมด", f"{total_stu:,} คน")
    kpi2.metric("💔 จำนวนที่ลาออก", f"{int(dropout_count):,} คน")
    kpi3.metric("📉 อัตราการลาออก", f"{dropout_rate:.1f}%")
    kpi4.metric("⭐ GPA เฉลี่ย", f"{avg_gpa:.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ==========================================
    # 🏢 ส่วนที่ 2: ตรงกลาง - กราฟ
    # ==========================================
    color_map = {0: '#1abc9c', 1: '#ff6b81'}
    status_map = {0: 'สถานะ: ปกติ', 1: 'สถานะ: ลาออก'}
    
    filtered_df['Status_Label'] = filtered_df['Dropout'].map(status_map)
    color_map_label = {'สถานะ: ปกติ': '#1abc9c', 'สถานะ: ลาออก': '#ff6b81'}

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 จำนวนนักศึกษาแยกตามคณะ")
        fig_bar = px.histogram(
            filtered_df, x="Department", color="Status_Label",
            barmode="group", text_auto=True,
            color_discrete_map=color_map_label,
            labels={'Status_Label': 'สถานะการเรียน'}
        )
        fig_bar.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_bar, use_container_width=True)

    with col2:
        st.subheader("🍕 สัดส่วนการลาออกภาพรวม")
        fig_pie = px.pie(
            filtered_df, names="Status_Label",
            color="Status_Label",
            color_discrete_map=color_map_label,
            hole=0.45
        )
        fig_pie.update_traces(textinfo='percent+label', textfont_size=14)
        fig_pie.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_pie, use_container_width=True)

    # --- กราฟที่ 3 ---
    st.markdown("---")
    st.subheader("🧠 วิเคราะห์ปัจจัย: ค่าเฉลี่ยความเครียด (Stress Index) แยกตามคณะ")
    
    stress_analysis = filtered_df.groupby(['Department', 'Status_Label'])['Stress_Index'].mean().reset_index()

    fig_stress = px.bar(
        stress_analysis, 
        y="Department", 
        x="Stress_Index", 
        color="Status_Label",
        orientation='h', 
        barmode='group',
        text_auto='.2f',
        color_discrete_map=color_map_label,
        labels={'Stress_Index': 'ระดับความเครียดเฉลี่ย (1-10)', 'Department': 'คณะ'}
    )
    fig_stress.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_stress, use_container_width=True)

    # ==========================================
    # 📄 ส่วนที่ 3: ล่างสุด - รายละเอียดข้อมูลดิบ
    # ==========================================
    st.markdown("---")
    st.subheader("📋 รายละเอียดข้อมูลนักศึกษาทั้งหมด (Raw Data)")
    st.dataframe(filtered_df.drop(columns=['Status_Label']), use_container_width=True, height=400)

else:
    # ==========================================
    # 🏠 หน้า Welcome Screen (นำข้อความขึ้นก่อนรูปภาพ)
    # ==========================================
    st.title("👋 ยินดีต้อนรับสู่ระบบวิเคราะห์ข้อมูลนักศึกษา")
    st.info("👈 โปรดอัปโหลดไฟล์ข้อมูล (CSV) ที่เมนูด้านซ้ายมือเพื่อเริ่มต้นใช้งาน")
    
    st.markdown("""
    ### 🚀 สิ่งที่คุณจะเห็นใน Dashboard นี้:
    * 📊 **Real-time Metrics:** สถิติจำนวนนักศึกษาและอัตราการลาออกที่คำนวณอัตโนมัติ
    * 📈 **Interactive Charts:** กราฟเปรียบเทียบข้อมูลรายคณะ และวิเคราะห์ปัจจัยความเครียด
    * 🔍 **Smart Filters:** ระบบคัดกรองข้อมูลรายปี และรายคณะแบบเจาะจง
    * 📄 **Data Table:** ตารางแสดงผลข้อมูลดิบที่พร้อมให้คุณตรวจสอบ
    """)
    
    st.markdown("<br>", unsafe_allow_html=True) # เว้นบรรทัดนิดนึงให้ดูสบายตา

    # ย้ายรูปภาพมาไว้ด้านล่างข้อความตามที่คุณต้องการ
    st.image("https://images.unsplash.com/photo-1551288049-bebda4e38f71?q=80&w=2070&auto=format&fit=crop", use_container_width=True)
    
    st.markdown("---")
    st.caption("จัดทำโดย: [นางสาววริศรา แซ่ลิ่ม] | รายวิชา Big Data")