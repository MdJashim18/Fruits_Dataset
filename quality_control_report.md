# Quality-control report

## Final release summary

- Final image count: 15,062
- Mango images: 7,609
- Lychee images: 5,445
- Jackfruit images: 2,008
- Total classes: 39
- Metadata records: 15,062

## JPEG integrity validation

All final JPEG image files were evaluated through full pixel decoding using Pillow.

- Files identified with incomplete or unreadable data streams during quality control: 1,087
- Recoverable JPEG files successfully re-encoded: 1,085
- Fully unreadable JPEG files removed: 2
- Unreadable JPEG files remaining in Version 3: 0

## Exact duplicate validation

Exact duplicate detection was conducted using SHA-256 file-content hashing.

- Initial duplicate groups identified: 78
- Same-class duplicate groups: 54
- Cross-class duplicate groups: 24
- Exact duplicate groups remaining in Version 3: 0

## Metadata validation

The metadata.csv file was regenerated after image repair and duplicate cleanup.

- metadata.csv records: 15,062
- Final image files: 15,062
- Missing image references: 0