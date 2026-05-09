# Local PDF Assistant

Local PDF Assistant is a local Windows app for asking questions about PDF documents. It uses Ollama for local AI models and stores its local vector index in Qdrant file storage under `data/qdrant`.

The app is designed to run locally on the user's Windows machine, not as a hosted multi-user web service. It currently supports three document/answer languages: German, Polish, and English.

It is designed for non-technical users: unzip the release, run the installer script, put PDFs in `docs`, open the browser UI, and index.

## Prerequisites

Install these once on Windows:

- Windows PowerShell
- Python 3.11 or newer: https://www.python.org/downloads/windows/
- Ollama for Windows: https://ollama.com/download/windows

When installing Python, enable **Add python.exe to PATH**.

## Setup

Open PowerShell in the project folder and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\Install.ps1
```

The execution policy command only affects the current PowerShell window. It helps on Windows systems where local scripts are blocked by default.

The installer:

- creates `.venv`
- installs Python packages from `requirements.txt`
- creates `docs` if it does not exist
- checks that Ollama is reachable
- downloads the required Ollama models:
  - `llama3.2`
  - `embeddinggemma`

Model download can take a while the first time.

## Add PDFs

Put PDF files in `docs`.

You can also copy whole folders into `docs`; PDFs are discovered recursively. For example:

```text
docs/
  project-a/
    manual.pdf
  standards/
    electrical/
      document.pdf
