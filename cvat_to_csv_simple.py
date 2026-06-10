import requests
import pandas as pd
from tqdm import tqdm
import time
import os

# ===== KONFIGURASI =====
CVAT_URL = "http://172.20.36.178:8080"
USERNAME = "tije123"
PASSWORD = "tije123"
TASK_ID_FILE = "task_id.txt"             

OUTPUT_KORIDOR_10 = "cvat_annotations_koridor_10.csv"
OUTPUT_KORIDOR_LAIN = "cvat_annotations_koridor_lain.csv"


class CVATExporterSplitKoridor:
    def __init__(self, url, username, password, task_id_file):
        self.url = url.rstrip('/')
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.token = None
        self.koridor_10_ids = self.load_koridor_10_ids(task_id_file)
    
    def load_koridor_10_ids(self, filename):
        """Load daftar task_id koridor 10 dari file"""
        print(f"📂 Loading task_id dari {filename}...", end="", flush=True)
        
        # Tambahan: Cek apakah file ada
        if not os.path.exists(filename):
            print(f" ❌ Error: File {filename} tidak ditemukan!")
            return set()
            
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Skip header (baris pertama)
            task_ids = set()
            for line in lines[1:]:
                try:
                    # Format: task_id\tname
                    task_id = int(line.split('\t')[0].strip())
                    task_ids.add(task_id)
                except:
                    continue
            
            print(f" ✅ ({len(task_ids)} task_id)\n")
            return task_ids
        except Exception as e:
            print(f" ❌ Error: {e}")
            return set()
    
    def login(self):
        """Login ke CVAT"""
        print("🔐 Logging in...", end="", flush=True)
        try:
            response = self.session.post(
                f"{self.url}/api/auth/login",
                json={"username": self.username, "password": self.password}
            )
            
            if response.status_code == 200:
                self.token = response.json().get('key')
                print(" ✅\n")
                return True
            else:
                print(f" ❌ (Status {response.status_code})")
                return False
        except Exception as e:
            print(f" ❌ Error: {e}")
            return False
    
    def get_all_tasks(self):
        """Ambil semua tasks"""
        print("📥 Fetching tasks...", end="", flush=True)
        all_tasks = []
        page = 1
        
        try:
            while True:
                response = self.session.get(
                    f"{self.url}/api/tasks",
                    params={"page": page, "page_size": 100},
                    headers={"Authorization": f"Token {self.token}"} if self.token else {}
                )
                
                if response.status_code != 200:
                    print(f" ❌ (Status {response.status_code})")
                    return None
                
                data = response.json()
                tasks = data.get("results", [])
                
                if not tasks:
                    break
                
                all_tasks.extend(tasks)
                
                if not data.get("next"):
                    break
                
                page += 1
            
            print(f" ✅ ({len(all_tasks)} tasks)\n")
            return all_tasks
        
        except Exception as e:
            print(f" ❌ Error: {e}")
            return None
    
    def get_task_meta(self, task_id):
        """Ambil metadata task"""
        try:
            response = self.session.get(
                f"{self.url}/api/tasks/{task_id}/data/meta",
                headers={"Authorization": f"Token {self.token}"} if self.token else {}
            )
            if response.status_code == 200:
                return response.json()
        except:
            pass
        return {}
    
    def get_task_annotations(self, task_id):
        """Ambil annotations task"""
        try:
            response = self.session.get(
                f"{self.url}/api/tasks/{task_id}/annotations",
                headers={"Authorization": f"Token {self.token}"} if self.token else {}
            )
            if response.status_code == 200:
                return response.json()
        except:
            pass
        return {}
    
    def export(self):
        """Main export function"""
        print("=" * 70)
        print("🚀 CVAT EXPORT TO CSV - SPLIT KORIDOR")
        print("=" * 70)
        print(f"\nURL: {self.url}")
        print(f"Username: {self.username}")
        print(f"Output Koridor 10: {OUTPUT_KORIDOR_10}")
        print(f"Output Koridor Lain: {OUTPUT_KORIDOR_LAIN}\n")
        
        # Login
        if not self.login():
            return False
        
        # Get tasks
        tasks = self.get_all_tasks()
        if not tasks:
            return False
        
        # Process tasks
        print("⚙️  Processing tasks...\n")
        rows_koridor_10 = []
        rows_koridor_lain = []
        
        failed = 0
        error_logs = []  # Log error diinisialisasi sebelum loop
        
        for task in tqdm(tasks, desc="Processing"):
            try:
                task_id = task["id"]
                is_koridor_10 = task_id in self.koridor_10_ids
                
                # Ambil metadata
                meta = self.get_task_meta(task_id)
                
                # Ambil annotations
                annotations = self.get_task_annotations(task_id)
                
                # Extract frame info
                width = 0
                height = 0
                if meta and "frames" in meta and len(meta["frames"]) > 0:
                    width = meta["frames"][0].get("width", 0)
                    height = meta["frames"][0].get("height", 0)
                
                frame_area = width * height if (width and height) else 0
                
                # Process shapes
                if annotations and "shapes" in annotations:
                    for shape in annotations["shapes"]:
                        if shape.get("type") != "rectangle":
                            continue
                        
                        points = shape.get("points", [])
                        if len(points) < 4:
                            continue
                        
                        xtl, ytl, xbr, ybr = points[0], points[1], points[2], points[3]
                        bbox_width = xbr - xtl
                        bbox_height = ybr - ytl
                        bbox_area = bbox_width * bbox_height
                        
                        aspect_ratio = (
                            bbox_width / bbox_height if bbox_height > 0 else None
                        )
                        relative_area = (
                            bbox_area / frame_area if frame_area > 0 else None
                        )
                        
                        # Get attributes
                        attrs = {}
                        for attr in shape.get("attributes", []):
                            attrs[attr["name"]] = attr["value"]
                        
                        row = {
                            "task_id": task_id,
                            "frame_id": shape.get("frame", 0),
                            "width": width,
                            "height": height,
                            "class_name": shape.get("label_id"),
                            "xtl": xtl,
                            "ytl": ytl,
                            "xbr": xbr,
                            "ybr": ybr,
                            "bbox_width": bbox_width,
                            "bbox_height": bbox_height,
                            "bbox_area": bbox_area,
                            "aspect_ratio": aspect_ratio,
                            "relative_area": relative_area,
                            "confidence_level": attrs.get("confidence_level"),
                            "occlusion_level": attrs.get("occlusion_level"),
                            "pelanggan": attrs.get("pelanggan"),
                            "truncated": attrs.get("truncated"),
                            "truncated_level": attrs.get("truncated_level"),
                        }
                        
                        # Split ke list yang sesuai
                        if is_koridor_10:
                            rows_koridor_10.append(row)
                        else:
                            rows_koridor_lain.append(row)
            
            except Exception as e:
                failed += 1
                # Tangkap error dan masukkan ke list error_logs
                error_logs.append({"task_id": task.get("id", "Unknown"), "error": str(e)})
        
        # Save to CSV
        print(f"\n💾 Saving to CSV files...")
        
        # Save Koridor 10
        if rows_koridor_10:
            df_10 = pd.DataFrame(rows_koridor_10)
            df_10.to_csv(OUTPUT_KORIDOR_10, index=False)
            print(f"   ✅ {OUTPUT_KORIDOR_10} ({len(df_10)} rows)")
        else:
            print(f"   ⚠️  {OUTPUT_KORIDOR_10} (0 rows - file tidak dibuat)")
        
        # Save Koridor Lain
        if rows_koridor_lain:
            df_lain = pd.DataFrame(rows_koridor_lain)
            df_lain.to_csv(OUTPUT_KORIDOR_LAIN, index=False)
            print(f"   ✅ {OUTPUT_KORIDOR_LAIN} ({len(df_lain)} rows)")
        else:
            print(f"   ⚠️  {OUTPUT_KORIDOR_LAIN} (0 rows - file tidak dibuat)")
        
        # Summary
        print("\n" + "=" * 70)
        print("✅ EXPORT SELESAI!")
        print("=" * 70)
        
        total_rows = len(rows_koridor_10) + len(rows_koridor_lain)
        print(f"\n📊 SUMMARY:")
        print(f"   Total rows Koridor 10: {len(rows_koridor_10)}")
        print(f"   Total rows Koridor Lain: {len(rows_koridor_lain)}")
        print(f"   Total rows: {total_rows}")
        
        # Menampilkan detail error jika ada task yang gagal
        if failed > 0:
            print(f"\n⚠️  Failed tasks: {failed}")
            print("📋 Menampilkan 5 error pertama sebagai sampel:")
            for err in error_logs[:5]:
                print(f"   - Task ID {err['task_id']} gagal karena: {err['error']}")
        
        print()
        return True


def main():
    if not PASSWORD:
        print("❌ Error: PASSWORD masih kosong!")
        print("Edit script dan isi PASSWORD Anda\n")
        return
    
    exporter = CVATExporterSplitKoridor(CVAT_URL, USERNAME, PASSWORD, TASK_ID_FILE)
    exporter.export()


if __name__ == "__main__":
    start = time.time()
    
    try:
        main()
        elapsed = time.time() - start
        print(f"⏱️  Total time: {elapsed:.1f} detik\n")
    except KeyboardInterrupt:
        print("\n\n⏸️  Dibatalkan oleh user\n")
    except Exception as e:
        print(f"\n❌ Error sistem: {e}\n")