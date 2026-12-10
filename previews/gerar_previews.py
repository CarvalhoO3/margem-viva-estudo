r"""Gera as prévias do estudo de caso da Margem Viva (Playwright).

Abre previews/composicao.html num navegador de verdade, em três formatos, e salva:
  - linkedin-imagem.png  1080 x 1350  imagem do post (fica fora do git pelo .gitignore)
  - og.png               1200 x 630   prévia de link (og:image no <head> de index.html)
  - img/capa.webp        1280 x 640   topo do README (fotografada em 2x e salva em webp)

A composição usa só os prints que já estão em img/ (app rodando no meu computador,
emulador do Firebase, dados de exemplo) e só números que já estão na página.

Uso (na pasta do projeto): ..\.venv\Scripts\python.exe previews\gerar_previews.py
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
FORMATOS = {
    "post": ((1080, 1350), 1, RAIZ / "linkedin-imagem.png"),
    "og": ((1200, 630), 1, RAIZ / "og.png"),
    "readme": ((1280, 640), 2, RAIZ / "img" / "capa.webp"),
}


class Silencioso(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), partial(Silencioso, directory=str(RAIZ)))
    Thread(target=servidor.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{servidor.server_address[1]}"
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        for formato, ((w, h), escala, destino) in FORMATOS.items():
            pagina = navegador.new_page(viewport={"width": w, "height": h}, device_scale_factor=escala)
            pagina.goto(f"{base}/previews/composicao.html?f={formato}", wait_until="networkidle")
            pagina.evaluate("document.fonts.ready")
            pagina.wait_for_timeout(300)
            png = pagina.screenshot()
            pagina.close()
            if destino.suffix == ".webp":
                Image.open(BytesIO(png)).save(destino, quality=88, method=6)
            else:
                Image.open(BytesIO(png)).save(destino, optimize=True)
            print("ok:", destino.relative_to(RAIZ), f"{w * escala}x{h * escala}")
        navegador.close()
    servidor.shutdown()


if __name__ == "__main__":
    main()
