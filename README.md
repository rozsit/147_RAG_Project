# RAG Chat

Egy helyi RAG (Retrieval-Augmented Generation) alapú chat alkalmazás,
amely a Google Gemini API-t használja, és képes megjegyezni a korábbi
beszélgetéseket ChromaDB segítségével.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![PySide6](https://img.shields.io/badge/PySide6-6.11-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Funkciók

- 💬 **Chat felület** – PySide6 alapú sötét témájú GUI
- 🧠 **Hosszú távú memória** – ChromaDB vektoros adatbázis
- 🔍 **Szemantikus keresés** – releváns korábbi üzenetek visszakeresése
- 📄 **Dokumentum import** – TXT fájlok betöltése a memóriába
- 💾 **Automatikus backup** – ChromaDB mentése bezáráskor
- 🐛 **Debug mód** – keresési találatok vizualizálása

---

## Rendszerkövetelmények

- Python 3.12+
- Windows 10/11
- Google Gemini API kulcs ([szerezd be itt](https://aistudio.google.com/app/apikey))
- ~500MB szabad lemezterület (embedding modell)

---

## Telepítés

### 1. Repository klónozása:

```bash
git clone https://github.com/rozsit/147_RAG_Project.git
```

### 2. Virtuális környezet létrehozása:

```bash
python -m venv env
env\Scripts\activate
```

### 3. Csomagok telepítése:

```bash
pip install -r requirements.txt
```

### 4. API kulcs beállítása:

Hozz létre egy `.env` fájlt a projekt gyökérben:

```
GEMINI_API_KEY=ide_írd_a_saját_api_kulcsod
```

API kulcs megszerzése: [Google AI Studio](https://aistudio.google.com/app/apikey)

---

## Indítás

### Dupla kattintással (Windows):

```
start.bat dupla kattintás
```

### Parancssorból:

```bash
env\Scripts\activate
python main.py
```

---

## Projekt struktúra

```
rag_project/
│
├── src/                    # forráskód
│   ├── app.py              # főablak (PySide6)
│   ├── config.py           # beállítások
│   ├── processing.py       # üzenet feldolgozás
│   ├── llm/
│   │   └── gemini.py       # Gemini API kliens
│   ├── memory/
│   │   ├── short_term.py   # session memória
│   │   └── long_term.py    # ChromaDB memória
│   ├── rag/
│   │   ├── embedder.py     # szöveg vektorizálás
│   │   └── retriever.py    # kontextus keresés
│   └── utils/
│       ├── backup.py       # automatikus mentés
│       ├── chat_display.py # chat megjelenítés
│       ├── console.py      # konzol kezelés
│       ├── exporter.py     # chat export
│       ├── init_worker.py  # háttérbeli init
│       └── theme.py        # sötét téma
│
├── tests/                  # tesztek
│   ├── conftest.py
│   ├── test_short_term.py
│   ├── test_long_term.py
│   ├── test_embedder.py
│   ├── test_retriever.py
│   ├── test_processing.py
│   ├── test_backup.py
│   └── test_gui.py
│
├── assets/                 # ikonok
├── data/                   # adatbázis (auto generált)
├── main.py                 # belépési pont
├── start.bat               # Windows indító script
├── requirements.txt
├── .env                    # API kulcs
└── .gitignore
```

---

## Használat

### Chat parancsok:

| Parancs | Leírás |
|---------|--------|
| `/help` | elérhető parancsok listája |
| `/clear` | rövid távú memória törlése |
| `/delete_session` | jelenlegi session törlése |
| `/stats` | memória és token statisztikák |
| `/debug` | debug mód bekapcsolása |
| `/nodebug` | debug mód kikapcsolása |

### Dokumentum importálás:

```bash
python tests/import_txt.py dokumentum.txt "Dokumentum neve"
```

### Backup visszaállítása:

```bash
python tests/restore_backup.py
```

---

## Tesztek futtatása:

```bash
pip install pytest pytest-qt pytest-mock
pytest tests/ -v
```

---

## Konfiguráció

A `src/config.py` fájlban módosítható beállítások:

| Beállítás | Alapértelmezett | Leírás |
|-----------|----------------|--------|
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | használt modell |
| `EMBEDDING_MODEL` | `paraphrase-multilingual-MiniLM-L12-v2` | embedding modell |
| `TOP_K_RESULTS` | `5` | visszaadott találatok száma |
| `MIN_RELEVANCE_SCORE` | `0.5` | minimális relevancia |
| `MAX_SHORT_TERM` | `10` | rövid távú memória limit |
| `MAX_ENTRIES` | `500` | hosszú távú memória limit |
| `MAX_AGE_DAYS` | `30` | bejegyzések max kora |
| `MAX_BACKUPS` | `5` | megőrzött backupok száma |
| `DEV_MODE` | `True` | fejlesztői mód |

---

## Technológiák

| Technológia | Verzió | Leírás |
|-------------|--------|--------|
| Python | 3.12 | programozási nyelv |
| PySide6 | 6.11 | GUI keretrendszer |
| Google Gemini | 3.1-flash-lite | nagy nyelvi modell |
| ChromaDB | latest | vektoros adatbázis |
| sentence-transformers | latest | embedding modell |
| google-genai | latest | Gemini API kliens |

---

## Licenc

MIT License – szabadon felhasználható és módosítható.

---

## Szerző

**rozsit** – [GitHub](https://github.com/rozsit)