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
        "static/csv/2019_25/figures_captions_2019.csv",
        "static/csv/2019_25/figures_captions_2020.csv",
        "static/csv/2019_25/figures_captions_2021.csv",
        "static/csv/2019_25/figures_captions_2022.csv",
        "static/csv/2019_25/figures_captions_2023.csv",
        "static/csv/2019_25/figures_captions_2024.csv",
        "static/csv/2019_25/figures_captions_2025.csv"
    ]
    output_file = "static/csv/2019_25/figures_captions_2019_25.csv"
    merge_csv_files(csv_files, output_file)

if __name__ == "__main__":
    main()
