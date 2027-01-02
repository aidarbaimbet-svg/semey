"""Download only the URL columns of PhreshPhish (CC BY 4.0), without the HTML.

Setup:  pip install huggingface_hub pyarrow
Run:    python get_phreshphish_urls.py
"""
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem

# Fixed dataset version: split index files refer to row numbers, so the source must not change.
REVISION = "eca603e0ecd4f698f8d4d226c088659e72681239"
REPO = f"datasets/phreshphish/phreshphish@{REVISION}"
COLUMNS = ["url", "label", "date", "lang", "target"]
OUT = "phreshphish_urls.csv.gz"


def main(fs=None):
    fs = fs or HfFileSystem()
    files = sorted(fs.glob(f"{REPO}/data/*.parquet"))
    if not files:
        raise SystemExit("No parquet files found. Check the internet connection.")

    parts = []
    for i, path in enumerate(files, 1):
        with fs.open(path, "rb") as handle:
            table = pq.ParquetFile(handle).read(columns=COLUMNS)
        split = path.rsplit("/", 1)[-1].split("-")[0]  # train / test
        table = table.append_column("split", pa.array([split] * table.num_rows))
        parts.append(table)
        print(f"{i}/{len(files)}  {path.rsplit('/', 1)[-1]}  {table.num_rows} rows", flush=True)

    data = pa.concat_tables(parts, promote_options="permissive")
    with pa.CompressedOutputStream(OUT, "gzip") as out:
        pacsv.write_csv(data, out)
    print(f"Done: {data.num_rows} rows -> {OUT}")


if __name__ == "__main__":
    main()
