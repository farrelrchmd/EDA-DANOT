import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ── style ──────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    "figure.dpi"     : 120,
    "axes.titlesize" : 12,
    "axes.labelsize" : 10,
    "figure.facecolor": "white",
})

# ── load data ──────────────────────────────────────────────
df = pd.read_csv("koridor10.csv")

# Parse halte dari task_name  (/HalteName-PNP X/batches/...)
df["halte"] = df["task_name"].str.extract(r"^/([^/]+)-PNP")
df["pnp"]   = df["task_name"].str.extract(r"-PNP (\d+)/")

# Konversi tipe
num_cols = ["xtl","ytl","xbr","ybr","bbox_width","bbox_height",
            "bbox_area","aspect_ratio","relative_area"]
df[num_cols] = df[num_cols].apply(pd.to_numeric, errors="coerce")

print(f"Shape   : {df.shape}")
print(f"Kolom   : {list(df.columns)}")
print(f"Halte   : {df['halte'].nunique()} unik")
print(f"Tasks   : {df['task_id'].nunique()}")
print(f"Frames  : {df['total_frame'].groupby(df['task_id']).first().sum():,}")
print(f"BBoxes  : {len(df):,}")
df.head(3)


# ## 1. Overview Dataset


# Ringkasan per task (1 baris per task)
task_df = df.groupby("task_id").agg(
    halte             = ("halte", "first"),
    pnp               = ("pnp", "first"),
    task_name         = ("task_name", "first"),
    total_frame       = ("total_frame", "first"),
    total_annotation  = ("total_annotation", "first"),
    annotated_frames  = ("annotated_frames", "first"),
    empty_frames      = ("empty_frames", "first"),
    avg_bbox_area     = ("bbox_area", "mean"),
    avg_aspect_ratio  = ("aspect_ratio", "mean"),
).reset_index()

task_df["annotation_density"] = (task_df["total_annotation"] / task_df["total_frame"]).round(2)
task_df["annotated_pct"]      = (task_df["annotated_frames"] / task_df["total_frame"] * 100).round(1)

print("=== STATISTIK PER TASK ===")
print(task_df[["total_frame","total_annotation","annotation_density","annotated_pct"]].describe().round(2))
task_df.head()


# ## 2. Distribusi Anotasi per Halte


halte_df = task_df.groupby("halte").agg(
    n_task           = ("task_id", "count"),
    total_frame      = ("total_frame", "sum"),
    total_annotation = ("total_annotation", "sum"),
    avg_density      = ("annotation_density", "mean"),
    avg_annotated_pct= ("annotated_pct", "mean"),
).reset_index().sort_values("total_annotation", ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle("Distribusi Anotasi per Halte", fontsize=14, fontweight="bold")

# Total anotasi per halte
colors = sns.color_palette("Blues_r", len(halte_df))
bars = axes[0].barh(halte_df["halte"], halte_df["total_annotation"], color=colors)
axes[0].set_xlabel("Total Anotasi")
axes[0].set_title("Total Anotasi per Halte")
for bar, val in zip(bars, halte_df["total_annotation"]):
    axes[0].text(bar.get_width() + 100, bar.get_y() + bar.get_height()/2,
                 f"{val:,}", va="center", fontsize=8)

# Annotation density per halte
colors2 = sns.color_palette("Oranges_r", len(halte_df))
bars2 = axes[1].barh(halte_df["halte"], halte_df["avg_density"], color=colors2)
axes[1].set_xlabel("Rata-rata Anotasi per Frame")
axes[1].set_title("Annotation Density per Halte")
for bar, val in zip(bars2, halte_df["avg_density"]):
    axes[1].text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
                 f"{val:.2f}", va="center", fontsize=8)

plt.tight_layout()
plt.savefig("fig_halte_distribution.png", bbox_inches="tight")
plt.show()
print(halte_df.to_string(index=False))


# ## 3. Analisis Frame


fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Analisis Frame per Task", fontsize=14, fontweight="bold")

# Distribusi total frame per task
axes[0,0].hist(task_df["total_frame"], bins=20, color="#4C72B0", edgecolor="white")
axes[0,0].axvline(task_df["total_frame"].mean(), color="red", linestyle="--",
                   label=f"Mean: {task_df['total_frame'].mean():.0f}")
axes[0,0].set_title("Distribusi Total Frame per Task")
axes[0,0].set_xlabel("Jumlah Frame")
axes[0,0].legend()

