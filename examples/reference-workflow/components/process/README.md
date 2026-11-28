# Process
Run from the reference workflow directory: `python components/process/main.py --input INPUT --output OUTPUT --config configs/default.yaml`.
Input: image. Output: index GeoTIFF, output manifest and execution result.
Input paths are relative to INPUT. Inputs remain read-only. Missing dependencies exit 3; invalid inputs exit 2; processing errors exit 1; success exits 0.
