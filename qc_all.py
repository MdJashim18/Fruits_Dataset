"""
qc_all.py - run on YOUR computer, next to the extracted All_Fruits folder.

Setup (once):
    pip install pandas pillow imagehash scikit-learn matplotlib

Usage (ROOT = path of the extracted All_Fruits folder):
    python qc_all.py stats  ROOT      # resolution, small images, capture_date counts
    python qc_all.py tree   ROOT      # folder tree for Data Records
    python qc_all.py sample ROOT      # blind re-labelling sample for kappa
    python qc_all.py kappa  ROOT      # after the second rater has filled the template
    python qc_all.py phash  ROOT      # near-duplicate pairs (takes several minutes)
    python qc_all.py fig    ROOT      # clean Figure 3
"""
import os, sys, shutil, random
import pandas as pd

cmd, root = sys.argv[1], sys.argv[2]
meta = pd.read_csv(os.path.join(root, "metadata.csv"))
SEED = 42


def sizes():
    wh = meta["resolution"].str.lower().str.split("x", expand=True).astype(int)
    meta["w"], meta["h"] = wh[0], wh[1]


if cmd == "stats":
    sizes()
    n = len(meta)
    print("records:", n)
    print("capture_date available:", int(meta.capture_date.notna().sum()),
          f"({100*meta.capture_date.notna().mean():.1f}%)")
    print("width  min/max:", meta.w.min(), meta.w.max())
    print("height min/max:", meta.h.min(), meta.h.max())
    short = meta[["w", "h"]].min(axis=1)
    print("shorter side < 500 px:", int((short < 500).sum()), f"({100*(short<500).mean():.1f}%)")
    print("shorter side < 300 px:", int((short < 300).sum()))
    print("\nImages with width < 300 px, by class (the ~250 px cluster in Figure 4):")
    print(meta[meta.w < 300].groupby(["species", "class_label"]).size())
    print("\nfile_size_kb min/median/max:", meta.file_size_kb.min(),
          meta.file_size_kb.median(), meta.file_size_kb.max())

elif cmd == "tree":
    for sp in sorted(os.listdir(root)):
        p = os.path.join(root, sp)
        if os.path.isdir(p):
            print(sp + "/")
            for d in sorted(os.listdir(p)):
                print("    " + d + "/")
        else:
            print(sp)

elif cmd == "sample":
    # up to 15 random images per class (all images of rarer classes), shuffled, blind names
    random.seed(SEED)
    parts = [g.sample(min(len(g), 15), random_state=SEED)
             for _, g in meta.groupby(["species", "class_label"])]
    s = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)
    os.makedirs("recheck_images", exist_ok=True)
    key = []
    for i, r in s.iterrows():
        bid = f"img_{i+1:04d}"
        shutil.copy(os.path.join(root, r.relative_path), os.path.join("recheck_images", bid + ".jpg"))
        key.append((bid, r.relative_path, r.species, r.class_label))
    pd.DataFrame(key, columns=["blind_id", "relative_path", "species", "label1"]).to_csv(
        "recheck_key.csv", index=False)            # KEEP SECRET from the second rater
    pd.DataFrame({"blind_id": [k[0] for k in key], "species": [k[2] for k in key],
                  "label2": ""}).to_csv("recheck_template.csv", index=False)
    classes = meta.groupby("species").class_label.unique()
    with open("allowed_classes.txt", "w") as f:    # give this to the second rater
        for sp, cl in classes.items():
            f.write(sp + ":\n  " + "\n  ".join(sorted(cl)) + "\n")
    print("sample size:", len(s))
    print("Give the rater: recheck_images/, recheck_template.csv, allowed_classes.txt")
    print("Do NOT give recheck_key.csv or the original folders/metadata.")

elif cmd == "kappa":
    from sklearn.metrics import cohen_kappa_score
    key = pd.read_csv("recheck_key.csv")
    t = pd.read_csv("recheck_template.csv")[["blind_id", "label2"]]
    m = key.merge(t, on="blind_id")
    m = m[m.label2.notna() & (m.label2.astype(str).str.strip() != "")]
    m["label2"] = m.label2.astype(str).str.strip()
    print("rated images:", len(m))
    print(f"overall agreement: {100*(m.label1 == m.label2).mean():.1f}%")
    for sp, g in m.groupby("species"):
        print(f"{sp}: n={len(g)}  agreement={100*(g.label1==g.label2).mean():.1f}%  "
              f"kappa={cohen_kappa_score(g.label1, g.label2):.3f}")
    d = m[m.label1 != m.label2]
    print("\nmost frequent disagreements (original -> rater):")
    print(d.groupby(["species", "label1", "label2"]).size().sort_values(ascending=False).head(15))
    d.to_csv("recheck_disagreements.csv", index=False)

elif cmd == "phash":
    import numpy as np, imagehash
    from PIL import Image
    hs = []
    for p in meta.relative_path:
        with Image.open(os.path.join(root, p)) as im:
            hs.append(int(str(imagehash.phash(im)), 16))
    H = np.array(hs, dtype=np.uint64)
    lut = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)
    pairs, n = [], len(H)
    for i in range(0, n, 256):
        x = H[i:i+256, None] ^ H[None, :]
        d = lut[x.view(np.uint8).reshape(x.shape[0], x.shape[1], 8)].sum(axis=2)
        for a, b in zip(*np.where(d <= 4)):
            if i + a < b:
                pairs.append((i + a, int(b)))
    same = cross = 0
    rows = []
    for a, b in pairs:
        ra, rb = meta.iloc[a], meta.iloc[b]
        same_cls = (ra.species == rb.species) and (ra.class_label == rb.class_label)
        same += same_cls; cross += (not same_cls)
        rows.append((ra.relative_path, rb.relative_path, same_cls))
    pd.DataFrame(rows, columns=["image_a", "image_b", "same_class"]).to_csv("near_duplicates.csv", index=False)
    print("near-duplicate pairs (pHash, Hamming <= 4):", len(pairs))
    print("within the same class:", same, "| across different classes:", cross)

elif cmd == "fig":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    df = meta.copy()
    df["species"] = df.species.str.replace("Jackfruits", "Jackfruit")
    def clean(s):
        s = (s.replace("&", " & ").replace("_and_", " & ").replace("_", " ")
              .replace("Inspact", "Insect").replace("Mould", "Mold"))
        return " ".join(s.split()).title().replace(" & ", " & ")
    c = df.groupby(["species", "class_label"]).size().reset_index(name="n").sort_values("n")
    c["label"] = c.species + " - " + c.class_label.map(clean)
    col = {"Mango": "#E8704F", "Lychee": "#2CA089", "Jackfruit": "#457B9D"}
    fig, ax = plt.subplots(figsize=(8, 11))
    ax.barh(c.label, c.n, color=c.species.map(col))
    ax.set_xscale("log")
    ax.set_xlabel("Number of images (log scale)")
    ax.set_ylabel("Crop-condition class")
    ax.legend(handles=[Patch(color=v, label=k) for k, v in col.items()])
    plt.tight_layout()
    plt.savefig("fig3_class_distribution.png", dpi=300)
    print("saved fig3_class_distribution.png;", len(c), "classes, total", int(c.n.sum()))

else:
    print(__doc__)