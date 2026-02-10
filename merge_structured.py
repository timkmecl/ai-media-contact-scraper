import os
import pandas as pd

def combine_csv_files(folder, output_file):
    combined_df = pd.DataFrame()
    for filename in sorted(os.listdir(folder), key=lambda x: int(x.split(" ")[0]) if x.split(" ")[0].isdigit() else 0):
        if not filename.endswith(".csv"):
            continue
        file_path = os.path.join(folder, filename)
        with open(file_path, "r", encoding="utf-8") as f:
            first_line = f.readline().strip()
            if not first_line.startswith("Regija"):
                continue
        df = pd.read_csv(file_path, encoding="utf-8", delimiter=",", skipinitialspace=True)
        combined_df = pd.concat([combined_df, df], ignore_index=True)
    combined_df.to_csv(output_file, index=False)

def merge_combined_files(input_files, output_file):
    combined_df = pd.DataFrame()
    for file in input_files:
        df = pd.read_csv(file)
        combined_df = pd.concat([combined_df, df], ignore_index=True)
    combined_df.to_csv(output_file, index=False)

def extract_unique_emails(csv_file, extra_emails_file=None, output_txt="emails.txt"):
    df = pd.read_csv(csv_file, encoding="utf-8", delimiter=",")
    unique_emails = set()
    for email_list in df['Email naslov']:
        emails = [email.strip() for email in str(email_list).split(",")]
        for email in emails:
            if email:
                unique_emails.add(email)
    # Optionally add extra emails from a text/markdown file
    if extra_emails_file and os.path.exists(extra_emails_file):
        with open(extra_emails_file, "r", encoding="utf-8") as f:
            for line in f:
                email = line.strip().rstrip(";")
                if email:
                    unique_emails.add(email)
    with open(output_txt, "w", encoding="utf-8") as f:
        for email in sorted(unique_emails, key=lambda x: x.split("@")[-1]):
            f.write(email + ";\n")

if __name__ == "__main__":
    combine_csv_files("outputs/local", "outputs/combined_local.csv")
    combine_csv_files("outputs/sds", "outputs/combined_sds.csv")
    combine_csv_files("outputs/national", "outputs/combined_national.csv")
    merge_combined_files(["outputs/combined_national.csv",
                        "outputs/combined_local.csv",
                        "outputs/combined_sds.csv"], 
        "outputs/combined_all_media.csv"
    )
    # Optionally add emails from a markdown file (e.g., media_lists/extra.md)
    extract_unique_emails("outputs/combined_all_media.csv", output_txt="emails.txt")
