import os
import sys
import csv
from PIL import Image
from collections import Counter


def get_exif_date(filepath):
    try:
        with Image.open(filepath) as image:
            exif_data = image.getexif()

            if exif_data:
                date_value = exif_data.get(36867) or exif_data.get(306)

                if date_value:
                    return str(date_value)

    except Exception:
        pass

    return ""


def get_image_resolution(filepath):
    try:
        with Image.open(filepath) as image:
            image.load()
            image = image.convert("RGB")

            return f"{image.width}x{image.height}"

    except Exception:
        return ""


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_metadata_csv.py /path/to/All_Fruits")
        sys.exit(1)

    dataset_root = sys.argv[1]

    if not os.path.isdir(dataset_root):
        print(f"Error: '{dataset_root}' is not a valid directory.")
        sys.exit(1)

    output_csv = os.path.join(dataset_root, "metadata.csv")

    valid_extensions = (
        ".jpg",
        ".jpeg",
        ".JPG",
        ".JPEG"
    )

    rows = []
    skipped_files = []

    for species in sorted(os.listdir(dataset_root)):
        species_path = os.path.join(dataset_root, species)

        if not os.path.isdir(species_path):
            continue

        if species == "figures":
            continue

        if species == "jpeg_backup_before_repair":
            continue

        for class_label in sorted(os.listdir(species_path)):
            class_path = os.path.join(species_path, class_label)

            if not os.path.isdir(class_path):
                continue

            for filename in sorted(os.listdir(class_path)):
                if not filename.lower().endswith(
                    (".jpg", ".jpeg")
                ):
                    continue

                filepath = os.path.join(class_path, filename)

                resolution = get_image_resolution(filepath)

                if not resolution:
                    skipped_files.append(filepath)
                    print(f"Skipping unreadable image: {filepath}")
                    continue

                capture_date = get_exif_date(filepath)
                file_size_kb = round(
                    os.path.getsize(filepath) / 1024,
                    1
                )

                rows.append({
                    "filename": filename,
                    "species": species,
                    "class_label": class_label,
                    "resolution": resolution,
                    "capture_date": capture_date,
                    "file_size_kb": file_size_kb,
                    "relative_path": os.path.relpath(
                        filepath,
                        dataset_root
                    )
                })

    if not rows:
        print("No valid image file was found.")
        sys.exit(1)

    fieldnames = [
        "filename",
        "species",
        "class_label",
        "resolution",
        "capture_date",
        "file_size_kb",
        "relative_path"
    ]

    with open(
        output_csv,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rows)

    skipped_log = os.path.join(
        dataset_root,
        "metadata_generation_skipped_files.txt"
    )

    with open(skipped_log, "w", encoding="utf-8") as file:
        if skipped_files:
            file.write("\n".join(skipped_files))
        else:
            file.write(
                "No unreadable image was skipped during metadata generation."
            )

    species_count = Counter(row["species"] for row in rows)

    print("\nMetadata generation completed.")
    print("Valid image records:", len(rows))
    print("Skipped unreadable files:", len(skipped_files))
    print("Metadata CSV:", output_csv)
    print("Skipped-file log:", skipped_log)

    print("\nSpecies-wise count:")
    for species, count in species_count.items():
        print(f"{species}: {count}")


if __name__ == "__main__":
    main()