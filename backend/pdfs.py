"""Minimal multi-page PDF writer (no extra deps)."""

from __future__ import annotations


def write_pdf(path, title: str, pages: list[str]) -> None:
    objs = ["%PDF-1.4\n"]
    body = []

    def add(obj: str) -> int:
        body.append(obj)
        return len(body)

    font = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    page_ids = []
    content_ids = []
    for text in pages:
        safe = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        lines = []
        y = 720
        for para in safe.split("\n"):
            lines.append(f"BT /F1 12 Tf 50 {y} Td ({para[:110]}) Tj ET")
            y -= 18
        stream = "\n".join(lines).encode("latin-1", "replace")
        content = add(f"<< /Length {len(stream)} >>\nstream\n{stream.decode('latin-1')}\nendstream")
        content_ids.append(content)
        page = add(None)  # placeholder
        page_ids.append(page)

    pages_obj = add(None)
    catalog = add(f"<< /Type /Catalog /Pages {pages_obj} 0 R >>")

    # fill pages
    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    filled = {pages_obj: f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>"}
    for pid, cid in zip(page_ids, content_ids, strict=True):
        filled[pid] = (
            f"<< /Type /Page /Parent {pages_obj} 0 R /MediaBox [0 0 612 792] "
            f"/Contents {cid} 0 R /Resources << /Font << /F1 {font} 0 R >> >> >>"
        )

    assembled = []
    for i, obj in enumerate(body, start=1):
        assembled.append(filled.get(i, obj))

    offsets = [0]
    out = ["%PDF-1.4\n"]
    pos = len(out[0])
    for i, obj in enumerate(assembled, start=1):
        rec = f"{i} 0 obj\n{obj}\nendobj\n"
        offsets.append(pos)
        out.append(rec)
        pos += len(rec)
    xref_pos = pos
    out.append(f"xref\n0 {len(assembled)+1}\n")
    out.append("0000000000 65535 f \n")
    running = len("%PDF-1.4\n")
    # recompute offsets properly
    blobs = [f"{i} 0 obj\n{obj}\nendobj\n" for i, obj in enumerate(assembled, start=1)]
    header = "%PDF-1.4\n"
    data = header.encode("latin-1")
    offs = [0]
    cur = len(data)
    encoded = []
    for blob in blobs:
        offs.append(cur)
        b = blob.encode("latin-1")
        encoded.append(b)
        cur += len(b)
    xref = f"xref\n0 {len(blobs)+1}\n0000000000 65535 f \n"
    xref += "".join(f"{o:010d} 00000 n \n" for o in offs[1:])
    trailer = f"trailer << /Size {len(blobs)+1} /Root {catalog} 0 R >>\nstartxref\n{cur}\n%%EOF\n"
    path.write_bytes(data + b"".join(encoded) + xref.encode("latin-1") + trailer.encode("latin-1"))
