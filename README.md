# doc_shrinker

Shrinks `.docx` files by re-encoding embedded images. Useful for getting documents under size limits (e.g. translation tooling that caps at 10 MB).

## Setup

Requires Python 3.14+. Using [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

Or with pip:

```bash
pip install pillow python-docx
```

## Usage

```python
from doc_shrinker import compress_docx_images

compress_docx_images("report.docx")  # one-shot, default settings
compress_docx_images("report.docx", target_bytes=10 * 1024 * 1024)  # adaptive, targets <= 10 MB
```

Output is written next to the input as `<name>_compressed.docx`.

## Parameters

| Parameter            | Default  | What it does                                                                                                  |
|----------------------|----------|---------------------------------------------------------------------------------------------------------------|
| `quality`            | `80`     | JPEG quality (1–95). Higher = better visual fidelity, larger file.                                            |
| `max_width`          | `1000`   | Resize images wider than this down to this width (px).                                                        |
| `target_bytes`       | `None`   | If set, retries with progressively more aggressive settings until the output fits. `None` runs a single pass. |
| `min_compress_width` | `800`    | Don't touch images already this width or narrower. Protects icons/small charts from JPEG artifacts.           |
| `min_byte_size`      | `50_000` | Don't touch images already smaller than this many bytes (default 50 KB).                                      |

## How it picks a format

For each image (PNG, JPG, TIFF):

- **Line art / chart / few colors** → kept as PNG with palette quantization. Crisp lines, no JPEG ringing.
- **Photo / scan / many colors** → re-encoded as JPEG.
- **Has transparency** → composited onto white before JPEG (avoids black halos).
- **Cropped via `<a:srcRect>`** → kept large enough that the visible region renders at 1:1 with its display size (no upscale blur).
- After re-encoding, the part filename is renamed to match the actual content (e.g. `image13.tiff` → `image13.jpg`) so Word's "Save as Picture" and downstream tools behave correctly.

## Quality expectations

- **Default settings (`quality=80`, `max_width=1000`)**: visually indistinguishable for most charts and screenshots viewed at typical document zoom. Photos look fine. Tiny text in dense figures may soften slightly.
- **With `target_bytes` set**: the script climbs an aggression ladder — it first tries your settings, then `quality=75`, then forces JPEG everywhere even on charts (visible artifacts on text-heavy figures), then progressively lowers quality and `max_width` (down to 45/700). If your target is achievable at the first one or two rungs, quality stays good. If it has to go to the bottom rungs, expect noticeable compression artifacts.
- **Heavily cropped images** (a small region of a much larger figure) won't shrink as much — the script preserves the source resolution they need to render their visible region sharply.
