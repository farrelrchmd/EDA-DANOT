# Generated from: Get Data CVAT.ipynb
# Converted at: 2026-06-10T01:47:11.444Z
# Next step (optional): refactor into modules & generate tests with RunCell
# Quick start: pip install runcell

import requests

url = "http://172.20.36.178:8080/api/tasks"

response = requests.get(url, timeout=30)

print("Status:", response.status_code)
print(response.text[:500])

import requests

login_url = "http://172.20.36.178:8080/api/auth/login"

payload = {
    "username": "tije123",
    "password": "tije123"
}

response = requests.post(login_url, json=payload)

print(response.status_code)
print(response.text)

import requests

session = requests.Session()

login_url = "http://172.20.36.178:8080/api/auth/login"

session.post(
    login_url,
    json={
        "username": "tije123",
        "password": "tije123"
    }
)

tasks = session.get(
    "http://172.20.36.178:8080/api/tasks"
)

print(tasks.status_code)
print(tasks.json())

task_id = 1439

detail = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}"
)

print(detail.json())

task_id = 1439

annotation = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
)

print(annotation.json().keys())

task_id = 1439

ann = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
)

data = ann.json()
print(data.keys())

print("jumlah shapes =", len(data["shapes"]))

from pprint import pprint

pprint(data["shapes"][0])

projects = session.get(
    "http://172.20.36.178:8080/api/projects?page_size=1000"
).json()

for p in projects["results"]:
    print(p["id"], "-", p["name"])

koridor10 = []

url = "http://172.20.36.178:8080/api/tasks?page_size=1000"

while url:
    response = session.get(url)
    data = response.json()

    for task in data["results"]:
        if task["project_id"] == 17:
            koridor10.append(task)

    url = data["next"]

print("Jumlah task Koridor 10:", len(koridor10))

task_id = koridor10[0]["id"]

detail = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}"
).json()

from pprint import pprint

pprint(detail["labels"])

ann = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
).json()

for shape in ann["shapes"]:
    if shape["attributes"]:
        print(shape)
        break

print(len(koridor10))

for t in koridor10[:5]:
    print(t["id"], t["name"])

for task in koridor10[:5]:
    task_id = task["id"]

    ann = session.get(
        f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
    ).json()

    for shape in ann["shapes"]:
        if len(shape["attributes"]) > 0:
            print("TASK:", task_id)
            print(shape)
            raise SystemExit

print("Tidak ada atribut ditemukan")

ada_occluded = False

for task in koridor10:

    task_id = task["id"]

    ann = session.get(
        f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
    ).json()

    for shape in ann["shapes"]:

        if shape["occluded"]:

            print(
                "Task:",
                task_id,
                task["name"]
            )

            ada_occluded = True
            break

if not ada_occluded:
    print("Tidak ada object occluded")

df = pd.DataFrame(hasil)

df.to_excel(
    "koridor10_summary.xlsx",
    index=False
)

print("Selesai!")
print(df.head())

url = "http://172.20.36.178:8080/api/tasks?page_size=1000"

project_count = {}

while url:

    data = session.get(url).json()

    for task in data["results"]:

        pid = task["project_id"]

        if pid not in project_count:
            project_count[pid] = 0

        project_count[pid] += 1

    url = data["next"]

print(project_count)

task_id = 1257

detail = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}"
).json()

print("Project ID:", detail["project_id"])
print("Task Name:", detail["name"])

task_id = 1257

detail = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}"
).json()

from pprint import pprint

pprint(detail["labels"])

pprint(detail["labels"])

# Atribut tersimpan di Annonation
task_id = 1257

ann = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
).json()

from pprint import pprint

pprint(ann["shapes"][0])

pprint(ann["shapes"][0])

task_id = 1257

ann = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
).json()

print(type(ann))
print(ann.keys())

task_id = tasks[0]["id"]

detail = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}"
).json()

print(detail.keys())
print(detail)

task_id = 1263

meta = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}/data/meta"
).json()

print(meta.keys())
print(meta)

total_track_shapes = 0

for track in ann["tracks"]:
    total_track_shapes += len(track["shapes"])

print("Track Shapes:", total_track_shapes)

truncated_count = {}

for track in ann["tracks"]:

    for shape in track["shapes"]:

        for a in shape.get("attributes", []):

            if a["spec_id"] == 3:

                val = str(a["value"]).lower()

                truncated_count[val] = (
                    truncated_count.get(val, 0) + 1
                )

print(truncated_count)

import json

print(json.dumps(shapes[0], indent=2))

true_count = 0

for shape in shapes:

    attrs = {
        a["spec_id"]: a["value"]
        for a in shape.get("attributes", [])
    }

    if str(attrs.get(3)).lower() == "true":

        true_count += 1

        print("FOUND TRUE")
        print("Shape ID:", shape["id"])
        print("Frame:", shape["frame"])
        print(attrs)

        break

print("Total True Found:", true_count)

