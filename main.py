from fastapi import FastAPI, UploadFile, File, Form, HTTPException, status, Query
from typing import List, Optional
from uuid import uuid4
from datetime import date, datetime
import os
import shutil

app = FastAPI(title="Mini Resume Management API")

# In-memory storage
candidates = []

# Create uploads folder if not exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# -------------------------
# Health Check
# -------------------------
@app.get("/health", status_code=status.HTTP_200_OK)
def health():
    return {"status": "healthy"}


# -------------------------
# Upload Resume
# -------------------------
@app.post("/candidates", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    full_name: str = Form(...),
    dob: date = Form(...),
    contact_number: str = Form(...),
    contact_address: str = Form(...),
    education_qualification: str = Form(...),
    graduation_year: int = Form(...),
    years_of_experience: float = Form(...),
    skill_set: str = Form(...),  # comma-separated
    resume: UploadFile = File(...)
):

    # Validate file type
    allowed_extensions = [".pdf", ".doc", ".docx"]
    file_ext = os.path.splitext(resume.filename)[1].lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF, DOC, DOCX files allowed"
        )

    # Save file
    candidate_id = str(uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{candidate_id}{file_ext}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)

    candidate_data = {
        "id": candidate_id,
        "full_name": full_name,
        "dob": dob,
        "contact_number": contact_number,
        "contact_address": contact_address,
        "education_qualification": education_qualification,
        "graduation_year": graduation_year,
        "years_of_experience": years_of_experience,
        "skill_set": [skill.strip() for skill in skill_set.split(",")],
        "resume_file": file_path,
        "created_at": datetime.utcnow()
    }

    candidates.append(candidate_data)

    return {
        "message": "Candidate uploaded successfully",
        "id": candidate_id
    }


# -------------------------
# List Candidates (Filters)
# -------------------------
@app.get("/candidates")
def list_candidates(
    skill: Optional[str] = Query(None),
    experience: Optional[float] = Query(None),
    graduation_year: Optional[int] = Query(None)
):

    results = candidates

    if skill:
        results = [
            c for c in results
            if skill.lower() in [s.lower() for s in c["skill_set"]]
        ]

    if experience is not None:
        results = [
            c for c in results
            if c["years_of_experience"] >= experience
        ]

    if graduation_year:
        results = [
            c for c in results
            if c["graduation_year"] == graduation_year
        ]

    return results


# -------------------------
# Get Candidate by ID
# -------------------------
@app.get("/candidates/{candidate_id}")
def get_candidate(candidate_id: str):
    for candidate in candidates:
        if candidate["id"] == candidate_id:
            return candidate

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Candidate not found"
    )


# -------------------------
# Delete Candidate
# -------------------------
@app.delete("/candidates/{candidate_id}", status_code=status.HTTP_200_OK)
def delete_candidate(candidate_id: str):
    for index, candidate in enumerate(candidates):
        if candidate["id"] == candidate_id:

            # Delete file
            if os.path.exists(candidate["resume_file"]):
                os.remove(candidate["resume_file"])

            candidates.pop(index)

            return {"message": "Candidate deleted successfully"}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Candidate not found"
    )
