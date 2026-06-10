import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="CVAT Analytics Pro", layout="wide", page_icon="🎯")
st.title("🎯 Computer Vision Analytics & GPU Workload Dashboard")
st.markdown("Dibangun khusus berdasarkan metadata atribut dan koordinat spasial untuk optimasi inferensi.")

# ==========================================
# 1. DATA LOADING & PREPARATION
# ==========================================
@st.cache_data
def load_and_process_data():
    file_10 = "koridor10.csv"
    file_lain = "bukan_koridor10.csv"
    
    if not os.path.exists(file_10) or not os.path.exists(file_lain):
        return None
        
    # Load data
    df_10 = pd.read_csv(file_10)
    df_10['source'] = 'Koridor 10'
    
    df_lain = pd.read_csv(file_lain)
    df_lain['source'] = 'Koridor Lain'
    
    # Menggabungkan data (kolom yang tidak ada di Koridor Lain otomatis jadi NaN)
    df = pd.concat([df_10, df_lain], ignore_index=True)
    
    # Feature Engineering
    # 1. Koordinat Tengah Bounding Box (Normalisasi)
    df['x_center'] = (df['xtl'] + df['xbr']) / 2
    df['y_center'] = (df['ytl'] + df['ybr']) / 2
    df['x_center_norm'] = df['x_center'] / df['width']
    df['y_center_norm'] = df['y_center'] / df['height']
    
    # 2. Membersihkan Kolom Atribut
    df['occlusion_level'] = df['occlusion_level'].fillna('0').astype(str)
    df['truncated_level'] = df['truncated_level'].fillna('0').astype(str)
    df['pelanggan'] = df['pelanggan'].fillna('Unknown').astype(str)
    
    # 3. Kepadatan Frame (Untuk GPU Workload)
    frame_workload = df.groupby(['source', 'task_id', 'frame_id']).size().reset_index(name='obj_count')
    
    return df, frame_workload

# ==========================================
# 2. RENDER DASHBOARD
# ==========================================
data = load_and_process_data()

if data is None:
    st.error("❌ File CSV tidak ditemukan. Pastikan nama file sesuai dan berada di folder yang sama.")
else:
    df_all, frame_workload = data
    
    # --- TOP LEVEL METRICS ---
    st.subheader("📊 Executive Summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Anotasi", f"{len(df_all):,}")
    c2.metric("Anotasi Koridor 10", f"{len(df_all[df_all['source']=='Koridor 10']):,}")
    c3.metric("Anotasi Koridor Lain", f"{len(df_all[df_all['source']=='Koridor Lain']):,}")
    c4.metric("Puncak Objek per Frame (GPU Alert)", f"{frame_workload['obj_count'].max()} obj", "Max Batch Load")
    
    st.divider()
    
    # --- TABS UNTUK ANALISIS MENDALAM ---
    tab1, tab2, tab3 = st.tabs(["🚦 Workload & Atribut Analisis", "🗺️ Spasial & Dimensi BBox", "🔍 Anomali & Edge Cases"])
    
    with tab1:
        st.markdown("#### Distribusi Kepadatan dan Kesulitan Deteksi")
        col1, col2 = st.columns(2)
        
        with col1:
            # CHART: Temporal Workload Trend (Simulasi Beban Video)
            # Kita ambil sampel 1 task_id yang memiliki frame paling banyak
            top_task = frame_workload['task_id'].value_counts().index[0]
            df_task = frame_workload[frame_workload['task_id'] == top_task].sort_values('frame_id')
            
            fig_trend = px.line(df_task, x='frame_id', y='obj_count', 
                                title=f"Trend Kepadatan Frame pada Task ID terpanjang ({top_task})",
                                labels={'obj_count': 'Jumlah Objek', 'frame_id': 'ID Frame'},
                                template='plotly_white')
            fig_trend.add_hline(y=df_task['obj_count'].mean(), line_dash="dash", annotation_text="Rata-rata")
            st.plotly_chart(fig_trend, use_container_width=True)
            
        with col2:
            # CHART: Analisis Atribut Sulit (Occlusion & Truncation)
            # Gabungkan metrik kesulitan
            diff_df = df_all[['occlusion_level', 'truncated_level']].melt(var_name='Tipe Kesulitan', value_name='Level')
            diff_df = diff_df[diff_df['Level'] != '0'] # Filter hanya yang bermasalah
            
            fig_diff = px.histogram(diff_df, x='Level', color='Tipe Kesulitan', barmode='group',
                                    title="Distribusi Level Oklusi & Truncated",
                                    template='plotly_white')
            st.plotly_chart(fig_diff, use_container_width=True)
            
    with tab2:
        st.markdown("#### Geometri dan Posisi Objek dalam Frame")
        col3, col4 = st.columns(2)
        
        with col3:
            # CHART: Heatmap Spasial
            fig_heat = px.density_heatmap(df_all, x='x_center_norm', y='y_center_norm', 
                                          nbinsx=30, nbinsy=30, color_continuous_scale="Magma",
                                          title="Heatmap Lokasi Objek (Sumbu Y dibalik)")
            fig_heat.update_layout(yaxis=dict(autorange="reversed")) # Pixel gambar dari atas ke bawah
            st.plotly_chart(fig_heat, use_container_width=True)
            
        with col4:
            # CHART: Aspect Ratio vs BBox Area
            fig_scatter = px.scatter(df_all, x='bbox_width', y='bbox_height', color='class_name',
                                     size='relative_area', opacity=0.6, hover_data=['task_id', 'frame_id'],
                                     title="Aspek Rasio & Area Bounding Box",
                                     template='plotly_white')
            st.plotly_chart(fig_scatter, use_container_width=True)

    with tab3:
        st.markdown("#### Investigasi Anomali Kualitas Data")
        st.caption("Tabel di bawah memfilter *bounding box* yang berpotensi menjadi *noise* atau salah anotasi.")
        
        # Logika Edge Cases:
        # 1. Bbox terlalu kecil (relative_area < 0.001)
        # 2. Aspect Ratio ekstrem (Lebar 5x Tinggi atau sebaliknya)
        anomali_df = df_all[
            (df_all['relative_area'] < 0.001) | 
            (df_all['aspect_ratio'] > 5) | 
            (df_all['aspect_ratio'] < 0.2)
        ]
        
        st.metric("Total Potensi Anomali", len(anomali_df))
        
        # Tampilkan tabel interaktif
        st.dataframe(
            anomali_df[['task_id', 'frame_id', 'class_name', 'bbox_width', 'bbox_height', 'relative_area', 'aspect_ratio', 'occlusion_level']],
            use_container_width=True,
            height=300
        )