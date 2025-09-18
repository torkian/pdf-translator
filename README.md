# PDF Translator

A minimal web application for translating PDF documents using the Hugging Face M2M100 model. Upload a PDF with selectable text, choose source and target languages, and download the translated PDF.

## Features

- Upload PDF files with selectable text (digital PDFs only, no OCR)
- Support for 7 languages: English, Persian (Farsi), Spanish, French, German, Arabic, and Chinese (Simplified)
- Real-time translation using Facebook's M2M100 multilingual model
- Direct PDF download with translated content
- Clean error handling for unsupported files and language pairs

## Tech Stack

**Backend:**
- FastAPI with Python
- pdfplumber for PDF text extraction
- Transformers library with M2M100 model
- ReportLab for PDF generation

**Frontend:**
- React with TypeScript
- Vite for development and building
- Tailwind CSS for styling
- Axios for API calls

## Prerequisites

- Python 3.8+
- Node.js 16+
- At least 2GB of available disk space (for the M2M100 model)

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Running the Application

### Start the Backend

From the `backend` directory:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

**Note:** On first run, the application will download the M2M100 model (~1GB), which may take several minutes depending on your internet connection.

### Start the Frontend

From the `frontend` directory:
```bash
npm run dev
```

The web application will be available at `http://localhost:5173`

## Usage

1. Open your browser and navigate to `http://localhost:5173`
2. Select a PDF file with selectable text (digital PDF, not scanned)
3. Choose the source language of the document
4. Choose the target language for translation
5. Click "Translate PDF"
6. Wait for the translation to complete (this may take several minutes for large documents)
7. The translated PDF will automatically download to your browser's default download location

## Supported Languages

- English (en)
- Persian/Farsi (fa)
- Spanish (es)
- French (fr)
- German (de)
- Arabic (ar)
- Chinese Simplified (zh)

## API Endpoints

### POST /translate

Translates a PDF from source language to target language.

**Request:**
- `file`: PDF file (multipart/form-data)
- `source_lang`: Source language code
- `target_lang`: Target language code

**Response:**
- Success: PDF file download
- Error: JSON with error message

## Limitations

- Only supports digital PDFs with selectable text (no OCR for scanned documents)
- Translation quality depends on the M2M100 model's capabilities
- No layout preservation - translated PDF uses simple text formatting
- Blocking operation - the browser waits for translation to complete
- Large documents may take several minutes to translate

## Development

### Backend Development

The FastAPI backend provides automatic API documentation at `http://localhost:8000/docs` when running in development mode.

### Frontend Development

The frontend uses Vite's hot module replacement for fast development. Any changes to React components will automatically reload in the browser.

## Troubleshooting

**Model Download Issues:**
- Ensure you have a stable internet connection
- Make sure you have at least 2GB of free disk space
- The model files are cached after the first download

**Translation Errors:**
- Verify the PDF contains selectable text (try copying text from the PDF)
- Check that the source and target languages are different
- Ensure the PDF file is not corrupted

**CORS Issues:**
- Make sure both backend (port 8000) and frontend (port 5173) are running
- Check that no other applications are using these ports