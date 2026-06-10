import pandas as pd
import json
from tqdm import tqdm
import time

def convert_massive_cvat_json(json_file, csv_output):
    print("=" * 60)
    print(f"🚀 MEMULAI EKSTRAKSI DATA CVAT (Bisa memakan waktu)")
    print("=" * 60)
    print(f"⏳ Sedang memuat file {json_file} ke memory (800MB)...")
    print("   (Harap tunggu, proses load JSON ini bisa memakan waktu 1-3 menit)")
    
    start_time = time.time()
    
    try:
        # Load JSON (Pastikan RAM PC kamu minimal sisa 4GB)
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        load_time = time.time() - start_time
        print(f"✅ JSON berhasil dimuat dalam {load_time:.1f} detik!\n")
        
        rows = []
        project_id = data.get("project_id")
        project_name = data.get("project_name")
        
        tasks = data.get("tasks", [])
        
        # Mulai looping dengan progress bar
        for task in tqdm(tasks, desc="Memproses Tasks"):
            task_id = task.get("task_id")
            task_name = task.get("task_name")
            
            # ---------------------------------------------------------
            # 1. AMBIL DARI "ANNOTATIONS" (Gambar Statis / Manual Box)
            # ---------------------------------------------------------
            for ann in task.get("annotations", []):
                if ann.get("type") != "rectangle":
                    continue
                
                points = ann.get("points", [])
                if len(points) >= 4:
                    xtl, ytl, xbr, ybr = points[0], points[1], points[2], points[3]
                    rows.append({
                        "task_id": task_id,
                        "task_name": task_name,
                        "frame_id": ann.get("frame"),
                        "label_id": ann.get("label_id"),
                        "xtl": round(xtl, 2), "ytl": round(ytl, 2),
                        "xbr": round(xbr, 2), "ybr": round(ybr, 2),
                        "bbox_width": round(xbr - xtl, 2),
                        "bbox_height": round(ybr - ytl, 2),
                        "source_type": "annotation"
                    })

            # ---------------------------------------------------------
            # 2. AMBIL DARI "TRACKS" (Video / Interpolasi Bounding Box)
            # ---------------------------------------------------------
            for track in task.get("tracks", []):
                label_id = track.get("label_id")
                
                # Di dalam tracks, koordinat ada di dalam array "shapes" per frame
                for shape in track.get("shapes", []):
                    if shape.get("type") != "rectangle":
                        continue
                        
                    # CVAT menandai frame dengan 'outside': true jika objek keluar layar
                    # Kita abaikan yang outside agar tidak ada bbox hantu
                    if shape.get("outside") is True:
                        continue
                        
                    points = shape.get("points", [])
                    if len(points) >= 4:
                        xtl, ytl, xbr, ybr = points[0], points[1], points[2], points[3]
                        rows.append({
                            "task_id": task_id,
                            "task_name": task_name,
                            "frame_id": shape.get("frame"),
                            "label_id": label_id,
                            "xtl": round(xtl, 2), "ytl": round(ytl, 2),
                            "xbr": round(xbr, 2), "ybr": round(ybr, 2),
                            "bbox_width": round(xbr - xtl, 2),
                            "bbox_height": round(ybr - ytl, 2),
                            "source_type": "track"
                        })

        print("\n⏳ Mengonversi ke CSV...")
        if not rows:
            print("⚠️ Tidak ada data bounding box yang ditemukan.")
            return

        # Simpan menggunakan Pandas (Chunking tidak perlu karena ini sudah list Python)
        df = pd.DataFrame(rows)
        df.to_csv(csv_output, index=False)
        
        total_time = time.time() - start_time
        print("\n" + "="*60)
        print("✅ EXPORT SELESAI 100%!")
        print("="*60)
        print(f"📁 Output file : {csv_output}")
        print(f"📊 Total Baris : {len(df):,} baris data")
        print(f"⏱️ Total Waktu : {total_time:.1f} detik")
            
    except MemoryError:
        print("\n❌ ERROR: RAM PC kamu tidak cukup (Out of Memory) untuk membaca JSON 800MB sekaligus.")
        print("   Solusi: Kita harus menggunakan metode streaming parsing (ijson). Beritahu saya jika ini terjadi.")
    except Exception as e:
        print(f"\n❌ Terjadi kesalahan: {e}")

# === JALANKAN SCRIPT ===
convert_massive_cvat_json('data.json', 'cvat_all_data_640k.csv')