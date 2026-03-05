# backend/main.py
import requests
import base64
from model_loader import detector, highlight_bullying_words  # IMPORT BOTH
from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import re
from typing import List, Optional
import json

app = FastAPI(title="Bullying Detection API")

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class CommentRequest(BaseModel):
    text: str

class BatchCommentRequest(BaseModel):
    comments: List[str]

class ImageCommentRequest(BaseModel):
    screenshot_data: str  # Base64 image data

# ============= OCR FUNCTION =============
def extract_text_from_screenshot(image_bytes):
    """Extract text from screenshot using free online OCR"""
    # Convert image to base64
    img_str = base64.b64encode(image_bytes).decode()
    
    # Use free OCR API
    url = "https://api.ocr.space/parse/image"
    payload = {
        'apikey': 'K81917726588957',
        'base64Image': f'data:image/png;base64,{img_str}',
        'language': 'eng',
        'isOverlayRequired': False
    }
    
    response = requests.post(url, data=payload)
    result = response.json()
    
    if result.get('IsErroredOnProcessing', True):
        return []
    
    # Get text and split into lines
    if result.get('ParsedResults'):
        text = result['ParsedResults'][0]['ParsedText']
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return lines
    
    return []

# ============= UTILITY FUNCTION =============
def is_likely_false_positive(text):
    text_lower = text.lower()
    
    # Safe patterns (dates, years, timestamps)
    safe_patterns = [
        r'\b(20\d{2})\b',          # Years like 2025
        r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\b',  # Months
        r'\b\d{1,2}:\d{2}\b',      # Timestamps like 2:03
        r'\b(anyone|any one|any1)\b.*\?',  # "Anyone 2025?"
        r'^[❤😂🎉⚡🌧️🍟💀🙏]+$',  # Emoji-only
        r'\b(sexy|hot|bold.*scene|lot of scenes)\b',
    ]
    
    for pattern in safe_patterns:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return True
    return False

# ============= ORIGINAL ENDPOINTS =============
@app.get("/")
def home():
    return {"message": "Bullying Detection API is running!"}

