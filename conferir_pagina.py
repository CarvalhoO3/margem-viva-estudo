"""Abre o estudo de caso num navegador de verdade (Playwright), confere e tira os prints.

1. Serve a pasta num servidor local e abre index.html em 1440, 390 e 360 px,
   com e sem "reduzir movimento".
2. Confere: nenhum erro no console e nenhuma rolagem horizontal da página.
3. Salva os prints em prints/<nome>/ (a pasta prints/ está no .gitignore).

Uso: ..\\.venv\\Scripts\\python.exe conferir_pagina.py depois
     (o nome da pasta é opcional; padrão "depois".)
"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent
LARGURAS = {"desktop-1440": (1440, 900), "celular-390": (390, 844), "celular-360": (360, 740)}


class Silencioso(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    nome = sys.argv[1] if len(sys.argv) > 1 else "depois"
    saida = RAIZ / "prints" / nome
    saida.mkdir(parents=True, exist_ok=True)
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), partial(Silencioso, directory=str(RAIZ)))
    Thread(target=servidor.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{servidor.server_address[1]}/index.html"
    problemas = []
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        for rotulo, (w, h) in LARGURAS.items():
            for movimento in ("no-preference", "reduce"):
                pagina = navegador.new_page(viewport={"width": w, "height": h}, reduced_motion=movimento)
                erros = []
                pagina.on("console", lambda m, e=erros: e.append(m.text) if m.type == "error" else None)
                pagina.on("pageerror", lambda ex, e=erros: e.append(str(ex)))
                pagina.goto(url, wait_until="networkidle")
                pagina.wait_for_timeout(2200)
                larg = pagina.evaluate("document.documentElement.scrollWidth")
                if larg > w:
                    problemas.append(f"{rotulo} ({movimento}): rolagem lateral, largura {larg}px")
                sufixo = "" if movimento == "no-preference" else "-reduzir-movimento"
                pagina.screenshot(path=str(saida / f"{rotulo}{sufixo}-topo.png"))
                if movimento == "no-preference":
                    # desce a página aos poucos para disparar as entradas, depois tira o print inteiro
                    altura = pagina.evaluate("document.documentElement.scrollHeight")
                    for y in range(0, altura, h // 2):
                        pagina.evaluate(f"window.scrollTo(0, {y})")
                        pagina.wait_for_timeout(120)
                    pagina.wait_for_timeout(900)
                    pagina.evaluate("window.scrollTo(0, 0)")
                    pagina.screenshot(path=str(saida / f"{rotulo}-pagina.png"), full_page=True)
                if erros:
                    problemas.append(f"{rotulo} ({movimento}): erros no console: {erros}")
                pagina.close()
        navegador.close()
    servidor.shutdown()
    print("Prints em", saida)
    if problemas:
        print("PROBLEMAS:")
        for linha in problemas:
            print(" -", linha)
        sys.exit(1)
    print("OK: sem erro no console e sem rolagem lateral em 1440, 390 e 360 px (com e sem reduzir movimento).")


if __name__ == "__main__":
    main()