```

PDF source paths are stored relative to `docs`, so subfolder paths are preserved in search results.

## Run

Start the app:

```powershell
.\Run.ps1
```

Open:

```text
http://localhost:8000
```

From the browser UI you can:

- ask questions from indexed PDFs
- open the local `docs` folder in File Explorer
- see the number of discovered PDF files
- expand the document list when needed
- reset and rebuild the local index
- edit, save, and reset the system prompt

Use **Reset and index PDFs** after adding, removing, moving, or renaming PDF files or folders. Indexing synchronizes Qdrant with the current `docs` folder, so stale paths are removed.

## How Answers Work

PDFs are split into page-based text chunks. Each chunk stores:

- relative PDF path
- page number
- raw text
- normalized text
- embedding vector

When you ask a question:

1. The question is embedded with Ollama.
2. Qdrant returns vector-search candidates.
3. A lightweight keyword score is added.
4. The app combines vector and keyword scores.
5. The best dynamic set of sources is sent to the model.
6. The answer is shown separately from source cards.

Sources show file name/path, page, combined score, vector score, and keyword score. Retrieved text is not shown in the UI.

## Language and Prompts

The app currently supports three languages:

- German
- Polish
- English

Language settings live in:

```text
language_config.json
```

This file contains:

- language labels
- default system prompts
- default question placeholders
- fallback “I do not know” answers
- language detection markers

The app detects the dominant language in the PDFs and uses the matching prompt. Edited prompts are saved across server restarts in:

```text
data/prompts.json
```

Use **Edit prompt** in the UI to modify the active prompt. Use **Save prompt** to persist it, or **Reset prompt** to return to the default from `language_config.json`.

## API

Useful endpoints:

- `GET /` opens the browser UI
- `GET /health` returns basic app/model/storage status
- `GET /status` returns PDF count, indexed chunk count, and detected document language
- `GET /prompts` returns language config and the active saved/default prompt
- `POST /prompts` saves a prompt override
- `DELETE /prompts/{language}` removes a saved prompt override
- `POST /open-docs-folder` opens `docs` in File Explorer on the server machine
- `POST /ask` asks a question
- `POST /index` indexes PDFs and synchronizes stale file paths
- `POST /reset` clears the local Qdrant collection
- `POST /rebuild` clears and re-indexes everything in `docs`

## Data Locations

- PDFs: `docs`
- Local vector database: `data/qdrant`
- Saved prompt overrides: `data/prompts.json`
- Python environment: `.venv`
- Language defaults: `language_config.json`

Runtime folders such as `.venv`, `data`, caches, and user PDFs are ignored by git.

## Project Structure

- `app.py` starts FastAPI
- `VERSION` contains the application version used by the app and release package
- `pdf_rag/core/config.py` contains environment-based settings
- `pdf_rag/core/schemas.py` contains request/response models and data classes
- `pdf_rag/parsing/pdf_parser.py` extracts page-based text chunks from PDFs
- `pdf_rag/parsing/text_utils.py` contains text cleanup, chunking, and ID helpers
- `pdf_rag/services/documents.py` manages the local `docs` folder
- `pdf_rag/services/language_config.py` loads language defaults from JSON
- `pdf_rag/services/language_detection.py` detects the dominant PDF language
- `pdf_rag/services/ollama_client.py` talks to Ollama
- `pdf_rag/services/prompt_store.py` persists edited prompts
- `pdf_rag/services/rag.py` handles indexing, hybrid retrieval, prompts, and answers
- `pdf_rag/services/vector_store.py` manages local Qdrant storage
- `pdf_rag/web/routes.py` defines HTTP routes
- `pdf_rag/web/ui.py` contains the embedded HTML/CSS/JavaScript UI

## Configuration

You can override defaults with environment variables:

```powershell
$env:PDF_DIR = ".\docs"
$env:DATA_DIR = ".\data"
$env:LANGUAGE_CONFIG_PATH = ".\language_config.json"
$env:SAVED_PROMPTS_PATH = ".\data\prompts.json"
$env:QDRANT_PATH = ".\data\qdrant"
$env:QDRANT_COLLECTION = "pdf_knowledge_base"
$env:OLLAMA_BASE_URL = "http://localhost:11434"
$env:OLLAMA_CHAT_MODEL = "llama3.2"
$env:OLLAMA_EMBED_MODEL = "embeddinggemma"
$env:CHUNK_SIZE = "1200"
$env:CHUNK_OVERLAP = "200"
$env:RETRIEVAL_CANDIDATES = "20"
$env:MAX_SOURCES = "8"
$env:MIN_SOURCES = "1"
$env:SOURCE_RELATIVE_SCORE = "0.85"
$env:VECTOR_SCORE_WEIGHT = "0.75"
$env:KEYWORD_SCORE_WEIGHT = "0.25"
```

`QDRANT_URL` is still supported for advanced users who want to connect to a separate Qdrant server. The normal setup uses local file storage and does not require a database installation.

### Folder and Data Settings

- `PDF_DIR`: folder where users put PDFs. Subfolders are scanned recursively.
- `DATA_DIR`: base folder for runtime data.
- `QDRANT_PATH`: local Qdrant vector storage path.
- `SAVED_PROMPTS_PATH`: JSON file where edited prompts are saved.
- `LANGUAGE_CONFIG_PATH`: JSON file with supported languages, prompts, placeholders, and detection markers.

### Ollama Settings

- `OLLAMA_BASE_URL`: Ollama API address. Default is local Ollama.
- `OLLAMA_CHAT_MODEL`: model used to generate answers.
- `OLLAMA_EMBED_MODEL`: model used to create embeddings for search.

The embedding model should stay the same between indexing and asking. If you change it, rebuild the index.

### Chunking Settings

- `CHUNK_SIZE`: approximate text length of each searchable PDF chunk.
- `CHUNK_OVERLAP`: amount of repeated text between neighboring chunks.

Larger chunks provide more context but can reduce search precision. Smaller chunks can be more precise but may miss surrounding context.

### Retrieval Settings

- `RETRIEVAL_CANDIDATES`: how many vector matches are fetched before filtering.
- `MAX_SOURCES`: maximum number of final sources sent to the model.
- `MIN_SOURCES`: minimum number of final sources kept when matches exist.
- `SOURCE_RELATIVE_SCORE`: keeps sources close to the best score. `0.85` means “keep sources with at least 85% of the best score.”
- `VECTOR_SCORE_WEIGHT`: weight of semantic vector similarity in the hybrid score.
- `KEYWORD_SCORE_WEIGHT`: weight of exact keyword overlap in the hybrid score.

For exact technical terms, increase keyword weight slightly. For broader natural-language questions, keep vector weight higher.

After changing chunking, embedding, or retrieval settings, use **Reset and index PDFs**.

## Release Zip

GitHub Actions builds release zips with:

```text
.github/workflows/release.yml
```

The separate test release package workflow can build the same kind of zip for a branch or pull request without publishing a GitHub Release:

```text
.github/workflows/test-release.yml
```

To test zip creation before a release, run **Build release zip** manually from the GitHub Actions tab. Manual runs upload the zip as a workflow artifact and do not create a GitHub Release.

To create a tagged release:

```powershell
# Update VERSION first, for example to 1.0.0.
git tag v1.0.0
git push origin v1.0.0
```

The tag must match the value in `VERSION` with a `v` prefix. For example, `VERSION` value `1.0.0` must be released with tag `v1.0.0`. Manual test packages also use `VERSION` in the artifact name, for example `local-pdf-assistant-1.0.0-test-123.zip`.

The workflow publishes a GitHub Release asset named like:

```text
local-pdf-assistant-v1.0.0.zip
```

The zip excludes `.venv`, `data`, caches, and user PDFs. It includes an empty `docs` folder with a short note for end users.

## CI

GitHub Actions also runs a branch and pull request check from:

```text
.github/workflows/ci.yml
```

The CI workflow installs dependencies, compiles the Python files, and imports the FastAPI app. It does not require Ollama to be running and does not index PDFs.

## Troubleshooting

If `Install.ps1` says Ollama is not installed, install Ollama and run `Install.ps1` again.

The installer checks whether Ollama responds at:

```text
http://127.0.0.1:11434
```

If it does not respond, open Ollama manually or run:

```powershell
ollama serve
```

If Windows asks whether Ollama can access the network, allow access on private networks. Then run `Install.ps1` again.

If another computer needs to access Ollama, expose Ollama to the network before running the installer again:

```powershell
$env:OLLAMA_HOST = "0.0.0.0:11434"
ollama serve
```

If model download fails, run:

```powershell
ollama pull llama3.2
ollama pull embeddinggemma
```

## License

This project is released under the MIT License. See `LICENSE`.