# Annotated vs empty frames
data_stack = task_df.groupby("halte")[["annotated_frames","empty_frames"]].sum()
data_stack.plot(kind="barh", stacked=True, ax=axes[0,1],
                color=["#4C72B0","#DD8452"])
axes[0,1].set_title("Annotated vs Empty Frames per Halte")
axes[0,1].set_xlabel("Jumlah Frame")
axes[0,1].legend(["Annotated","Empty"])

# % Annotated frames per task
axes[1,0].hist(task_df["annotated_pct"], bins=20, color="#55A868", edgecolor="white")
axes[1,0].axvline(task_df["annotated_pct"].mean(), color="red", linestyle="--",
                   label=f"Mean: {task_df['annotated_pct'].mean():.1f}%")
axes[1,0].set_title("% Frame yang Teranotasi per Task")
axes[1,0].set_xlabel("Persentase (%)")
axes[1,0].legend()

# Scatter: total frame vs total annotation
sc = axes[1,1].scatter(task_df["total_frame"], task_df["total_annotation"],
                        c=task_df["annotation_density"],
                        cmap="YlOrRd", alpha=0.7, edgecolor="grey", s=60)
plt.colorbar(sc, ax=axes[1,1], label="Density")
axes[1,1].set_title("Total Frame vs Total Anotasi")
axes[1,1].set_xlabel("Total Frame")
axes[1,1].set_ylabel("Total Anotasi")

plt.tight_layout()
plt.savefig("fig_frame_analysis.png", bbox_inches="tight")
plt.show()


# ## 4. Analisis Bounding Box


fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle("Analisis Bounding Box", fontsize=14, fontweight="bold")

# BBox Area distribution
q99 = df["bbox_area"].quantile(0.99)
area_clip = df[df["bbox_area"] <= q99]["bbox_area"]
axes[0,0].hist(area_clip, bins=50, color="#4C72B0", edgecolor="white")
axes[0,0].set_title("Distribusi BBox Area (≤P99)")
axes[0,0].set_xlabel("Area (px²)")

# BBox Width distribution
axes[0,1].hist(df[df["bbox_width"] <= df["bbox_width"].quantile(0.99)]["bbox_width"],
               bins=50, color="#55A868", edgecolor="white")
axes[0,1].set_title("Distribusi BBox Width")
axes[0,1].set_xlabel("Width (px)")

# BBox Height distribution
axes[0,2].hist(df[df["bbox_height"] <= df["bbox_height"].quantile(0.99)]["bbox_height"],
               bins=50, color="#DD8452", edgecolor="white")
axes[0,2].set_title("Distribusi BBox Height")
axes[0,2].set_xlabel("Height (px)")

# Aspect Ratio distribution
ar_clip = df[(df["aspect_ratio"] > 0) & (df["aspect_ratio"] <= df["aspect_ratio"].quantile(0.99))]["aspect_ratio"]
axes[1,0].hist(ar_clip, bins=50, color="#C44E52", edgecolor="white")
axes[1,0].axvline(1.0, color="blue", linestyle="--", label="AR=1 (square)")
axes[1,0].set_title("Distribusi Aspect Ratio (W/H)")
axes[1,0].set_xlabel("Aspect Ratio")
axes[1,0].legend()

# Relative area distribution
axes[1,1].hist(df["relative_area"].dropna() * 100, bins=50, color="#8172B2", edgecolor="white")
axes[1,1].set_title("Distribusi Relative Area (% Frame)")
axes[1,1].set_xlabel("% dari Frame")

# BBox size scatter
sample = df.sample(min(5000, len(df)), random_state=42)
axes[1,2].scatter(sample["bbox_width"], sample["bbox_height"],
                  alpha=0.3, s=10, color="#4C72B0")
axes[1,2].set_title("BBox Width vs Height (sample 5k)")
axes[1,2].set_xlabel("Width (px)")
axes[1,2].set_ylabel("Height (px)")

plt.tight_layout()
plt.savefig("fig_bbox_analysis.png", bbox_inches="tight")
plt.show()

print("=== STATISTIK BBOX ===")
print(df[["bbox_width","bbox_height","bbox_area","aspect_ratio","relative_area"]].describe().round(3))


# ## 5. Distribusi Attributes (Koridor 10)


attr_cols = ["confidence_level", "occlusion_level", "truncated",
             "truncated_level", "pelanggan"]
attr_cols = [c for c in attr_cols if c in df.columns]

