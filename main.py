"""
Orquestra o pipeline completo: OCR/HTR -> etapa 1 (extracao) -> etapa 2 (cronologia).

Uso:
  python main.py --images foto1.jpg foto2.jpg --engine ocr
  python main.py --images manuscrito.jpg --engine htr --htr-mode auto
  python main.py --images foto1.jpg --engine ocr --cronologias existentes.json --out resultado.json

Todas as chamadas de LLM passam pelo ec2-llama-proxy ja validado (mesma
infraestrutura de fila/WFQ testada nos outros servicos, so prompts novos).
"""
import argparse
import json
import sys

from ocr_htr_client import extract_raw_text
from etapa1_extracao import extrair_dados
from etapa2_cronologia import montar_cronologia


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--images", nargs="+", required=True, help="Caminhos das imagens a analisar")
    parser.add_argument("--engine", choices=["ocr", "htr"], required=True, help="Motor de transcricao a usar")
    parser.add_argument("--htr-mode", default="auto", help="Modo do HTR quando --engine htr (default: auto)")
    parser.add_argument("--cronologias", help="JSON com cronologias existentes: [{id, titulo, resumo}, ...]")
    parser.add_argument("--out", help="Arquivo de saida (default: stdout)")
    args = parser.parse_args()

    cronologias_existentes = None
    if args.cronologias:
        with open(args.cronologias, encoding="utf-8") as f:
            cronologias_existentes = json.load(f)

    extracoes = []
    for image_path in args.images:
        print(f"[1/3] Transcrevendo {image_path} ({args.engine})...", file=sys.stderr)
        texto_bruto = extract_raw_text(image_path, engine=args.engine, htr_mode=args.htr_mode)

        print(f"[2/3] Etapa 1 (extracao) para {image_path}...", file=sys.stderr)
        extracao = extrair_dados(texto_bruto)
        extracao["_imagem"] = image_path
        extracao["_texto_bruto"] = texto_bruto
        extracoes.append(extracao)

    print("[3/3] Etapa 2 (cronologia)...", file=sys.stderr)
    cronologia = montar_cronologia(extracoes, cronologias_existentes=cronologias_existentes)

    resultado = {"extracoes": extracoes, "cronologia": cronologia}
    saida = json.dumps(resultado, ensure_ascii=False, indent=2)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(saida)
        print(f"Resultado salvo em {args.out}", file=sys.stderr)
    else:
        print(saida)


if __name__ == "__main__":
    main()
