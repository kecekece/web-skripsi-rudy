# --- Import Library Dasar ---
import pandas as pd
import re
import string
import nltk
from nltk.tokenize import word_tokenize
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

# --- Terjemah (LOCAL MODEL di Colab) ---
from transformers import MarianMTModel, MarianTokenizer
import torch

# --- Wordfreq untuk deteksi kata Inggris (tanpa marker manual) ---
from wordfreq import zipf_frequency

# --- Unduh stopwords bahasa Indonesia ---
# nltk.download('stopwords')
# nltk.download('punkt')
# nltk.download('punkt_tab')
from nltk.corpus import stopwords


def preprocesing(texts):
    stop_words = set(stopwords.words('indonesian'))

    # =====================================
    # LOAD MODEL TERJEMAH DARI FOLDER LOKAL (UPLOAD COLAB)
    # =====================================
    model_path = "./translator"

    tokenizer = MarianTokenizer.from_pretrained("./translator", local_files_only=True)
    model = MarianMTModel.from_pretrained("./translator", local_files_only=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)
    model.eval()


    # =====================================
    # LOAD DATASET
    # =====================================
    df = pd.DataFrame(texts, columns=['komentar'])
    df.dropna(subset=['komentar'], inplace=True)
    df.reset_index(drop=True, inplace=True)


    # =====================================
    # CLEANING DATA & CASE FOLDING
    # =====================================
    def cleaning_data(text):
        text = str(text)
        text = text.lower()                          # case folding
        text = re.sub(r'http\S+|www.\S+', '', text)  # hapus URL
        text = re.sub(r'@\w+|#\w+', '', text)        # hapus mention & hashtag
        text = re.sub(r'\d+', '', text)              # hapus angka
        text = re.sub(r'[^A-Za-z\s]', '', text)      # hapus karakter non-alfabet
        text = text.translate(str.maketrans('', '', string.punctuation))  # hapus tanda baca
        text = re.sub(r'\s+', ' ', text).strip()     # hapus spasi berlebih
        return text
    df['cleaning_data'] = df['komentar'].apply(cleaning_data)


    # =====================================
    # NORMALISASI KATA
    # =====================================
    normalization_dict = pd.read_csv('kamus_alay.csv')
    normalization_map = dict(zip(normalization_dict['slang'], normalization_dict['formal']))

    def normalisasi_kata(text):
        return ' '.join(normalization_map.get(word, word) for word in str(text).split())

    df['normalisasi_kata'] = df['cleaning_data'].apply(normalisasi_kata)


    # =====================================
    # TERJEMAHAN CAMPURAN (HANYA FRASE INGGRIS, TANPA MARKER)
    # =====================================

    # 1) batch translate (cepat & stabil)
    def translate_batch_hf(texts, batch_size=64, max_length=128):
        results = []
        texts = [str(t) for t in texts]

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]

            encoded = tokenizer(
                batch,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=max_length
            ).to(device)

            with torch.inference_mode():
                generated = model.generate(
                    **encoded,
                    num_beams=1,
                    do_sample=False,
                    max_new_tokens=40
                )

            translated = tokenizer.batch_decode(generated, skip_special_tokens=True)
            results.extend(translated)

        return results

    # 2) deteksi kata Inggris otomatis (tanpa marker manual)
    # ambang 3.5 cukup aman; kalau Inggris banyak yang lolos, turunkan ke 3.0
    EN_ZIPF_THRESHOLD = 3.0

    _english_cache = {}

    def is_english_word(w: str) -> bool:
        w = str(w).strip()
        if len(w) < 3:
            return False
        if not re.fullmatch(r"[A-Za-z]+", w):
            return False

        lw = w.lower()
        if lw in _english_cache:
            return _english_cache[lw]

        # stopword Indonesia jangan dianggap Inggris
        if lw in stop_words:
            _english_cache[lw] = False
            return False

        score = zipf_frequency(lw, "en")
        res = score >= EN_ZIPF_THRESHOLD
        _english_cache[lw] = res
        return res

    # 3) ambil frasa Inggris (token Inggris berurutan)
    def extract_english_phrases(text: str):
        tokens = str(text).split()
        phrases, buf = [], []
        for tok in tokens:
            if is_english_word(tok):
                buf.append(tok)
            else:
                if buf:
                    phrases.append(" ".join(buf))
                    buf = []
        if buf:
            phrases.append(" ".join(buf))
        return phrases

    # 4) translate frasa unik saja (hemat & cepat)
    texts = df["normalisasi_kata"].tolist()

    all_phrases = []
    for t in texts:
        all_phrases.extend(extract_english_phrases(t))

    unique_phrases = sorted(set(all_phrases))

    phrase_map = {}
    if unique_phrases:
        translated_phrases = translate_batch_hf(unique_phrases, batch_size=64)
        phrase_map = dict(zip(unique_phrases, translated_phrases))

    # 5) rekonstruksi: ganti frasa Inggris saja, Indonesia tetap
    def translate_mixed_keep_id(text: str) -> str:
        tokens = str(text).split()
        out, buf = [], []

        def flush():
            nonlocal buf
            if not buf:
                return
            ph = " ".join(buf)
            out.append(phrase_map.get(ph, ph))
            buf = []

        for tok in tokens:
            if is_english_word(tok):
                buf.append(tok)
            else:
                flush()
                out.append(tok)

        flush()
        return " ".join(out)

    df["bahasa_indonesia"] = df["normalisasi_kata"].apply(translate_mixed_keep_id)

    # =====================================
    # STOPWORD REMOVAL
    # =====================================
    def remove_stopwords(text):
        words = str(text).split()
        filtered = [w for w in words if w not in stop_words]
        return ' '.join(filtered)

    df['stopword_removal'] = df['bahasa_indonesia'].apply(remove_stopwords)

    # =====================================
    # TOKENISASI
    # =====================================
    def tokenize_text(text):
        return word_tokenize(str(text))

    df['tokenisasi'] = df['stopword_removal'].apply(tokenize_text)

    # =====================================
    # STEMMING
    # =====================================
    factory = StemmerFactory()
    stemmer = factory.create_stemmer()

    def stemming_text(tokens):
        if isinstance(tokens, list):
            text = ' '.join(tokens)
        else:
            text = str(tokens)
        return stemmer.stem(text)

    df['stemming'] = df['tokenisasi'].apply(stemming_text)

    # =====================================
    # SIMPAN HASIL
    # =====================================
    df_final = df[['komentar',
                'cleaning_data',
                'normalisasi_kata',
                'bahasa_indonesia',
                'stopword_removal',
                'tokenisasi',
                'stemming']]
    
    return df_final.values.tolist()