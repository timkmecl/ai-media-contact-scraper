import os
import pandas as pd
import dotenv
from google import genai
from google.genai import types

dotenv.load_dotenv()

def generate(media_name: str, location: str = None):
    client = genai.Client(
        api_key=dotenv.get_key(".env", "GENAI_API_KEY")
    )
    contents = (
        "Iščem kontaktne podatke uredništva medijev (potrebujem **email**, če slučajno vidiš še naslov in telefon, pa daj še te) - moj namen je pošiljanje izjav za javnost, tako da vrni in splošni mail uredništva in v primeru, da obstaja še ločen, ki bi bil bolj ustrezen zame, npr. redakcije, še tega. Use google search tool. Najdi uradno ime medija, spletno stran in spletno stran uredništva/kjer so kontaktni podatki, ime (odgovornega) urednika, email urednika, vrni tudi opis medija v enem stavku. Podano ime morda ni povsem točno, lahko da je uradno ime nekoliko dodatno, če pa medij sploh ne obstaja, pa napiši Ne obstaja\n\nObravnavan medij: "
    )
    contents += media_name
    if location:
        contents += f" (kraj: {location})"
    grounding_tool = types.Tool(
        google_search=types.GoogleSearch()
    )
    config = types.GenerateContentConfig(
        temperature=0.2,
        tools=[grounding_tool],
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

def sanitize_filename(name):
    return "".join(c for c in name if c.isalnum() or c in (" ", "_")).rstrip()

def process_file(input_csv, result_dir, search_dir, has_location=False):
    os.makedirs(result_dir, exist_ok=True)
    os.makedirs(search_dir, exist_ok=True)
    df = pd.read_csv(input_csv)
    for index, row in df.iterrows():
        media_name = row['Ime medija']
        location = row['Lokacija'] if has_location and 'Lokacija' in row else None
        response = generate(media_name, location)
        print(f"Media: {media_name}, Location: {location if location else ''}")
        print(response.text)
        print("-----")
        safe_name = sanitize_filename(media_name)
        with open(f"{result_dir}/{index} {safe_name}.md", "w", encoding="utf-8") as f:
            f.write(response.text)
        with open(f"{search_dir}/{index} {safe_name}.txt", "w", encoding="utf-8") as f:
            f.write(f"Search Query: {response.candidates[0].grounding_metadata.web_search_queries}\n")
            titles = [site.web.title for site in response.candidates[0].grounding_metadata.grounding_chunks if site.web.title]
            f.write(f"Search Pages: {', '.join(titles)}\n")

if __name__ == "__main__":
    # List of (input_csv, result_dir, search_dir, has_location)
    files = [
        ("media_lists_data/local.csv", "intermediate_results/local", "intermediate_results/search_local", True),
        ("media_lists_data/sds.csv", "intermediate_results/sds", "intermediate_results/search_sds", False),
        ("media_lists_data/national.csv", "intermediate_results/national", "intermediate_results/search_national", False),
    ]
    for input_csv, result_dir, search_dir, has_location in files:
        process_file(input_csv, result_dir, search_dir, has_location)
