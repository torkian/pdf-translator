import os
import tempfile
from io import BytesIO
from typing import Dict, List

import pdfplumber
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Language mapping for M2M100
LANGUAGE_CODES = {
    "en": "en",
    "fa": "fa",
    "es": "es",
    "de": "de",
    "fr": "fr",
    "ar": "ar",
    "zh": "zh",
}

# Initialize model and tokenizer (lazy loading)
model = None
tokenizer = None

def load_model():
    global model, tokenizer
    if model is None:
        model_name = "facebook/m2m100_418M"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

def extract_text_from_pdf(file_path: str) -> List[str]:
    """Extract text from PDF page by page"""
    pages_text = []

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages_text.append(text.strip())
            else:
                pages_text.append("")

    return pages_text

def chunk_text(text: str, max_length: int = 600) -> List[str]:
    """Split text into chunks of approximately max_length characters"""
    if not text:
        return [""]

    chunks = []
    words = text.split()
    current_chunk = []
    current_length = 0

    for word in words:
        if current_length + len(word) + 1 > max_length and current_chunk:
            chunks.append(" ".join(current_chunk))
            current_chunk = [word]
            current_length = len(word)
        else:
            current_chunk.append(word)
            current_length += len(word) + 1

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks if chunks else [""]

def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    """Translate text using M2M100 model"""
    if not text.strip():
        return text

    load_model()

    # Get language codes
    src_code = LANGUAGE_CODES.get(source_lang)
    tgt_code = LANGUAGE_CODES.get(target_lang)

    if not src_code or not tgt_code:
        raise ValueError(f"Unsupported language codes: {source_lang} -> {target_lang}")

    # For M2M100, we need to set the target language in the tokenizer
    tokenizer.src_lang = src_code

    # Tokenize the input text
    encoded = tokenizer(text, return_tensors="pt", max_length=512, truncation=True)

    # Generate translation with target language specified
    generated_tokens = model.generate(
        **encoded,
        forced_bos_token_id=tokenizer.lang_code_to_id[tgt_code],
        max_length=512,
        num_beams=5,
        early_stopping=True
    )

    # Decode the translation
    translated = tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)[0]
    return translated

def create_pdf_with_text(pages_text: List[str]) -> bytes:
    """Create a new PDF with the translated text"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    story = []

    for i, page_text in enumerate(pages_text):
        if i > 0:
            story.append(Spacer(1, 12))

        if page_text.strip():
            # Split text into paragraphs
            paragraphs = page_text.split('\n\n')
            for para_text in paragraphs:
                if para_text.strip():
                    para = Paragraph(para_text.strip(), styles['Normal'])
                    story.append(para)
                    story.append(Spacer(1, 6))
        else:
            # Empty page
            para = Paragraph("(Empty page)", styles['Normal'])
            story.append(para)

    if not story:
        para = Paragraph("(No content)", styles['Normal'])
        story.append(para)

    doc.build(story)
    buffer.seek(0)
    return buffer.read()

@app.post("/translate")
async def translate_pdf(
    file: UploadFile = File(...),
    source_lang: str = Form(...),
    target_lang: str = Form(...),
):
    """Translate PDF from source language to target language"""
    try:
        # Validate language codes
        if source_lang not in LANGUAGE_CODES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported source language: {source_lang}. Supported: {list(LANGUAGE_CODES.keys())}"
            )

        if target_lang not in LANGUAGE_CODES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported target language: {target_lang}. Supported: {list(LANGUAGE_CODES.keys())}"
            )

        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be a PDF")

        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name

        try:
            # Extract text from PDF
            pages_text = extract_text_from_pdf(tmp_file_path)

            # Check if any text was found
            if not any(page.strip() for page in pages_text):
                raise HTTPException(
                    status_code=400,
                    detail={"error": "No selectable text found"}
                )

            # Translate each page
            translated_pages = []
            for page_text in pages_text:
                if page_text.strip():
                    # Chunk the text
                    chunks = chunk_text(page_text)
                    translated_chunks = []

                    for chunk in chunks:
                        if chunk.strip():
                            translated_chunk = translate_text(chunk, source_lang, target_lang)
                            translated_chunks.append(translated_chunk)
                        else:
                            translated_chunks.append(chunk)

                    # Rejoin chunks
                    translated_page = " ".join(translated_chunks)
                    translated_pages.append(translated_page)
                else:
                    translated_pages.append("")

            # Create new PDF with translated text
            pdf_bytes = create_pdf_with_text(translated_pages)

            # Return PDF as download
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": "attachment; filename=\"translated.pdf\""
                }
            )

        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

@app.get("/")
async def root():
    return {"message": "PDF Translation API"}