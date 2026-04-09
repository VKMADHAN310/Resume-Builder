# RenderCV Auto-Adjust & API

A toolkit for generating professional one-page CVs from YAML files using [RenderCV](https://rendercv.com/), with auto-adjustment to fit content on a single page and an optional REST API.

## Features

- 🔧 **Auto-adjust spacing** to fit CV on exactly 1 page
- 📄 **Generate two PDFs**: standard name + custom name (role/company)
- 🚀 **REST API** for programmatic CV generation
- 📁 **Customizable output paths** for Windows/WSL

## Quick Start

### 1. Install RenderCV

```bash
pip install rendercv
```

### 2. Create Your YAML File

Use the provided template or create your own:

```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/rendercv/rendercv/refs/tags/v2.3/schema.json
# pdf_name: YourRole_CompanyName

cv:
  name: Your Name
  email: your@email.com
  phone: +1 123 456 7890
  social_networks:
    - network: LinkedIn
      username: your-linkedin-username
  sections:
    summary:
      - "Your professional summary here."
    experience:
      - company: Company Name
        position: Your Role
        start_date: 2024-01
        end_date: present
        highlights:
          - "Achievement or responsibility"
    # ... more sections
```

See `SCHEMA_REFERENCE.md` for the complete schema.

### 3. Render Your CV

```bash
./render_cv.sh your_cv.yaml
```

This will:
1. Auto-adjust spacing to fit 1 page
2. Generate PDF with your name
3. Copy to configured output directories

## Configuration

### Output Paths

Edit `render_cv.sh` to change output directories:

```bash
DOWNLOADS_DIR="/mnt/c/Users/YOUR_USER/Downloads"
RESUMES_DIR="/mnt/c/Users/YOUR_USER/Downloads/Resumes"
```

### Custom PDF Name

Add this comment at the top of your YAML file:

```yaml
# pdf_name: Role_CompanyName
```

The script will save two files:
- `YourName_CV.pdf` → Downloads folder
- `Role_CompanyName.pdf` → Resumes folder

## API Usage

### Start the Server

```bash
pip install fastapi uvicorn python-multipart
python3.10 cv_api.py
```

Server runs at `http://localhost:8000`

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/render` | POST | Submit YAML content |
| `/render/upload` | POST | Upload YAML file |
| `/download/{filename}` | GET | Download generated PDF |

### Example: Submit YAML via API

```bash
# Using curl
curl -X POST http://localhost:8000/render/upload \
  -F "file=@your_cv.yaml"

# Response
{
  "success": true,
  "files": {
    "standard": "/path/to/YourName_CV.pdf",
    "custom": "/path/to/Role_CompanyName.pdf"
  }
}
```

### Configure API Output Paths

Edit `cv_api.py`:

```python
DOWNLOADS_DIR = Path("/your/downloads/path")
RESUMES_DIR = Path("/your/resumes/path")
```

## Files

| File | Description |
|------|-------------|
| `render_cv.sh` | Shell script to auto-adjust and render CV |
| `auto_adjust_cv.py` | Python script to optimize spacing for 1 page |
| `cv_api.py` | FastAPI server for programmatic CV generation |
| `SCHEMA_REFERENCE.md` | YAML schema documentation |

## Tips

- **Avoid `<` and `>`** in text - use "less than" or "greater than" instead
- **LinkedIn URL**: Set `use_urls_as_placeholders_for_connections: true` to show full URL
- **Auto-adjust** uses binary search to find optimal spacing factor
- **Backup**: Original YAML is backed up before auto-adjustment

## Requirements

- Python 3.10+
- RenderCV 2.3+
- FastAPI, Uvicorn (for API only)

## License

MIT
