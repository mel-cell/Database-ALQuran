import xml.etree.ElementTree as ET
import json
import sqlite3
import csv
import os
import requests
import time

# Configurations
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_DIR = os.path.join(BASE_DIR, 'data', 'raw')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

# Output subfolders as organized by user
OUTPUT_JSON_DIR = os.path.join(OUTPUT_DIR, 'json')
OUTPUT_CSV_DIR = os.path.join(OUTPUT_DIR, 'csv')
OUTPUT_SQL_DIR = os.path.join(OUTPUT_DIR, 'sql')

XML_FILE = os.path.join(RAW_DATA_DIR, 'quran-simple.xml') 
TRANSLATION_JSON = os.path.join(RAW_DATA_DIR, 'translation_id.json')
SURAH_INFO_JSON = os.path.join(RAW_DATA_DIR, 'surah_info.json')

SQLITE_DB = os.path.join(OUTPUT_SQL_DIR, 'quran.db')
CSV_FILE = os.path.join(OUTPUT_CSV_DIR, 'quran_full.csv')

# JSON Output Paths
FULL_JSON = os.path.join(OUTPUT_JSON_DIR, 'quran_full.json')
ARABIC_JSON = os.path.join(OUTPUT_JSON_DIR, 'quran_arabic.json')
TRANSLATION_JSON_OUT = os.path.join(OUTPUT_JSON_DIR, 'quran_translation_id.json')

API_BASE_URL = "https://equran.id/api/v2/surat"

def ensure_dirs():
    """Create necessary directories if they don't exist."""
    for d in [RAW_DATA_DIR, OUTPUT_JSON_DIR, OUTPUT_CSV_DIR, OUTPUT_SQL_DIR]:
        if not os.path.exists(d):
            print(f"Creating directory: {d}")
            os.makedirs(d)