n = len(attr_cols)
fig, axes = plt.subplots(1, n, figsize=(4*n, 5))
fig.suptitle("Distribusi Attributes Koridor 10", fontsize=14, fontweight="bold")

for ax, col in zip(axes, attr_cols):
    counts = df[col].value_counts(dropna=False)
    counts.index = counts.index.astype(str)
    bars = ax.bar(counts.index, counts.values,
                  color=sns.color_palette("muted", len(counts)),
                  edgecolor="white")
    ax.set_title(col.replace("_", " ").title())
    ax.set_xlabel("Nilai")
    ax.set_ylabel("Jumlah")
    ax.tick_params(axis="x", rotation=30)
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                f"{val:,}", ha="center", va="bottom", fontsize=8)

plt.tight_layout()
plt.savefig("fig_attributes.png", bbox_inches="tight")
plt.show()


# ## 6. Distribusi Class Name


fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Distribusi Class per Halte", fontsize=14, fontweight="bold")

# Global class distribution
class_counts = df["class_name"].value_counts()
axes[0].bar(class_counts.index.astype(str), class_counts.values,
            color=sns.color_palette("Set2", len(class_counts)), edgecolor="white")
axes[0].set_title("Total per Class")
axes[0].set_xlabel("Class")
axes[0].set_ylabel("Jumlah Anotasi")
for i, (idx, val) in enumerate(class_counts.items()):
    axes[0].text(i, val + 200, f"{val:,}", ha="center", fontsize=8)

# Class per halte (heatmap)
ct = pd.crosstab(df["halte"], df["class_name"])
sns.heatmap(ct, ax=axes[1], cmap="Blues", annot=True, fmt=",",
            linewidths=0.5, cbar_kws={"label": "Jumlah"})
axes[1].set_title("Class Distribution per Halte")
axes[1].set_xlabel("Class")
axes[1].set_ylabel("Halte")
axes[1].tick_params(axis="x", rotation=0)

plt.tight_layout()
plt.savefig("fig_class_distribution.png", bbox_inches="tight")
plt.show()


# ## 7. 🚀 Strategi Batching untuk Optimasi GPU
# 
# **Masalah:** Menjalankan 1029 tasks sekaligus tidak efisien. GPU perlu dimanfaatkan semaksimal mungkin.
# 
# **Strategi:** Group tasks berdasarkan **annotation density** (jumlah objek per frame).
# Tasks dengan density tinggi membutuhkan lebih banyak VRAM, sehingga batch size-nya harus lebih kecil.
# 


# ── Kategorisasi task berdasarkan density ──────────────────
low  = task_df["annotation_density"].quantile(0.33)
high = task_df["annotation_density"].quantile(0.66)

def categorize(d):
    if d <= low:  return "LOW  (bisa batch besar)"
    if d <= high: return "MED  (batch sedang)"
    return            "HIGH (batch kecil)"

task_df["density_group"] = task_df["annotation_density"].apply(categorize)

group_stats = task_df.groupby("density_group").agg(
    n_task            = ("task_id","count"),
    avg_density       = ("annotation_density","mean"),
    avg_frames        = ("total_frame","mean"),
    total_annotations = ("total_annotation","sum"),
    recommended_batch = ("task_id", lambda x: max(1, 16 // max(1, int(x.map(
        task_df.set_index("task_id")["annotation_density"]).mean()))))
).reset_index()

print("=== REKOMENDASI BATCH SIZE per DENSITY GROUP ===")
print(group_stats.to_string(index=False))


# ── Visualisasi density distribution & batching plan ───────
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle("Strategi Batching Berdasarkan Annotation Density", fontsize=13, fontweight="bold")

# Distribusi density
axes[0].hist(task_df["annotation_density"], bins=30, color="#4C72B0", edgecolor="white")
axes[0].axvline(low,  color="orange", linestyle="--", label=f"P33: {low:.1f}")
axes[0].axvline(high, color="red",    linestyle="--", label=f"P66: {high:.1f}")
axes[0].set_title("Distribusi Annotation Density")
axes[0].set_xlabel("Anotasi per Frame")
axes[0].legend()

# Jumlah task per group
grp_counts = task_df["density_group"].value_counts()
colors_grp = ["#55A868","#4C72B0","#C44E52"]
axes[1].bar(grp_counts.index, grp_counts.values, color=colors_grp[:len(grp_counts)], edgecolor="white")
axes[1].set_title("Jumlah Task per Density Group")
axes[1].set_ylabel("Jumlah Task")
for i, (idx, val) in enumerate(grp_counts.items()):
    axes[1].text(i, val + 1, str(val), ha="center", fontweight="bold")

