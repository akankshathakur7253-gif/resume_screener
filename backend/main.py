"""
FastAPI Backend for Resume Screening Application
Provides REST API endpoints for resume processing
"""
import os
import uuid
from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from resume_parser import ResumeParser, ResumeMatchResult

app = FastAPI(
    title="Resume Screening API",
    description="AI-powered resume screening and skill matching",
    version="1.0.0"
)

# CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize parser
parser = ResumeParser()

# Pydantic Models
class SkillRequest(BaseModel):
    skills: List[str]
    job_title: Optional[str] = "Job Position"

class ScreeningResult(BaseModel):
    candidate_name: str
    matched_skills: List[str]
    unmatched_skills: List[str]
    match_percentage: float
    total_skills: int
    skill_frequency: dict
    rank: int

class ScreeningResponse(BaseModel):
    success: bool
    job_title: str
    total_candidates: int
    results: List[ScreeningResult]
    report_path: Optional[str] = None

# Ensure upload directory exists
UPLOAD_DIR = "uploads"
RESULTS_DIR = "results"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

@app.get("/")
async def root():
    return {
        "message": "Resume Screening API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "screen_resumes": "POST /screen",
            "download_report": "GET /download/{filename}"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "parser": "ready"}

@app.post("/screen", response_model=ScreeningResponse)
async def screen_resumes(
    files: List[UploadFile] = File(..., description="Upload 3 PDF resumes"),
    skills: str = Form(..., description="Comma-separated job skills (10 skills)"),
    job_title: str = Form(default="Job Position", description="Job title")
):
    """
    Upload 3 PDF resumes and provide job skills to get matching results

    - **files**: Upload exactly 3 PDF resume files
    - **skills**: Comma-separated list of required skills (e.g., "Python, React, AWS, Docker")
    - **job_title**: Optional job title for the report
    """

    # Validate file count
    if len(files) != 3:
        raise HTTPException(
            status_code=400, 
            detail=f"Exactly 3 resumes required. Received {len(files)}"
        )

    # Validate file types
    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is not a PDF. Only PDF files are allowed."
            )

    # Parse skills
    skill_list = [s.strip() for s in skills.split(',') if s.strip()]
    if len(skill_list) < 1:
        raise HTTPException(status_code=400, detail="At least one skill is required")

    # Save uploaded files
    saved_paths = []
    for file in files:
        file_id = str(uuid.uuid4())[:8]
        filename = f"{file_id}_{file.filename}"
        filepath = os.path.join(UPLOAD_DIR, filename)

        with open(filepath, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        saved_paths.append(filepath)

    try:
        # Process resumes
        results = parser.process_multiple_resumes(saved_paths, skill_list)

        # Generate report
        report_text = parser.generate_report_text(results, job_title)
        report_filename = f"screening_report_{uuid.uuid4().hex[:8]}.txt"
        report_path = os.path.join(RESULTS_DIR, report_filename)

        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_text)

        # Format response
        formatted_results = []
        for i, result in enumerate(results, 1):
            formatted_results.append(ScreeningResult(
                candidate_name=result.candidate_name,
                matched_skills=result.matched_skills,
                unmatched_skills=result.unmatched_skills,
                match_percentage=result.match_percentage,
                total_skills=result.total_skills,
                skill_frequency=result.skill_frequency,
                rank=i
            ))

        return ScreeningResponse(
            success=True,
            job_title=job_title,
            total_candidates=len(results),
            results=formatted_results,
            report_path=report_filename
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

    finally:
        # Cleanup uploaded files (optional - keep for debugging)
        for path in saved_paths:
            if os.path.exists(path):
                os.remove(path)

@app.get("/download/{filename}")
async def download_report(filename: str):
    """Download generated screening report"""
    file_path = os.path.join(RESULTS_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report not found")

    from fastapi.responses import FileResponse
    return FileResponse(
        file_path, 
        media_type="text/plain",
        filename=filename
    )

@app.get("/reports")
async def list_reports():
    """List all generated reports"""
    reports = []
    if os.path.exists(RESULTS_DIR):
        reports = [f for f in os.listdir(RESULTS_DIR) if f.endswith('.txt')]
    return {"reports": reports}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