def fetch_surah_info():
    """Fetch list of surahs from equran.id API."""
    if os.path.exists(SURAH_INFO_JSON):
        # We check if it's not empty
        if os.path.getsize(SURAH_INFO_JSON) > 100:
            print("Surah info already exists locally.")
            with open(SURAH_INFO_JSON, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    print("Fetching surah info from API...")
    try:
        response = requests.get(API_BASE_URL)
        if response.status_code == 200:
            data = response.json()['data']
            with open(SURAH_INFO_JSON, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return data
        else:
            print(f"Error fetching surah info: {response.status_code}")
            return None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

def fetch_translation_data():
    """Fetch all surah translations from equran.id API."""
    if os.path.exists(TRANSLATION_JSON):
        if os.path.getsize(TRANSLATION_JSON) > 1000:
            print("Translation data already exists locally.")
            with open(TRANSLATION_JSON, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    print("Fetching translations from API (this might take a while)...")
    all_translations = {}
    
    for i in range(1, 115):
        print(f"Fetching Surah {i}...")
        try:
            url = f"{API_BASE_URL}/{i}"
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()['data']
                all_translations[str(i)] = data
            else:
                print(f"Error fetching Surah {i}: {response.status_code}")
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching Surah {i}: {e}")
            break
            
    with open(TRANSLATION_JSON, 'w', encoding='utf-8') as f:
        json.dump(all_translations, f, indent=2, ensure_ascii=False)
    
    return all_translations

def parse_tanzil_xml(xml_path):
    """Parse Arabic text from Tanzil XML."""
    if not os.path.exists(xml_path):
        print(f"XML file not found: {xml_path}")
        return None
    
    print(f"Parsing XML file: {xml_path}")
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    arabic_data = {}
    for sura in root.findall('sura'):
        sura_idx = sura.attrib['index']
        verses = {}
        for aya in sura.findall('aya'):
            aya_idx = aya.attrib['index']
            text = aya.attrib['text']
            verses[aya_idx] = text
        arabic_data[sura_idx] = verses
    
    return arabic_data

def process_data():
    """Merge data and export to multiple formats."""
    ensure_dirs()
    
    # 1. Get Arabic text from XML
    arabic_data_xml = parse_tanzil_xml(XML_FILE)
    if not arabic_data_xml:
        alt_xml = os.path.join(RAW_DATA_DIR, 'quran-uthmani.xml')
        arabic_data_xml = parse_tanzil_xml(alt_xml)

    # 2. Get Info and Indonesian translations
    surah_info = fetch_surah_info()
    translation_data = fetch_translation_data()
    
    if not surah_info or not translation_data:
        print("Failed to load surah info or translation data.")
        return

    full_quran = []
    arabic_only_quran = []
    translation_only_quran = []
    flat_data = []

    print("Merging data...")
    for surah in surah_info:
        num = surah['nomor']
        num_str = str(num)
        surah_detail = translation_data.get(num_str, {})
        
        verses_full = []
        verses_arabic = []
        verses_translation = []

        for v_item in surah_detail.get('ayat', []):
            v_num = v_item['nomorAyat']
            v_num_str = str(v_num)
            
            # 1. Arabic Text (Always prioritize XML for Uthmani/Simple text consistency)
            teks_arab_final = ""
            if arabic_data_xml and num_str in arabic_data_xml and v_num_str in arabic_data_xml[num_str]:
                teks_arab_final = arabic_data_xml[num_str][v_num_str]
            else:
                teks_arab_final = v_item.get('teksArab', '')

            # 2. Translation & Latin (From API)
            teks_latin = v_item.get('teksLatin', '')
            teks_indo = v_item.get('teksIndonesia', '')

            # Full Version
            verses_full.append({
                "nomorAyat": v_num,
                "teksArab": teks_arab_final,
                "teksLatin": teks_latin,
                "teksIndonesia": teks_indo
            })

            # Arabic Only Version
            verses_arabic.append({
                "nomorAyat": v_num,
                "teksArab": teks_arab_final
            })

            # Translation Only Version
            verses_translation.append({
                "nomorAyat": v_num,
                "teksLatin": teks_latin,
                "teksIndonesia": teks_indo
            })
            
            # Flat mapping
            flat_data.append((
                num, 
                surah['namaLatin'],
                v_num,
                teks_arab_final,
                teks_latin,
                teks_indo
            ))

        full_quran.append({
            **surah,
            "ayat": verses_full
        })

        arabic_only_quran.append({
            "nomor": num,
            "nama": surah['nama'],
            "namaLatin": surah['namaLatin'],
            "ayat": verses_arabic
        })

        translation_only_quran.append({
            "nomor": num,
            "namaLatin": surah['namaLatin'],
            "arti": surah['arti'],
            "ayat": verses_translation
        })

    # Exporting
    print(f"Exporting JSON files to {OUTPUT_JSON_DIR}...")
    with open(FULL_JSON, 'w', encoding='utf-8') as f:
        json.dump(full_quran, f, indent=2, ensure_ascii=False)
    
    with open(ARABIC_JSON, 'w', encoding='utf-8') as f:
        json.dump(arabic_only_quran, f, indent=2, ensure_ascii=False)
        
    with open(TRANSLATION_JSON_OUT, 'w', encoding='utf-8') as f:
        json.dump(translation_only_quran, f, indent=2, ensure_ascii=False)
    
    print(f"Exporting CSV file to {CSV_FILE}...")
    with open(CSV_FILE, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['surah_no', 'surah_name', 'verse_no', 'arabic', 'latin', 'indonesian'])
        writer.writerows(flat_data)

    print(f"Exporting SQLite DB to {SQLITE_DB}...")
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    cursor.execute('DROP TABLE IF EXISTS quran')
    cursor.execute('''
        CREATE TABLE quran (
            surah_no INTEGER,
            surah_name TEXT,
            verse_no INTEGER,
            arabic TEXT,
            latin TEXT,
            indonesian TEXT
        )
    ''')
    cursor.executemany('INSERT INTO quran VALUES (?,?,?,?,?,?)', flat_data)
    conn.commit()
    conn.close()

    print("All tasks finished successfully!")

if __name__ == "__main__":
    process_data()
