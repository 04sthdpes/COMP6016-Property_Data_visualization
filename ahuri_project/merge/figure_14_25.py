def merge_csv_files(csv_14_18, csv_19_25, output_file):
    try:
        f1 = open(csv_14_18, "r")
    except:
        print("Error: Cannot open file:", csv_14_18)
        return

    try:
        f2 = open(csv_19_25, "r")
    except:
        print("Error: Cannot open file:", csv_19_25)
        f1.close()
        return

    try:
        fout = open(output_file, "w")
    except:
        print("Error: Cannot create output file:", output_file)
        f1.close()
        f2.close()
        return

    try:
        # Copy all lines from csv_14_18
        line1 = f1.readline()
        while line1 != "":
            fout.write(line1)
            line1 = f1.readline()

        # Skip the header of csv_19_25
        header2 = f2.readline()

        # Copy all lines from csv_19_25 (except header)
        line2 = f2.readline()
        while line2 != "":
            fout.write(line2)
            line2 = f2.readline()

    except:
        print("Error: Failed during file processing.")
    finally:
        f1.close()
        f2.close()
        fout.close()
        print("File merge process completed.")

def main():
    csv_14_18 = "static/csv/2014_18/figures_captions_2014_18.csv"
    csv_19_25 = "static/csv/2019_25/figures_captions_2019_25.csv"
    output_file = "static/csv/main_14_25/figure_caption_14_25.csv"
    merge_csv_files(csv_14_18, csv_19_25, output_file)

if __name__ == "__main__":
    main()
