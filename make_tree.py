from pathlib import Path

ROOT = Path(r"D:/Research/All_Fruits")
IMG = {".jpg", ".jpeg", ".png"}

lines = [ROOT.name + "/"]
total = 0
counts = []

for sp in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")):
    lines.append(f"    {sp.name}/")
    for cl in sorted(c for c in sp.iterdir() if c.is_dir() and not c.name.startswith(".")):
        n = sum(1 for f in cl.rglob("*") if f.suffix.lower() in IMG)
        total += n
        counts.append((sp.name, cl.name, n))
        lines.append(f"        {cl.name}/")

for f in sorted(p for p in ROOT.iterdir() if p.is_file()):
    lines.append(f"    {f.name}")

tree = "\n".join(lines)
print("=== PASTE INSIDE \\begin{verbatim} ===")
print(tree)
print("\n=== COUNTS (species, class, images) ===")
for sp, cl, n in counts:
    print(f"{sp:12s} {cl:35s} {n}")
print("\nTOTAL IMAGES:", total, "| CLASSES:", len(counts))

Path("tree_output.txt").write_text(tree, encoding="utf-8")