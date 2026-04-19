import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from database.db_handler import init_db, get_all_detections, get_scan_history, get_stats, clear_all
from detection.pipeline import scan_file
from data.synthetic_generator import SAMPLES

app = FastAPI(title="SecureVault AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "frontend/static")), name="static")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "frontend/index.html"))

@app.post("/api/scan")
async def scan_uploaded_file(file: UploadFile = File(...)):
    content = await file.read()
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded text")

    filename = file.filename
    ext = filename.split(".")[-1].lower()
    file_type_map = {"py": "code", "js": "code", "ts": "code", "env": "env_file",
                     "log": "cicd_log", "json": "cloud_log", "txt": "text", "yml": "code", "yaml": "code"}
    file_type = file_type_map.get(ext, "text")

    result = scan_file(filename, text, file_type)
    return JSONResponse(content=result)

@app.post("/api/scan/sample/{sample_name}")
def scan_sample(sample_name: str):
    if sample_name not in SAMPLES:
        raise HTTPException(status_code=404, detail="Sample not found")
    file_type, gen_fn = SAMPLES[sample_name]
    content = gen_fn()
    result = scan_file(sample_name, content, file_type)
    return JSONResponse(content=result)

@app.get("/api/samples")
def list_samples():
    return list(SAMPLES.keys())

@app.get("/api/detections")
def detections():
    return get_all_detections()

@app.get("/api/history")
def history():
    return get_scan_history()

@app.get("/api/stats")
def stats():
    return get_stats()

@app.delete("/api/clear")
def clear():
    clear_all()
    return {"message": "All data cleared"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
