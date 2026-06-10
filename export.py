import requests
import pandas as pd
from tqdm import tqdm

CVAT_URL = "http://172.20.36.178:8080"
USERNAME = "tije123"
PASSWORD = "tije123"

session = requests.Session()

# Login
login = session.post(
    f"{CVAT_URL}/api/auth/login",
    json={
        "username": USERNAME,
        "password": PASSWORD
    }
)

if login.status_code not in [200, 201]:
    raise Exception("Login gagal")

print("Login berhasil")

# ==========================
# Ambil semua task
# ==========================

tasks = []
page = 1

while True:

    r = session.get(
        f"{CVAT_URL}/api/tasks",
        params={
            "page": page,
            "page_size": 100
        }
    )

    data = r.json()

    tasks.extend(data["results"])

    if not data["next"]:
        break

    page += 1

print(f"Total task ditemukan: {len(tasks)}")

rows = []

# ==========================
# Loop semua task
# ==========================

for task in tqdm(tasks):

    task_id = task["id"]

    try:

        # metadata frame
        meta = session.get(
            f"{CVAT_URL}/api/tasks/{task_id}/data/meta"
        ).json()

        width = meta["frames"][0]["width"]
        height = meta["frames"][0]["height"]

        frame_area = width * height

        # annotations
        ann = session.get(
            f"{CVAT_URL}/api/tasks/{task_id}/annotations"
        ).json()

        # SHAPES
        for shape in ann.get("shapes", []):

            if shape["type"] != "rectangle":
                continue

            points = shape["points"]

            xtl = points[0]
            ytl = points[1]
            xbr = points[2]
            ybr = points[3]

            bbox_width = xbr - xtl
            bbox_height = ybr - ytl

            bbox_area = bbox_width * bbox_height

            aspect_ratio = (
                bbox_width / bbox_height
                if bbox_height > 0 else None
            )

            relative_area = (
                bbox_area / frame_area
                if frame_area > 0 else None
            )

            attrs = {}

            for attr in shape.get("attributes", []):

                attrs[attr["name"]] = attr["value"]

            rows.append({

                "task_id": task_id,
                "frame_id": shape["frame"],

                "width": width,
                "height": height,

                "class_name": shape["label_id"],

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
            })

    except Exception as e:
        print(f"Task {task_id} gagal:", e)

df = pd.DataFrame(rows)

df.to_csv(
    "all_annotations_metadata.csv",
    index=False
)

print(
    f"Selesai. Total rows: {len(df)}"
)