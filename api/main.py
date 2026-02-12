from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from PIL import Image
import io
import time
import uvicorn
import logging
import base64

# Import our modules
from api.forensics import perform_ela, analyze_noise
from api.context import ContextAnalyzer
from api.ml_detect import detector

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TruthLensAPI")

app = FastAPI(title="TruthLens API", description="Context-Aware AI Forensics")

# CORS (important for frontend development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Analyzers
context_engine = ContextAnalyzer()

# Serve Static Files (Frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("static/index.html", "r") as f:
        return f.read()

@app.get("/login", response_class=HTMLResponse)
async def login_page():
    with open("static/login.html", "r") as f:
        return f.read()

@app.get("/register", response_class=HTMLResponse)
async def register_page():
    with open("static/register.html", "r") as f:
        return f.read()

@app.post("/analyze")
async def analyze_media(
    file: UploadFile = File(...),
    platform: str = Form(...),
    caption: str = Form(None)
):
    try:
        start_time = time.time()
        logger.info(f"Analyzing file: {file.filename} for platform: {platform}")

        # 1. Load Image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        
        # 2. RUN PIPELINE
        # A. ML Detection
        ml_prob = detector.predict(image)
        
        # B. Forensics
        ela_img = perform_ela(image) 
        
        # Convert ELA image to Base64 for frontend display
        buffered = io.BytesIO()
        ela_img.save(buffered, format="JPEG")
        ela_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
        
        noise_score = analyze_noise(image)
        
        # heuristic: if noise is very low (smooth), it might be AI
        forensic_flag = "Clean"
        if noise_score < 10.0: 
            forensic_flag = "Unusually Smooth (Potential AI)"
            ml_prob += 0.1 # Boost suspiciousness
        
        # C. Context
        context_result = context_engine.analyze_intent(caption, platform)
        intent_score = context_result.get("intent_risk", 0)

        # 3. DECISION FUSION LOGIC
        # Formula: Verdict = (ML_Prob * 0.5) + (Intent * 0.3) + (Forensics * 0.2)
        # Note: If intent is VERY malicious, we might override logic.
        
        risk_score = (ml_prob * 0.5) + (intent_score * 0.3) 
        if forensic_flag != "Clean":
            risk_score += 0.2
            
        # Decision Tiers
        verdict = "SAFE"
        verdict_icon = "shield-halved"
        verdict_color = "green"
        
        if risk_score > 0.8:
            verdict = "BLOCK"
            verdict_icon = "ban"
            verdict_color = "red"
        elif risk_score > 0.5:
            verdict = "REVIEW"
            verdict_icon = "triangle-exclamation"
            verdict_color = "yellow"
        elif ml_prob > 0.7:
             verdict = "LABEL_AI" # High probability AI but benign context
             verdict_icon = "robot"
             verdict_color = "blue"

        # 4. Formulate Response
        response = {
            "verdict": verdict,
            "verdict_data": {
                "title": verdict.replace("_", " "),
                "desc": f"Risk Score: {risk_score:.2f} | ML Confidence: {ml_prob:.2f}",
                "icon": verdict_icon,
                "color": verdict_color,
                "score": risk_score
            },
            "signals": {
                "ml_probability": ml_prob,
                "forensics": forensic_flag,
                "noise_level": f"{noise_score:.2f}",
                "ela_image": f"data:image/jpeg;base64,{ela_base64}",
                "context_flags": context_result.get("flags", [])
            },
            "context_analysis": {
                "intent": "Malicious" if intent_score > 0.7 else "Neutral/Safe",
                "summary": f"Caption analysis suggests {('high risk' if intent_score > 0.5 else 'low risk')} intent."
            },
            "processing_time": f"{time.time() - start_time:.3f}s"
        }
        
        return JSONResponse(content=response)

    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
