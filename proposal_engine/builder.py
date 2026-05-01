"""Build rendered markdown to PDF, DOCX, or other formats."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def _has_pandoc() -> bool:
    return shutil.which("pandoc") is not None


def _has_weasyprint() -> bool:
    try:
        import weasyprint  # noqa: F401
        return True
    except ImportError:
        return False


def build_to_pdf(input_md: str | Path, output_pdf: str | Path | None = None) -> Path:
    """Convert markdown to PDF.

    Tries pandoc first, then weasyprint (HTML intermediary), then falls back
    to just copying the markdown.
    """
    input_md = Path(input_md)
    if not input_md.is_file():
        raise FileNotFoundError(f"Input file not found: {input_md}")

    if output_pdf is None:
        output_pdf = input_md.with_suffix(".pdf")
    output_pdf = Path(output_pdf)
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    if _has_pandoc():
        cmd = [
            "pandoc",
            str(input_md),
            "-o", str(output_pdf),
            "--pdf-engine=xelatex",
            "-V", "geometry:margin=1in",
            "-V", "fontsize=11pt",
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            return output_pdf
        except subprocess.CalledProcessError:
            pass  # fall through to weasyprint

    if _has_weasyprint():
        return _md_to_pdf_weasyprint(input_md, output_pdf)

    # Fallback: just return the markdown with a warning
    fallback = input_md.with_suffix(".md.backup")
    shutil.copy2(input_md, fallback)
    print(f"[warn] No PDF converter available. Markdown saved to {fallback}")
    return fallback


def _md_to_pdf_weasyprint(input_md: Path, output_pdf: Path) -> Path:
    """Convert md → HTML → PDF using weasyprint."""
    import weasyprint
    import markdown

    md_text = input_md.read_text()
    html_body = markdown.markdown(md_text, extensions=["tables", "fenced_code"])
    html_full = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 11pt;
         margin: 1in; line-height: 1.6; color: #222; }}
  h1 {{ font-size: 18pt; border-bottom: 2px solid #333; padding-bottom: 4px; }}
  h2 {{ font-size: 14pt; border-bottom: 1px solid #999; padding-bottom: 2px; }}
  h3 {{ font-size: 12pt; }}
  table {{ border-collapse: collapse; width: 100%; margin: 8px 0; }}
  th, td {{ border: 1px solid #ccc; padding: 6px 10px; text-align: left; }}
  th {{ background: #f0f0f0; }}
  code {{ background: #f4f4f4; padding: 1px 4px; border-radius: 3px; }}
</style>
</head>
<body>
{html_body}
</body>
</html>"""
    weasyprint.HTML(string=html_full).write_pdf(str(output_pdf))
    return output_pdf


def build_to_docx(input_md: str | Path, output_docx: str | Path | None = None) -> Path:
    """Convert markdown to DOCX using pandoc.

    Falls back to a simple python-docx conversion if pandoc is unavailable.
    """
    input_md = Path(input_md)
    if not input_md.is_file():
        raise FileNotFoundError(f"Input file not found: {input_md}")

    if output_docx is None:
        output_docx = input_md.with_suffix(".docx")
    output_docx = Path(output_docx)
    output_docx.parent.mkdir(parents=True, exist_ok=True)

    if _has_pandoc():
        cmd = [
            "pandoc",
            str(input_md),
            "-o", str(output_docx),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return output_docx

    # Fallback: python-docx simple conversion
    return _md_to_docx_basic(input_md, output_docx)


def _md_to_docx_basic(input_md: Path, output_docx: Path) -> Path:
    """Very basic md → docx using python-docx (no pandoc)."""
    from docx import Document

    doc = Document()
    for line in input_md.read_text().splitlines():
        stripped = line.strip()
        if not stripped:
            doc.add_paragraph("")
        elif stripped.startswith("# "):
            doc.add_heading(stripped[2:], level=1)
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:], level=2)
        elif stripped.startswith("### "):
            doc.add_heading(stripped[4:], level=3)
        else:
            doc.add_paragraph(stripped)

    doc.save(str(output_docx))
    return output_docx


def build(input_path: str | Path, output_path: str | Path) -> Path:
    """Auto-detect format from output extension and build.

    Supported: .pdf, .docx
    Falls back to copying the input if format is unsupported.
    """
    output_path = Path(output_path)
    ext = output_path.suffix.lower()

    if ext == ".pdf":
        return build_to_pdf(input_path, output_path)
    elif ext == ".docx":
        return build_to_docx(input_path, output_path)
    else:
        # Unknown format — just copy
        import shutil
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(input_path), str(output_path))
        print(f"[warn] Unknown format '{ext}'. File copied to {output_path}")
        return output_path
