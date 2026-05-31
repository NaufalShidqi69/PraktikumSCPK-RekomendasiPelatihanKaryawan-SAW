import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="SCPK Pelatihan Karyawan - SAW",
    page_icon="🎓",
    layout="wide"
)

st.title("Sistem Cerdas Pendukung Keputusan (SCPK) - Rekomendasi Pelatihan")
st.markdown("""
Aplikasi cerdas ini membantu departemen **Human Resource (HR)** dalam menentukan karyawan mana yang paling membutuhkan pelatihan tambahan untuk meningkatkan kompetensi mereka. 
Metode yang digunakan adalah **Simple Additive Weighting (SAW)**. Karyawan dengan skor akhir tertinggi adalah prioritas utama untuk mendapatkan pelatihan.
""")

@st.cache_data
def load_data():
    df = pd.read_csv("karyawan.csv")
    return df

try:
    df_raw = load_data()
    
    st.sidebar.header("⚙️ Pengaturan Kriteria & Bobot")
    st.sidebar.markdown("""
    **Pemilihan Kriteria untuk Kebutuhan Pelatihan:**
    * **C1: Skor Performa** (Cost, 30%)
    * **C2: Skor Engagement** (Cost, 20%)
    * **C3: Kepuasan Kerja** (Cost, 20%)
    * **C4: Hari Terlambat** (Benefit, 15%)
    * **C5: Jumlah Absen** (Benefit, 15%)
    
    *(Logika: Karyawan dengan performa/kepuasan rendah (Cost) dan tingkat keterlambatan/absen tinggi (Benefit) akan mendapatkan prioritas tertinggi untuk dilatih)*
    """)
    st.sidebar.success("Dataset 'karyawan.csv' berhasil dimuat otomatis.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Dataset Karyawan", 
        "🔢 Matriks Keputusan", 
        "🔄 Normalisasi (SAW)", 
        "🏆 Hasil Rekomendasi"
    ])
    
    with tab1:
        st.subheader("Dataset Raw Karyawan")
        st.write("Menampilkan sekilas data karyawan beserta atribut yang akan digunakan untuk perhitungan:")
        st.dataframe(df_raw[['EmpID', 'Employee_Name', 'Department', 'Position', 'PerfScoreID', 'EngagementSurvey', 'EmpSatisfaction', 'DaysLateLast30', 'Absences']], use_container_width=True)
        
    df_saw = df_raw[['EmpID', 'Employee_Name', 'PerfScoreID', 'EngagementSurvey', 'EmpSatisfaction', 'DaysLateLast30', 'Absences']].copy()
    
    with tab2:
        st.subheader("Matriks Keputusan (X)")
        st.write("Mengambil nilai dari masing-masing kriteria (C1-C5) untuk setiap alternatif (Karyawan).")
        st.dataframe(df_saw, use_container_width=True)
        
    R = pd.DataFrame()
    R['EmpID'] = df_saw['EmpID']
    R['Employee_Name'] = df_saw['Employee_Name']
    
    R['C1 (Cost)'] = df_saw['PerfScoreID'].min() / df_saw['PerfScoreID']
    R['C2 (Cost)'] = df_saw['EngagementSurvey'].min() / df_saw['EngagementSurvey']
    R['C3 (Cost)'] = df_saw['EmpSatisfaction'].min() / df_saw['EmpSatisfaction']
    
    max_c4 = df_saw['DaysLateLast30'].max()
    max_c5 = df_saw['Absences'].max()
    
    R['C4 (Benefit)'] = df_saw['DaysLateLast30'] / max_c4 if max_c4 != 0 else 0
    R['C5 (Benefit)'] = df_saw['Absences'] / max_c5 if max_c5 != 0 else 0
    
    with tab3:
        st.subheader("Matriks Normalisasi (R)")
        st.write("Menghitung nilai normalisasi berdasarkan sifat kriteria (Cost atau Benefit).")
        st.dataframe(R, use_container_width=True)
        
    bobot = {'C1': 0.30, 'C2': 0.20, 'C3': 0.20, 'C4': 0.15, 'C5': 0.15}
    
    R['Skor_Akhir'] = (R['C1 (Cost)'] * bobot['C1']) + \
                      (R['C2 (Cost)'] * bobot['C2']) + \
                      (R['C3 (Cost)'] * bobot['C3']) + \
                      (R['C4 (Benefit)'] * bobot['C4']) + \
                      (R['C5 (Benefit)'] * bobot['C5'])
                      
    df_result = R[['EmpID', 'Employee_Name', 'Skor_Akhir']].copy()
    
    df_result = pd.merge(df_result, df_raw[['EmpID', 'Department', 'Position']], on='EmpID')
    
    df_result = df_result.sort_values(by='Skor_Akhir', ascending=False).reset_index(drop=True)
    df_result.index = df_result.index + 1
    
    with tab4:
        st.subheader("🏆 Hasil Perangkingan & Prioritas Pelatihan")
        st.write("Karyawan dengan **Skor Akhir tertinggi** berada di urutan teratas sebagai prioritas utama mendapatkan pelatihan.")
        
        conditions = [
            (df_result['Skor_Akhir'] >= 0.7),
            (df_result['Skor_Akhir'] >= 0.4) & (df_result['Skor_Akhir'] < 0.7),
            (df_result['Skor_Akhir'] < 0.4)
        ]
        choices = ['🔴 Tinggi (Sangat Direkomendasikan)', '🟡 Sedang (Dipertimbangkan)', '🟢 Rendah (Belum Perlu)']
        df_result['Prioritas'] = np.select(conditions, choices, default='🟢 Rendah (Belum Perlu)')
        
        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.metric("Prioritas Tinggi 🔴", len(df_result[df_result['Skor_Akhir'] >= 0.7]))
        with col_m2:
            st.metric("Prioritas Sedang 🟡", len(df_result[(df_result['Skor_Akhir'] >= 0.4) & (df_result['Skor_Akhir'] < 0.7)]))
        with col_m3:
            st.metric("Prioritas Rendah 🟢", len(df_result[df_result['Skor_Akhir'] < 0.4]))
            
        st.dataframe(df_result.style.background_gradient(subset=['Skor_Akhir'], cmap='Reds'), use_container_width=True)
        
        st.markdown("---")
        st.subheader("Grafik 10 Karyawan dengan Prioritas Tertinggi")
        st.write("Visualisasi perbandingan nilai skor akhir untuk 10 kandidat teratas:")
        
        df_chart = df_result.head(10)[['Employee_Name', 'Skor_Akhir']].set_index('Employee_Name')
        st.bar_chart(df_chart)
        
        st.markdown("---")
        st.subheader("🔍 Fitur Cek Detail Pengambilan Keputusan Karyawan")
        st.write("Gunakan fitur di bawah ini untuk melihat alasan detil / nilai riwayat aktual per individu karyawan:")
        
        selected_emp = st.selectbox("Pilih Nama Karyawan untuk Analisis:", df_result['Employee_Name'].unique())
        
        emp_detail = df_result[df_result['Employee_Name'] == selected_emp].iloc[0]
        emp_raw_detail = df_raw[df_raw['Employee_Name'] == selected_emp].iloc[0]
        
        col_det1, col_det2 = st.columns(2)
        with col_det1:
            st.info(f"""
            **Profil Karyawan:**
            * **Nama:** {emp_detail['Employee_Name']}
            * **ID Karyawan:** {emp_detail['EmpID']}
            * **Departemen:** {emp_detail['Department']}
            * **Jabatan/Posisi:** {emp_detail['Position']}
            """)
        with col_det2:
            st.warning(f"""
            **Hasil Analisis SPK SAW:**
            * **Skor Akhir:** {emp_detail['Skor_Akhir']:.4f}
            * **Status Kebutuhan Pelatihan:** {emp_detail['Prioritas']}
            """)
            
        st.markdown("**Nilai Aktual Kriteria Sebelum Normalisasi:**")
        col_c1, col_c2, col_c3, col_c4, col_c5 = st.columns(5)
        col_c1.metric("Skor Performa (C1)", int(emp_raw_detail['PerfScoreID']))
        col_c2.metric("Skor Engagement (C2)", f"{emp_raw_detail['EngagementSurvey']:.2f}")
        col_c3.metric("Kepuasan Kerja (C3)", int(emp_raw_detail['EmpSatisfaction']))
        col_c4.metric("Hari Terlambat (C4)", int(emp_raw_detail['DaysLateLast30']))
        col_c5.metric("Jumlah Absen (C5)", int(emp_raw_detail['Absences']))

except FileNotFoundError:
    st.error("⚠️ File 'karyawan.csv' tidak ditemukan.")
    st.info("Pastikan file dataset berada di dalam folder yang sama dengan file script (app.py) ini ya!")
except Exception as e:
    st.error(f"Terjadi kesalahan saat memproses data: {e}")