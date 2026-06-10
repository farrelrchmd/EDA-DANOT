"""
CVAT EXPORT — KORIDOR 10
Output: koridor10.json + koridor10.csv

Install: pip install requests tqdm pandas
Jalankan: python cvat_export_koridor10.py
"""

import requests
import json
import time
import pandas as pd
from tqdm import tqdm

# ===== KONFIGURASI =====
CVAT_URL    = "http://172.20.36.178:8080"
USERNAME    = "tije123"
PASSWORD    = "tije123"               # ← isi password
TASK_FILE   = "task_id.txt"
OUTPUT_JSON = "koridor10.json"
OUTPUT_CSV  = "koridor10.csv"
# =======================


def load_task_ids(filepath):
    tasks = {}
    with open(filepath, encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i == 0:
                continue
            parts = line.strip().split("\t")
            if len(parts) >= 2:
                tasks[int(parts[0])] = parts[1]
    print(f"📂 {len(tasks)} task_id dimuat dari {filepath}")
    return tasks


def login(session, url, username, password):
    r = session.post(f"{url}/api/auth/login", json={"username": username, "password": password})
    if r.status_code == 200:
        print("✅ Login berhasil\n")
        return r.json().get("key", "")
    raise Exception(f"Login gagal: {r.status_code}")


def get(session, url, token):
    r = session.get(url, headers={"Authorization": f"Token {token}"})
    return r.json() if r.status_code == 200 else {}


def build_spec_map(task_detail):
    spec_map  = {}
    label_map = {}
    for label in task_detail.get("labels", []):
        label_map[label["id"]] = label["name"]
        for attr in label.get("attributes", []):
            spec_map[attr["id"]] = attr["name"]
    return spec_map, label_map


def main():
    if not PASSWORD:
        print("❌ Isi PASSWORD dulu!")
        return

    print("=" * 60)
    print("🚀 CVAT EXPORT — KORIDOR 10")
    print("=" * 60 + "\n")

    task_map = load_task_ids(TASK_FILE)
    session  = requests.Session()
    token    = login(session, CVAT_URL, USERNAME, PASSWORD)

    results = []
    failed  = []

    for task_id, task_name in tqdm(task_map.items(), desc="⚙️  Fetching"):
        try:
            task_detail = get(session, f"{CVAT_URL}/api/tasks/{task_id}", token)
            meta        = get(session, f"{CVAT_URL}/api/tasks/{task_id}/data/meta", token)
            annotations = get(session, f"{CVAT_URL}/api/tasks/{task_id}/annotations", token)

            spec_map, label_map = build_spec_map(task_detail)

            frames      = meta.get("frames", [])
            total_frame = len(frames)
            width       = frames[0].get("width",  0) if frames else 0
            height      = frames[0].get("height", 0) if frames else 0
            frame_area  = width * height

            shapes      = annotations.get("shapes", [])
            rect_shapes = [s for s in shapes if s.get("type") == "rectangle"]

            total_annotation = len(rect_shapes)
            annotated_frames = len({s.get("frame") for s in rect_shapes})

            bboxes = []
            for shape in rect_shapes:
                points = shape.get("points", [])
                if len(points) < 4:
                    continue

                xtl, ytl, xbr, ybr = points[:4]
                bbox_w    = xbr - xtl
                bbox_h    = ybr - ytl
                bbox_area = bbox_w * bbox_h

                attrs = {}
                for a in shape.get("attributes", []):
                    spec_id   = a.get("spec_id")
                    attr_name = spec_map.get(spec_id, f"spec_{spec_id}")
                    attrs[attr_name] = a.get("value")

                bboxes.append({
                    "frame_id"      : shape.get("frame", 0),
                    "label_id"      : shape.get("label_id"),
                    "class_name"    : label_map.get(shape.get("label_id"), str(shape.get("label_id"))),
                    "occluded"      : shape.get("occluded", False),
                    "xtl"           : round(xtl, 4),
                    "ytl"           : round(ytl, 4),
                    "xbr"           : round(xbr, 4),
                    "ybr"           : round(ybr, 4),
                    "bbox_width"    : round(bbox_w, 4),
                    "bbox_height"   : round(bbox_h, 4),
                    "bbox_area"     : round(bbox_area, 4),
                    "aspect_ratio"  : round(bbox_w / bbox_h, 4) if bbox_h > 0 else None,
                    "relative_area" : round(bbox_area / frame_area, 6) if frame_area > 0 else None,
                    **attrs,
                })

            results.append({
                "task_id"          : task_id,
                "task_name"        : task_name,
                "total_frame"      : total_frame,
                "total_annotation" : total_annotation,
                "annotated_frames" : annotated_frames,
                "empty_frames"     : total_frame - annotated_frames,
                "width"            : width,
                "height"           : height,
                "bboxes"           : bboxes,
            })

        except Exception as e:
            failed.append({"task_id": task_id, "error": str(e)})

    # ── save JSON ──────────────────────────────────────────
    print(f"\n💾 Menyimpan JSON...", end="", flush=True)
    output = {
        "meta"   : {"total_tasks": len(task_map), "success": len(results), "failed": len(failed), "exported_at": time.strftime("%Y-%m-%d %H:%M:%S")},
        "tasks"  : results,
        "failed" : failed,
    }
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f" ✅")

    # ── flatten & save CSV ─────────────────────────────────
    print(f"💾 Menyimpan CSV...", end="", flush=True)
    rows = []
    for t in results:
        info = {k: v for k, v in t.items() if k != "bboxes"}
        for b in t["bboxes"]:
            rows.append({**info, **b})

    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_CSV, index=False)
    print(f" ✅")

    # ── summary ────────────────────────────────────────────
    print(f"\n{'=' * 60}")
    print(f"✅ SELESAI!")
    print(f"{'=' * 60}")
    print(f"📄 JSON : {OUTPUT_JSON}")
    print(f"📊 CSV  : {OUTPUT_CSV}  ({len(df):,} rows  x  {len(df.columns)} columns)")
    print(f"📦 Tasks: {len(results)} berhasil  |  {len(failed)} gagal")
    print(f"🖼️  Frames    : {sum(t['total_frame'] for t in results):,}")
    print(f"🏷️  Anotasi   : {sum(t['total_annotation'] for t in results):,}")
    print(f"\n📋 Kolom CSV:\n   {list(df.columns)}")

    if failed:
        print(f"\n⚠️  Task gagal: {[f['task_id'] for f in failed[:5]]}")


if __name__ == "__main__":
    t0 = time.time()
    main()
    print(f"\n⏱️  Waktu total: {time.time() - t0:.1f} detik\n")