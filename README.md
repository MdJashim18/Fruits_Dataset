# An Annotated Image Dataset of Mango, Lychee, and Jackfruit Leaf Diseases from the Chittagong Hill Tracts of Bangladesh

## Version

Version 3

## Dataset summary

This release contains 15,062 smartphone-captured RGB leaf images collected from field sites in Rangamati Hill District, Bangladesh, between October 2025 and May 2026.

- Mango: 7,609 images
- Lychee: 5,445 images
- Jackfruit: 2,008 images
- Total images: 15,062
- Total classes: 39

## Folder structure

The dataset is organised by crop species and class label:

- `Mango/`
- `Lychee/`
- `Jackfruit/`

Each class folder contains JPEG image files.

## Metadata

The file `metadata.csv` contains one record for each released image. Fields include:

- `filename`
- `species`
- `class_label`
- `resolution`
- `capture_date`
- `file_size_kb`
- `relative_path`

## Quality control

- All 15,062 final JPEG files were successfully opened through full pixel decoding.
- During quality control, 1,087 JPEG files with incomplete or unreadable data streams were identified.
- 1,085 recoverable JPEG files were repaired by re-encoding.
- Two fully unreadable JPEG files were removed.
- Exact duplicate analysis initially identified 78 duplicate groups.
- No exact duplicate image groups remained after cleanup using SHA-256 file-content hashing.
- `metadata.csv` contains 15,062 records.

## Annotation

Images were annotated by four contributors and reviewed by an agriculture officer. Labels represent expert-reviewed visual field assessments and should not be interpreted as laboratory-confirmed pathogen identifications.

## Licence

Creative Commons Attribution 4.0 International (CC BY 4.0).