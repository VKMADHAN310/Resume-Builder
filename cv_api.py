"""
RenderCV API Server
Accepts YAML content and returns generated PDF(s)

Usage:
    python3.10 cv_api.py
    
Endpoints:
    POST /render - Accept YAML, return PDFs
"""

import os
import subprocess
import tempfile
import shutil
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import uvicorn
import re
from datetime import datetime

app = FastAPI(
    title="RenderCV API",
    description="API to generate CVs from YAML files",
    version="1.0.0"
)

# Configuration
RENDERCV_DIR = Path(__file__).parent
OUTPUT_DIR = RENDERCV_DIR / "rendercv_output"
AUTO_ADJUST_SCRIPT = RENDERCV_DIR / "auto_adjust_cv.py"

# Download paths (Windows via WSL)
DOWNLOADS_DIR = Path("/mnt/c/Users/vkmad/Downloads")
RESUMES_DIR = Path("/mnt/c/Users/vkmad/Downloads/Resumes")


class YAMLContent(BaseModel):
    """Request body for YAML content"""
    yaml_content: str
    auto_adjust: bool = True  # Whether to auto-fit to 1 page


def extract_pdf_name(yaml_content: str) -> tuple[str, str | None]:
    """Extract cv.name and custom pdf_name from YAML content"""
    # Get cv.name
    name_match = re.search(r'^\s*name:\s*(.+)$', yaml_content, re.MULTILINE)
    cv_name = name_match.group(1).strip().strip('"').strip("'") if name_match else "CV"
    cv_name = cv_name.replace(' ', '_')
    
    # Get custom pdf_name from comment
    custom_match = re.search(r'^# pdf_name:\s*(.+)$', yaml_content, re.MULTILINE)
    custom_name = custom_match.group(1).strip() if custom_match else None
    
    return cv_name, custom_name


def run_rendercv(yaml_path: Path, auto_adjust: bool = True) -> Path:
    """Run rendercv on the YAML file and return PDF path"""
    
    # Auto-adjust if requested
    if auto_adjust and AUTO_ADJUST_SCRIPT.exists():
        result = subprocess.run(
            ["python3", str(AUTO_ADJUST_SCRIPT), str(yaml_path)],
            capture_output=True,
            text=True,
            cwd=str(RENDERCV_DIR)
        )
        if result.returncode != 0:
            print(f"Auto-adjust warning: {result.stderr}")
    
    # Run rendercv
    result = subprocess.run(
        ["rendercv", "render", str(yaml_path)],
        capture_output=True,
        text=True,
        cwd=str(RENDERCV_DIR)
    )
    
    if result.returncode != 0:
        # Check for YAML errors in stdout (RenderCV prints them there)
        if "YAML error" in result.stdout:
            # Extract relevant error message if possible
            error_msg = result.stdout
            if "mapping values are not allowed here" in result.stdout:
                 error_msg = "Invalid YAML format: Mapping values are not allowed here (check for unquoted colons in strings)"
            
            raise HTTPException(
                status_code=400,
                detail=f"RenderCV YAML Error: {error_msg}"
            )
        
        # Check for Data Model errors (validation errors)
        if "There are some errors in the data model!" in result.stdout:
             raise HTTPException(
                status_code=400,
                detail=f"RenderCV Validation Error: {result.stdout}"
            )
            
        raise HTTPException(
            status_code=500,
            detail=f"RenderCV failed.\nStdout: {result.stdout}\nStderr: {result.stderr}"
        )
    
    return OUTPUT_DIR


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "service": "RenderCV API"}


