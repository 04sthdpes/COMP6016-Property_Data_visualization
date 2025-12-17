import os

def merge_csv_files(csv_files, output_file):
    try:
        fout = open(output_file, "w", encoding="utf-8")
    except:
        print("Error: Cannot create output file:", output_file)
        return

    for i, csv_path in enumerate(csv_files):
        try:
            with open(csv_path, "r", encoding="utf-8") as fin:
                lines = fin.readlines()
                if not lines:
                    print(f"⚠️ Skipping empty file: {csv_path}")
                    continue

                if i == 0:
                    # Write header from the first file
                    fout.writelines(lines)
                else:
                    # Skip header and write remaining
                    fout.writelines(lines[1:])
        except Exception as e:
            print(f"❌ Error processing file {csv_path}: {e}")
            continue

    fout.close()
    print("✅ File merge process completed:", output_file)

def main():
    csv_files = [
        "static/csv/2014_18/figures_captions_2014.csv",
        "static/csv/2014_18/figures_captions_2015.csv",
        "static/csv/2014_18/figures_captions_2016.csv",
        "static/csv/2014_18/figures_captions_2017.csv",
        "static/csv/2014_18/figures_captions_2018.csv"
    ]
    output_file = "static/csv/2014_18/figures_captions_2014_18.csv"
    merge_csv_files(csv_files, output_file)

if __name__ == "__main__":
    main()
