"""Renderização isolada do catálogo; ajuste medido exclusivamente na página 2."""
from __future__ import annotations
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MM = 96 / 25.4
LIMITE = 281.5
ALVO = 279.0
MINIMO = 270.0

def _css(s):
    return f"""
    .catalog-second .section-title {{font-size:{8.2*s:.3f}pt;margin:{1.7*s:.3f}mm 0 {.9*s:.3f}mm;padding:{.65*s:.3f}mm {1.5*s:.3f}mm}}
    .catalog-second .unit-pair td {{padding-bottom:{1*s:.3f}mm}}
    .catalog-second .catalog-unit {{padding:{1*s:.3f}mm {1.3*s:.3f}mm}}
    .catalog-second .catalog-unit h3 {{font-size:{7.5*s:.3f}pt;line-height:1.14;margin-bottom:{.55*s:.3f}mm}}
    .catalog-second .catalog-unit ul {{font-size:{7.05*s:.3f}pt;line-height:1.16}}
    .catalog-second .catalog-unit li {{margin:0 0 {.12*s:.3f}mm}}
    .catalog-second .catalog-text {{font-size:{7.6*s:.3f}pt;line-height:1.26}}
    """

def _end_mm(document):
    if len(document.pages) != 3:
        return None
    for box in document.pages[1]._page_box.descendants():
        element = getattr(box, "element", None)
        if element is not None and element.get("id") == "catalog-page2-end":
            return (box.position_y + box.height) / MM
    return None

def render(source, target, base_url):
    from weasyprint import HTML
    from weasyprint.text.fonts import FontConfiguration
    html = Path(source).read_text(encoding="utf-8")
    font_config = FontConfiguration()
    cache = {}
    low, high = 1.0, 1.5
    best, best_end, best_scale = None, 0.0, None
    scale = 1.13
    for _ in range(8):
        doc = HTML(string=html.replace("</style>", _css(scale)+"</style>", 1),
                   base_url=base_url).render(font_config=font_config, cache=cache)
        end = _end_mm(doc)
        if end is not None and end <= LIMITE:
            if end > best_end:
                best, best_end, best_scale = doc, end, scale
            if end >= ALVO - 2:
                break
            low = scale
        else:
            high = scale
        if high-low < .008:
            break
        scale = (low+high)/2
    if best is None or best_end < MINIMO:
        raise ValueError("Página 2 sem ajuste seguro de ocupação: revise a extensão curricular; nenhuma emissão efetuada.")
    best.write_pdf(target=target)
    print(f"[SIGEU CATALOG PAGE2] fim_mm={best_end:.2f} escala={best_scale:.3f} paginas={len(best.pages)}",flush=True)

def render_catalog_pdf(html, base_url):
    # Reutiliza o semáforo de PDFs existente, sem alterar o gerador global.
    from pdf_tools import _PDF_SEMAPHORE
    with tempfile.TemporaryDirectory(prefix="sigeu_catalog_") as temp:
        source=Path(temp)/"plan.html"
        target=Path(temp)/"plan.pdf"
        source.write_text(html,encoding="utf-8")
        with _PDF_SEMAPHORE:
            subprocess.run([sys.executable,str(Path(__file__).resolve()),str(source),str(target),base_url],
                           check=True,timeout=max(60,int(os.getenv("PDF_PROCESS_TIMEOUT","240"))))
        return target.read_bytes()

if __name__ == "__main__":
    render(*sys.argv[1:])