@app.post("/render")
async def render_cv(data: YAMLContent):
    """
    Render a CV from YAML content.
    
    Saves:
    - Standard PDF (Madhan_Vemana_Karunakar_CV.pdf) to Downloads
    - Custom PDF (from # pdf_name:) to Downloads/Resumes
    """
    yaml_content = data.yaml_content
    
    # Validate YAML has required fields
    if "cv:" not in yaml_content or "name:" not in yaml_content:
        raise HTTPException(
            status_code=400,
            detail="Invalid YAML: must contain 'cv:' and 'name:' fields"
        )
    
    # Extract names
    cv_name, custom_name = extract_pdf_name(yaml_content)
    
    # Create temp file for YAML
    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.yaml',
        dir=str(RENDERCV_DIR),
        delete=False
    ) as f:
        f.write(yaml_content)
        yaml_path = Path(f.name)
    
    try:
        # Delete old resume file if it exists (separate from the rendered CV)
        old_resume = DOWNLOADS_DIR / "Madhan Vemana Karunakar Resume.pdf"
        if old_resume.exists():
            try:
                old_resume.unlink()
                print(f"🗑️  Deleted old resume: {old_resume}")
            except Exception as e:
                print(f"⚠️  Could not delete old resume: {e}")
        
        # Run rendercv
        run_rendercv(yaml_path, auto_adjust=data.auto_adjust)
        
        # Find generated PDF - use the most recently modified PDF in the output directory
        # This is more robust than predicting the name via regex
        pdf_files = list(OUTPUT_DIR.glob("*.pdf"))
        if not pdf_files:
             raise HTTPException(
                status_code=500,
                detail=f"No PDF generated in {OUTPUT_DIR}"
            )
            
        source_pdf = max(pdf_files, key=os.path.getmtime)
        print(f"Found latest PDF: {source_pdf.name}")
        
        # Ensure directories exist
        DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
        RESUMES_DIR.mkdir(parents=True, exist_ok=True)
        
        def safe_copy(src: Path, dst: Path):
            """Copy file, removing existing file first to avoid permission errors"""
            try:
                dst.unlink(missing_ok=True)
            except Exception:
                pass
            shutil.copy(src, dst)
        
        # Standard name -> Downloads
        standard_pdf = "Madhan_Vemana_Karunakar_CV.pdf"
        errors = []
        
        try:
            safe_copy(source_pdf, DOWNLOADS_DIR / standard_pdf)
        except PermissionError:
            error_msg = f"Could not save to Downloads (file may be open): {standard_pdf}"
            print(f"⚠️  {error_msg}")
            errors.append(error_msg)
        
        response = {
            "success": True,
            "files": {
                "standard": str(DOWNLOADS_DIR / standard_pdf)
            },
            "errors": errors
        }
        
        # Custom name -> Downloads/Resumes
        if custom_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            custom_pdf = f"{custom_name}_{timestamp}.pdf"
            try:
                safe_copy(source_pdf, RESUMES_DIR / custom_pdf)
                response["files"]["custom"] = str(RESUMES_DIR / custom_pdf)
            except PermissionError:
                error_msg = f"Could not save to Resumes (file may be open): {custom_pdf}"
                print(f"⚠️  {error_msg}")
                errors.append(error_msg)
        
        # Update success status if there were errors
        if errors:
            response["success"] = False
            response["partial"] = True  # Indicates CV was generated but some saves failed
        
        return response
        
    finally:
        # Clean up temp file
        yaml_path.unlink(missing_ok=True)


@app.post("/render/upload")
async def render_cv_upload(file: UploadFile = File(...), auto_adjust: bool = True):
    """
    Render a CV from uploaded YAML file.
    """
    content = await file.read()
    yaml_content = content.decode('utf-8')
    
    return await render_cv(YAMLContent(yaml_content=yaml_content, auto_adjust=auto_adjust))


@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download a generated PDF from rendercv_output"""
    file_path = OUTPUT_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/pdf"
    )


if __name__ == "__main__":
    print("🚀 Starting RenderCV API Server...")
    print("📍 API docs: http://localhost:8000/docs")
    print(f"📁 Standard PDF: {DOWNLOADS_DIR}")
    print(f"📁 Custom PDF:   {RESUMES_DIR}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
