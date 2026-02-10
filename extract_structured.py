import os
import dotenv
import pandas as pd
from google import genai
from google.genai import types

dotenv.load_dotenv()

prompt = """**Role:** You are a Media Relations Specialist. Your task is to extract contact information from text and format it into a CSV specifically for sending press releases.

**Task:**
Analyze the provided text and extract data for the following CSV columns:
`Regija, Tip medija, Lokacija/opomba, Ime medija, Spletna stran, Email naslov, Namen emaila, Odgovorni urednik, Opis medija`

**Email Selection Logic (CRITICAL):**
Your goal is to find the best address(es) for a press release without "burying" the entire staff. Follow these rules:
1.  **Prioritize General Emails:** Always extract the general editorial email (e.g., `urednistvo@`, `info@`, `redakcija@`, `novice@`).
2.  **Web vs. Print:** If there is a specific email e.g. for the "Web/Portal" edition as well as a general one, extract **both**, as they are equally relevant for digital PR.
3.  **Personal vs. General:** If a general editorial email is available, **do not** extract the personal emails of the editors (e.g., `name.surname@`). 
4.  **Exception:** Extract the personal email of the Editor-in-Chief **only if** no general editorial email is provided in the text.
5.  **Departmental Emails:** Ignore niche emails (like `sport@`, `marketing@`, or `oglasevanje@`) unless they are the only contact provided.

**Formatting Rules:**
-   **One row per selected email.**
-   **Consistency:** The `Regija`, `Lokacija/opomba`, `Ime medija`, `Spletna stran`, `Odgovorni urednik`, and `Opis medija` must be identical for all rows belonging to the same media outlet.
-   **Regija** is one of 'Osrednjeslovenska', 'Gorenjska', 'Štajerska (Podravje/Savinjska)', 'Koroška', 'Pomurska', 'Dolenjska/Posavje/Bela krajina', 'Primorska in Obala', 'Notranjsko-kraška', 'Zasavska', 'Državni nivo'
-   **CSV Format:** Use commas as delimiters. Wrap fields containing commas (like the Description) in double quotes.
-   **Language:** Slovenian.

---
**Input Text:**
"""

def generate(input_text, extra=None):
    client = genai.Client(
        api_key=dotenv.get_key(".env", "GENAI_API_KEY")
    )
    contents = prompt + input_text
    if extra:
        contents += "\n" + extra
    config = types.GenerateContentConfig(
        temperature=0.2,
        thinking_config=types.ThinkingConfig(
            thinking_level="LOW",
        ),
    )
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=contents,
        config=config,
    )
    return response

def process_folder(input_folder, output_folder, csv_path, metadata_fields):
    os.makedirs(output_folder, exist_ok=True)
    df = pd.read_csv(csv_path)
    for filename in os.listdir(input_folder):
        if not filename.endswith(".md"):
            continue
        with open(os.path.join(input_folder, filename), "r", encoding="utf-8") as f:
            input_text = f.read()
        row_index = int(filename.split(" ")[0])
        row = df.iloc[row_index]
        metadata = ",".join(str(row[field]) for field in metadata_fields)
        # Compose the metadata prompt
        if "Opomba" in metadata_fields:
            meta_prompt = f"\n\nMetadata (Regija, tip medija, opomba; may be inaccurate, prefer the data in the above text if present): {metadata}"
        else:
            meta_prompt = f"\n\nMetadata (Regija, tip medija, lokacija; may be inaccurate, prefer the data in the above text if present): {metadata}"
        response = generate(input_text + meta_prompt)
        output_filename = os.path.join(output_folder, filename.replace(".md", ".csv"))
        with open(output_filename, "w", encoding="utf-8") as out:
            out.write(response.text)

if __name__ == "__main__":
    configs = [
        # (input_folder, output_folder, csv_path, metadata_fields)
        ("intermediate_results/local", "outputs/local", "media_lists_data/local.csv", ["Regija", "Tip medija", "Lokacija"]),
        ("intermediate_results/sds", "outputs/sds", "media_lists_data/sds.csv", ["Regija", "Tip medija", "Opomba"]),
        ("intermediate_results/national", "outputs/national", "media_lists_data/national.csv", ["Regija", "Tip medija", "Opomba"]),
    ]
    for input_folder, output_folder, csv_path, metadata_fields in configs:
        process_folder(input_folder, output_folder, csv_path, metadata_fields)
