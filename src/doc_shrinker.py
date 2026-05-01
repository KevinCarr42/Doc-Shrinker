import io
from pathlib import Path
from docx import Document
from PIL import Image


def compress_docx_images(file_path, quality=80, max_width=1000):
    p = Path(file_path)
    doc = Document(p)
    
    for part in doc.part.package.parts:
        if "media" in part.partname and any(ext in part.partname for ext in [".jpg", ".png", ".jpeg"]):
            img = Image.open(io.BytesIO(part.blob))
            
            if img.width > max_width:
                height = int((max_width / img.width) * img.height)
                img = img.resize((max_width, height), Image.Resampling.LANCZOS)
            
            output = io.BytesIO()
            img.convert("RGB").save(output, format="JPEG", quality=quality, optimize=True)
            
            part._blob = output.getvalue()
    
    output_path = p.with_stem(f"{p.stem}_compressed")
    doc.save(output_path)
    return output_path


if __name__ == '__main__':
    root = Path("../data/example_large_docs/")
    filename = "RES2025-063 MAR French.docx"
    file_path = root / filename
    compress_docx_images(file_path)