@app.post("/predict")
def predict(comment: CommentRequest):
    """Analyze if comment is bullying - ORIGINAL ENDPOINT"""
    try:
        result = detector.predict(comment.text)
        
        # Get highlighted words if bullying detected
        highlighted_words = []
        explanations = []
        
        if result["is_bullying"]:
            # Call highlighting function
            highlighted_words, explanations = highlight_bullying_words(comment.text)
        
        return {
            "success": True,
            "result": {
                "text": comment.text,
                "is_bullying": result["is_bullying"],
                "confidence": result["confidence"],
                "label": result["label"],
                "language": result["language"],
                # Add highlighted data
                "highlighted_words": highlighted_words,
                "explanations": explanations
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# ============= NEW: SCREENSHOT ENDPOINT =============
@app.post("/predict_screenshot")
async def predict_screenshot(file: UploadFile = File(...)):
    """Analyze comments from screenshot image"""
    try:
        # Read image file
        image_bytes = await file.read()
        
        # Extract text using OCR
        extracted_lines = extract_text_from_screenshot(image_bytes)
        
        if not extracted_lines:
            return {
                "success": False,
                "error": "No text could be extracted from the image"
            }
        
        # Process each extracted line
        results = []
        for text in extracted_lines:
            if len(text.strip()) < 3:  # Skip very short lines
                continue
                
            # Check for false positives
            if is_likely_false_positive(text):
                result_item = {
                    "text": text,
                    "is_bullying": False,
                    "confidence": 0.0,
                    "label": "safe (filtered)",
                    "language": "en",
                    "highlighted_words": [],
                    "explanations": []
                }
            else:
                # Use detector
                detector_result = detector.predict(text)
                
                # 🔥 FIXED: Use LOWER threshold for screenshots (50% instead of 85%)
                is_bullying_strict = detector_result["is_bullying"] and detector_result["confidence"] > 0.50
                
                highlighted_words = []
                explanations = []
                
                if is_bullying_strict:
                    highlighted_words, explanations = highlight_bullying_words(text)
                
                result_item = {
                    "text": text,
                    "is_bullying": is_bullying_strict,
                    "confidence": detector_result["confidence"],
                    "label": detector_result["label"],
                    "language": detector_result["language"],
                    "highlighted_words": highlighted_words,
                    "explanations": explanations
                }
            
            results.append(result_item)
        
        # Calculate summary
        bullying_count = sum(1 for r in results if r["is_bullying"])
        total = len(results)
        
        return {
            "success": True,
            "summary": {
                "total_comments": total,
                "bullying_count": bullying_count,
                "non_bullying_count": total - bullying_count,
                "bullying_percentage": round((bullying_count / total * 100), 2) if total > 0 else 0
            },
            "results": results,
            "extracted_count": len(extracted_lines)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# ============= BATCH PROCESSING =============
@app.post("/predict_batch")
def predict_batch(request: BatchCommentRequest):
    """Analyze multiple comments at once"""
    try:
        results = []
        bullying_count = 0
        
        for comment_text in request.comments:
            # Check for false positives
            if is_likely_false_positive(comment_text):
                result_item = {
                    "text": comment_text,
                    "is_bullying": False,
                    "confidence": 0.0,
                    "label": "safe (filtered)",
                    "language": "en",
                    "highlighted_words": [],
                    "explanations": []
                }
            else:
                # Use detector
                detector_result = detector.predict(comment_text)
                
                # Apply stricter rule for batch (85% confidence)
                is_bullying_strict = detector_result["is_bullying"] and detector_result["confidence"] > 0.85
                
                highlighted_words = []
                explanations = []
                
                if is_bullying_strict:
                    highlighted_words, explanations = highlight_bullying_words(comment_text)
                    bullying_count += 1
                
                result_item = {
                    "text": comment_text,
                    "is_bullying": is_bullying_strict,
                    "confidence": detector_result["confidence"],
                    "label": detector_result["label"],
                    "language": detector_result["language"],
                    "highlighted_words": highlighted_words,
                    "explanations": explanations
                }
            
            results.append(result_item)
        
        total = len(results)
        
        return {
            "success": True,
            "summary": {
                "total_comments": total,
                "bullying_count": bullying_count,
                "non_bullying_count": total - bullying_count,
                "bullying_percentage": round((bullying_count / total * 100), 2) if total > 0 else 0
            },
            "results": results
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# ============= YOUTUBE ENDPOINT =============
@app.post("/predict_youtube")
def predict_youtube(comment: CommentRequest):
    """Analyze if comment is bullying - STRICTER for YouTube"""
    
    # Step 1: Check for false positives FIRST
    if is_likely_false_positive(comment.text):
        return {
            "success": True,
            "result": {
                "text": comment.text,
                "is_bullying": False,
                "confidence": 0.0,
                "label": "safe (filtered)",
                "language": "en",
                "highlighted_words": [],
                "explanations": [],
                "original_was_bullying": False
            }
        }
    
    try:
        result = detector.predict(comment.text)
        
        # STRICTER threshold for YouTube comments
        original_is_bullying = result["is_bullying"]
        original_confidence = result["confidence"]
        
        # Apply stricter rule: 85% confidence
        is_bullying_strict = result["is_bullying"] and result["confidence"] > 0.85
        
        highlighted_words = []
        explanations = []
        
        if is_bullying_strict:
            # Call highlighting function
            highlighted_words, explanations = highlight_bullying_words(comment.text)
        
        return {
            "success": True,
            "result": {
                "text": comment.text,
                "is_bullying": is_bullying_strict,
                "confidence": result["confidence"],
                "label": result["label"],
                "language": result["language"],
                "highlighted_words": highlighted_words,
                "explanations": explanations,
                "original_was_bullying": original_is_bullying
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": detector.model is not None}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)