for task in tasks:

    task_id = task["id"]

    try:

        ann = session.get(
            f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
        ).json()

        found = False

        for shape in ann.get("shapes", []):

            attrs = {
                a["spec_id"]: a["value"]
                for a in shape.get("attributes", [])
            }

            if str(attrs.get(3)).lower() == "true":

                print(
                    f"Task {task_id} "
                    f"punya truncated=true"
                )

                found = True
                break

        if found:
            break

    except:
        pass

task_id = 1261

ann = session.get(
    f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
).json()

count_true = 0
count_false = 0

for shape in ann.get("shapes", []):

    attrs = {
        a["spec_id"]: a["value"]
        for a in shape.get("attributes", [])
    }

    if str(attrs.get(3)).lower() == "true":
        count_true += 1
    else:
        count_false += 1

print("TRUE :", count_true)
print("FALSE:", count_false)

project_id = 10
summary_rows = []

for task in tasks:

    task_id = task["id"]

    print(f"Processing Task {task_id}")

try:
        detail = session.get(
            f"http://172.20.36.178:8080/api/tasks/{task_id}"
        ).json()

    except Exception as e:

        print(f"Skip Task {task_id} (detail error)")
        print(e)

        continue

# METADATA
    width = None
    height = None

    try:

        r_meta = session.get(
            f"http://172.20.36.178:8080/api/tasks/{task_id}/data/meta"
        )

        if r_meta.status_code == 200:

            meta = r_meta.json()

            if len(meta.get("frames", [])) > 0:

                width = meta["frames"][0]["width"]
                height = meta["frames"][0]["height"]

        else:

            print(
                f"Task {task_id}: meta error "
                f"{r_meta.status_code}"
            )

    except Exception as e:

        print(
            f"Task {task_id}: gagal ambil meta"
        )

        print(e)

# ANNOTATION
    try:

        r_ann = session.get(
            f"http://172.20.36.178:8080/api/tasks/{task_id}/annotations"
        )

        if r_ann.status_code != 200:

            print(
                f"Skip Task {task_id} "
                f"(annotation error {r_ann.status_code})"
            )

            continue

        ann = r_ann.json()

    except Exception as e:

        print(f"Skip Task {task_id}")
        print(e)

        continue

# SHAPES
    shapes = ann.get("shapes", [])
    total_annotation = len(shapes)
    annotated_frames = set()
    total_occluded = 0
    total_occlusion_low = 0
    total_occlusion_partial = 0
    total_occlusion_heavy = 0
    total_truncated = 0
    total_pelanggan = 0

# LOOP BBOX
    for shape in shapes:
        annotated_frames.add(
            shape.get("frame", -1)
        )

        attrs = {}

        for a in shape.get("attributes", []):

            attrs[a["spec_id"]] = a["value"]

        # occluded
        if shape.get("occluded", False):
            total_occluded += 1

        # pelanggan (spec_id = 10)-

        if str(attrs.get(10)).lower() == "true":
            total_pelanggan += 1

        # truncated (spec_id = 3)

        if str(attrs.get(3)).lower() == "true":
            total_truncated += 1

        # occlusion level (spec_id = 12)

        occ = attrs.get(12)

        if occ == "Low":
            total_occlusion_low += 1

        elif occ == "Partial":
            total_occlusion_partial += 1

        elif occ == "Heavy":
            total_occlusion_heavy += 1

    total_frame = detail.get("size", 0)

    frames_with_annotation = len(
        annotated_frames
    )

    frames_without_annotation = (
        total_frame - frames_with_annotation
    )

    avg_annotation_per_annotated_frame = (
        total_annotation / frames_with_annotation
        if frames_with_annotation > 0
        else 0
    )

    avg_annotation_per_total_frame = (
        total_annotation / total_frame
        if total_frame > 0
        else 0
    )

# SAVE SUMMARY


    summary_rows.append({

        "task_id":
            detail["id"],

        "task_name":
            detail["name"],

        "created_date":
            detail["created_date"],

        "width":
            width,

        "height":
            height,

        "quality":
            detail.get("image_quality"),

        "total_frame":
            total_frame,

        "frames_with_annotation":
            frames_with_annotation,

        "frames_without_annotation":
            frames_without_annotation,

        "total_annotation":
            total_annotation,

        "avg_annotation_per_annotated_frame":
            round(
                avg_annotation_per_annotated_frame,
                2
            ),

        "avg_annotation_per_total_frame":
            round(
                avg_annotation_per_total_frame,
                2
            ),

        "total_occluded":
            total_occluded,

        "total_occlusion_low":
            total_occlusion_low,

        "total_occlusion_partial":
            total_occlusion_partial,

        "total_occlusion_heavy":
            total_occlusion_heavy,

        "total_truncated":
            total_truncated,

        "total_pelanggan":
            total_pelanggan
    })

# =====================================
# DATAFRAME
# =====================================

df_summary = pd.DataFrame(summary_rows)

print(df_summary.shape)

display(df_summary.head())

# =====================================
# EXPORT CSV
# =====================================

output_file = "project10_summary.csv"

df_summary.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print(f"Selesai -> {output_file}")