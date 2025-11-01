import streamlit as st
import networkx as nx
from pyvis.network import Network
import random
from streamlit.components.v1 import html
import os

# --- Konfigurasi dan Konstanta Halaman ---
PAGE_GRAPH = "Visualisasi Graf (graph.html)"
PAGE_ABOUT = "Biodata Tim (About1.html)"
PAGE_KONEKSI = "Peta Koneksi" # Dipertahankan dari About1.html

# Mengatur konfigurasi dasar halaman
st.set_page_config(
    page_title="Integrasi Aplikasi Pendidikan",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- FUNGSI CSS KUSTOM (Mereplikasi Gaya Tailwind dari HTML) ---

def apply_custom_css():
    st.markdown(f"""
        <style>
            /* Mengatur ulang body Streamlit untuk mencocokkan font dan latar belakang */
            .stApp {{
                font-family: 'Inter', sans-serif;
                background-color: #f8f8f8; /* Warna latar belakang dari HTML */
            }}
            .header-bg {{
                background-color: #0d3463; /* Dark blue dari HTML */
                color: white;
            }}
            /* Gaya kartu tim */
            .team-card {{
                padding: 1.5rem;
                background-color: white;
                border-radius: 0.75rem; /* rounded-xl */
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05); /* shadow-lg */
                transition: box-shadow 0.3s;
                text-align: center;
                margin: 10px; /* Jarak antar kartu */
                width: 100%; /* Agar responsif di kolom */
            }}
            .team-card:hover {{
                box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04); /* hover:shadow-xl */
            }}
            .team-circle-img {{
                width: 150px;
                height: 150px;
                object-fit: cover;
                border-radius: 50%;
                border: 4px solid #ffffff;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
                transition: transform 0.3s;
                margin: 0 auto;
                display: block;
            }}
            .team-circle-container:hover .team-circle-img {{
                transform: translateY(-5px);
            }}
            .section-divider {{
                height: 4px;
                background-color: #10b981; /* Green-500 dari Tailwind */
                width: 6rem;
                border-radius: 9999px;
                margin-bottom: 1.5rem;
            }}
            h2 {{
                font-weight: 800; /* Extra bold */
            }}
        </style>
    """, unsafe_allow_html=True)

# --- LOGIKA HALAMAN GRAFIK (Dari Graph.html) ---

def generate_and_display_graph(node_count: int, edge_count: int):
    """
    Membuat graf acak menggunakan NetworkX dan memvisualisasikannya menggunakan Pyvis.
    Menggantikan logika Vis.js di Graph.html.
    """
    
    # 1. Validasi Input Dasar
    if node_count < 1 or edge_count < 0:
        st.error("Jumlah Node harus minimal 1, dan jumlah Edge tidak boleh negatif.")
        return

    # Hitung Edge Maksimum
    max_possible_edges = node_count * (node_count - 1) // 2
    limit = min(edge_count, max_possible_edges)

    G = nx.Graph()
    
    # 2. Tambahkan Node (Simpul)
    # Node dilabeli mulai dari 1. Menggunakan warna dari Graph.html
    for i in range(1, node_count + 1):
        G.add_node(i, 
                  label=str(i),
                  size=20, 
                  color={'background': '#90cdf4', 'border': '#4c90f0'},
                  font={'size': 14, 'color': '#000000', 'face': 'Inter'})
    
    # 3. Tambahkan Edge (Tepi) secara acak
    added_edges = 0
    existing_edges = set()
    max_attempts = limit * 5 + 10 

    attempts = 0
    while added_edges < limit and attempts < max_attempts:
        from_node = random.randint(1, node_count)
        to_node = random.randint(1, node_count)

        if from_node != to_node:
            edge_key = tuple(sorted((from_node, to_node)))
            
            if edge_key not in existing_edges:
                # Warna edge diadaptasi dari Graph.html
                G.add_edge(from_node, to_node, color={'color': '#4a5568'}, width=2, shadow=True)
                existing_edges.add(edge_key)
                added_edges += 1
        
        attempts += 1
    
    # --- Peringatan "Grafik Tidak Tersedia" ---
    if added_edges < edge_count:
        st.error(f"Tidak dapat membuat {edge_count} edge yang diminta (hanya {added_edges} yang berhasil). Edge maksimum yang mungkin adalah {max_possible_edges}.")

    # --- Tampilkan Graf ---
    st.markdown(f"**Visualisasi:** {node_count} Node dan {added_edges} Edge")

    # Inisialisasi Pyvis Network
    net = Network(height="600px", width="100%", bgcolor="#ffffff", font_color="black", notebook=True)
    net.from_nx(G)
    
    # Mengatur opsi visualisasi (Vis.js options) yang sesuai dengan Graph.html
    net.set_options("""
    var options = {
      "nodes": {
        "shape": "dot",
        "size": 20,
        "font": {
            "size": 14,
            "color": "#000000",
            "face": "Inter"
        },
        "borderWidth": 2,
        "shadow": true
      },
      "edges": {
        "width": 2,
        "shadow": true,
        "smooth": {
          "enabled": true,
          "type": "dynamic"
        }
      },
      "physics": {
        "enabled": true,
        "stabilization": {
            "iterations": 1000,
            "enabled": true
        },
        "barnesHut": {
          "gravitationalConstant": -15000,
          "centralGravity": 0.3,
          "springConstant": 0.05
        }
      },
      "interaction": {
          "hover": true,
          "dragNodes": true
      }
    }
    """)
    
    # Simpan Pyvis sebagai HTML dan embed di Streamlit
    temp_file = "temp_pyvis_graph.html"
    net.save_graph(temp_file)
    
    # Pastikan file ada sebelum dibaca
    if os.path.exists(temp_file):
        with open(temp_file, 'r', encoding='utf-8') as f:
            source_code = f.read() 
        html(source_code, height=650)
        # Hapus file sementara
        os.remove(temp_file)
    else:
        st.error("Gagal menghasilkan file visualisasi.")


def graph_page():
    st.markdown('<h1 class="text-4xl font-extrabold text-gray-900 mb-8 tracking-tight">Visualisasi Graf</h1>', unsafe_allow_html=True)
    st.markdown('<p class="text-gray-600 mb-6">Buat graf sederhana secara acak dengan memasukkan jumlah Node dan Edge.</p>', unsafe_allow_html=True)
    
    # Input dari HTML diubah menjadi widget Streamlit
    col1, col2 = st.columns(2)
    
    with col1:
        node_input = st.number_input(
            "Jumlah Node (Simpul)",
            min_value=1,
            value=10,
            step=1,
            key='graph_node_count'
        )

    with col2:
        edge_input = st.number_input(
            "Jumlah Edge (Tepi)",
            min_value=0,
            value=15,
            step=1,
            key='graph_edge_count'
        )
    
    # Tombol (Optional, Streamlit auto-runs, tapi tombol bisa memaksa update)
    # if st.button("Buat Graf"):
    generate_and_display_graph(node_input, edge_input)
    st.info("Graf akan diperbarui secara otomatis saat input diubah.")

# --- LOGIKA HALAMAN BIODATA TIM (Dari About1.html) ---

def about_page():
    # Data Anggota Tim (Mengganti mystahs.jpg dengan placeholder URL)
    team_data = [
        {"name": "Rheina Ethelion", "role": "Actuarial Science", 
         "img_url": "https://placehold.co/150x150/f7fafc/1a202c?text=Rheina", # Placeholder
         "is_mystahs": False}, 
        {"name": "Afni Ayu", "role": "Actuarial Science", 
         "img_url": "https://placehold.co/150x150/e9d8fd/4a5568?text=Afni", # Placeholder untuk mystahs.jpg
         "is_mystahs": True}, 
        {"name": "Delta", "role": "Actuarial Science", 
         "img_url": "https://placehold.co/150x150/f0f9e8/4b5563?text=Delta", # Placeholder
         "is_mystahs": False},
    ]

    # WHO WE ARE Section
    st.markdown('<h2 class="text-4xl font-extrabold text-gray-900 mb-4 tracking-tight">WHO WE ARE</h2>', unsafe_allow_html=True)
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown('<p class="text-gray-600 mb-4 leading-relaxed">ok.</p>', unsafe_allow_html=True)
    st.markdown('<p class="text-gray-600 font-semibold italic">Ho.</p>', unsafe_allow_html=True)
    
    st.markdown("<div class='mt-16'></div>", unsafe_allow_html=True)

    # MEET OUR TEAM Section
    st.markdown('<h2 class="text-4xl font-extrabold text-gray-900 mb-12 tracking-tight text-center">MEET OUR TEAM</h2>', unsafe_allow_html=True)
    
    # Menggunakan kolom Streamlit untuk tata letak 3 kolom
    col_r, col_a, col_d = st.columns([1, 1, 1])

    # Fungsi pembantu untuk membuat kartu tim
    def render_team_card(col, data):
        # Jika file 'mystahs.jpg' terdeteksi, kita asumsikan link yang Anda berikan adalah penggantinya
        image_url = "http://googleusercontent.com/image_generation_content/0" if data["is_mystahs"] else data["img_url"]
        
        col.markdown(f"""
        <div class="team-card">
            <div class="team-circle-container">
                <img src="{image_url}" alt="{data['name']} Profile" class="team-circle-img">
            </div>
            <h3 class="mt-6 text-xl font-bold text-gray-900">{data['name']}</h3>
            <p class="text-sm text-gray-500">{data['role']}</p>
        </div>
        """, unsafe_allow_html=True)

    render_team_card(col_r, team_data[0])
    render_team_card(col_a, team_data[1])
    render_team_card(col_d, team_data[2])
    
    st.markdown("<div class='mt-16 border-t border-gray-200'></div>", unsafe_allow_html=True)

# --- FUNGSI UTAMA DAN NAVIGASI ---

def main():
    # Terapkan CSS Kustom di awal
    apply_custom_css()

    # Header Streamlit yang diadaptasi dari header HTML
    st.markdown("""
        <div class='header-bg' style='padding: 1rem 1.5rem; margin: -1rem -1rem 1rem -1rem; border-radius: 0.5rem;'>
            <h3 style='margin: 0; font-size: 1.25rem; font-weight: 700;'>APLIKASI PENDIDIKAN</h3>
        </div>
    """, unsafe_allow_html=True)

    # Pilihan Navigasi di Sidebar
    st.sidebar.title("Navigasi Aplikasi")
    
    page_selection = st.sidebar.radio(
        "Pilih Halaman:",
        (PAGE_ABOUT, PAGE_GRAPH, PAGE_KONEKSI)
    )

    # Logika Tampilan Halaman
    if page_selection == PAGE_GRAPH:
        graph_page()
    elif page_selection == PAGE_ABOUT:
        about_page()
    elif page_selection == PAGE_KONEKSI:
        st.markdown('<h1>Peta Koneksi</h1><p>Halaman ini menggunakan fungsi yang sama dengan Visualisasi Graf.</p>', unsafe_allow_html=True)
        graph_page()
        
    st.sidebar.markdown("""
    ---
    **Diadaptasi dari HTML/JS:**
    - Visualisasi Graf menggunakan `networkx` dan `pyvis`.
    - Desain Biodata Tim menggunakan HTML/CSS kustom di `st.markdown`.
    """)

if __name__ == "__main__":
    main()