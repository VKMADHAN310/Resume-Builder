#!/bin/bash
# Auto-adjust and render CV, then copy to Windows Downloads folder
# Generates TWO PDFs:
#   - Standard name (Madhan_Vemana_Karunakar_CV.pdf) -> Downloads
#   - Custom name (from # pdf_name:) -> Downloads/Resumes

if [ -z "$1" ]; then
    echo "Usage: ./render_cv.sh <yaml_file>"
    exit 1
fi

YAML_FILE="$1"
DOWNLOADS_DIR="/mnt/c/Users/vkmad/Downloads"
RESUMES_DIR="/mnt/c/Users/vkmad/Downloads/Resumes"

# Ensure Resumes directory exists
mkdir -p "$RESUMES_DIR"

# First, auto-adjust to fit on 1 page
echo "🔧 Auto-adjusting $YAML_FILE to fit on 1 page..."
python3 auto_adjust_cv.py "$YAML_FILE"

if [ $? -ne 0 ]; then
    echo "⚠️  Auto-adjust had issues, rendering anyway..."
fi

# Render the CV
echo ""
echo "📄 Final render..."
rendercv render "$YAML_FILE"

if [ $? -ne 0 ]; then
    echo "❌ Render failed!"
    exit 1
fi

# Extract CV name from YAML (used by RenderCV for output naming)
CV_NAME=$(grep -m1 "^  name:" "$YAML_FILE" | sed 's/.*name:\s*//' | tr ' ' '_')
PDF_SOURCE="${CV_NAME}_CV.pdf"

# Standard name (always the same)
STANDARD_PDF="Madhan_Vemana_Karunakar_CV.pdf"

# Check for custom pdf_name comment
CUSTOM_NAME=$(grep "^# pdf_name:" "$YAML_FILE" | sed 's/# pdf_name:\s*//' | tr -d ' ')

echo ""
echo "📁 Copying files..."

# Copy with standard name to Downloads
cp "rendercv_output/$PDF_SOURCE" "$DOWNLOADS_DIR/$STANDARD_PDF" 2>/dev/null && echo "  ✓ $DOWNLOADS_DIR/$STANDARD_PDF"

# Copy with custom name to Resumes folder if specified
if [ -n "$CUSTOM_NAME" ]; then
    CUSTOM_PDF="${CUSTOM_NAME}.pdf"
    cp "rendercv_output/$PDF_SOURCE" "$RESUMES_DIR/$CUSTOM_PDF" 2>/dev/null && echo "  ✓ $RESUMES_DIR/$CUSTOM_PDF"
fi

# Show page count
PAGES=$(pdfinfo "rendercv_output/$PDF_SOURCE" 2>/dev/null | grep "Pages:" | awk '{print $2}')
echo ""
echo "✅ Done! Pages: $PAGES"