# Density per halte (boxplot)
order = task_df.groupby("halte")["annotation_density"].median().sort_values().index
sns.boxplot(data=task_df, y="halte", x="annotation_density",
            order=order, ax=axes[2], palette="muted")
axes[2].set_title("Density per Halte (Boxplot)")
axes[2].set_xlabel("Anotasi per Frame")
axes[2].set_ylabel("")

plt.tight_layout()
plt.savefig("fig_batching_strategy.png", bbox_inches="tight")
plt.show()


# ## 8. Export Batching Plan


# Tentukan recommended batch size per task
def get_batch_size(density):
    if density <= low:  return 32   # frame sedikit objek → batch besar
    if density <= high: return 16   # sedang
    return 8                         # padat objek → batch kecil

task_df["recommended_batch_size"] = task_df["annotation_density"].apply(get_batch_size)
task_df["priority"] = task_df["annotation_density"].rank(ascending=False).astype(int)

# Sort: HIGH density dulu (lebih butuh perhatian)
batching_plan = task_df[["task_id","task_name","halte","pnp",
                           "total_frame","total_annotation",
                           "annotation_density","density_group",
                           "recommended_batch_size","priority"]].sort_values("priority")

batching_plan.to_csv("batching_plan.csv", index=False)

print(f"✅ Batching plan disimpan ke batching_plan.csv ({len(batching_plan)} tasks)")
print()
print("=== SUMMARY BATCHING PLAN ===")
summary = batching_plan.groupby(["density_group","recommended_batch_size"]).agg(
    n_tasks      = ("task_id","count"),
    total_frames = ("total_frame","sum"),
    avg_density  = ("annotation_density","mean")
).reset_index()
print(summary.to_string(index=False))
print()
print("=== CONTOH 5 TASK PERTAMA ===")
print(batching_plan.head().to_string(index=False))


# ## 9. Sebaran Batch per Tanggal & Halte


# Parse tanggal dari task_name
task_df["batch_date"] = task_df["task_name"].str.extract(r"batch_(\d{8})_")
task_df["batch_date"] = pd.to_datetime(task_df["batch_date"], format="%Y%m%d", errors="coerce")
task_df["date_str"]   = task_df["batch_date"].dt.strftime("%Y-%m-%d")

pivot = task_df.pivot_table(
    index="halte", columns="date_str",
    values="total_annotation", aggfunc="sum", fill_value=0
)

plt.figure(figsize=(16, 7))
sns.heatmap(pivot, cmap="YlOrRd", annot=False, linewidths=0.3,
            cbar_kws={"label": "Total Anotasi"})
plt.title("Heatmap: Total Anotasi per Halte per Tanggal Batch", fontsize=13, fontweight="bold")
plt.xlabel("Tanggal Batch")
plt.ylabel("Halte")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("fig_heatmap_tanggal.png", bbox_inches="tight")
plt.show()


# ## 10. Summary & Rekomendasi


print("=" * 65)
print("📊 SUMMARY EDA DANOT — KORIDOR 10")
print("=" * 65)
print(f"  Tasks          : {task_df['task_id'].nunique():,}")
print(f"  Halte          : {task_df['halte'].nunique()}")
print(f"  Total Frames   : {task_df['total_frame'].sum():,}")
print(f"  Total Anotasi  : {task_df['total_annotation'].sum():,}")
print(f"  BBoxes         : {len(df):,}")
print(f"  Avg density    : {task_df['annotation_density'].mean():.2f} anotasi/frame")
print(f"  Annotated %    : {task_df['annotated_pct'].mean():.1f}% frame teranotasi")
print()
print("🚀 REKOMENDASI BATCHING GPU")
print("-" * 65)
for _, row in batching_plan.groupby("density_group").agg(
    n_task=("task_id","count"),
    recommended_batch_size=("recommended_batch_size","first")
).reset_index().iterrows():
    grp   = row["density_group"].strip()
    n     = row["n_task"]
    bs    = row["recommended_batch_size"]
    steps = -(-n // (1))  # semua task
    print(f"  {grp:<30} → batch_size={bs:2d}  ({n} tasks)")
print()
print("📁 File yang dihasilkan:")
print("   koridor10.csv       — data anotasi lengkap")
print("   batching_plan.csv   — rencana batching per task")
print("   fig_*.png           — semua visualisasi")
print("=" * 65)