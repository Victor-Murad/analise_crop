"""
Etapa 2 -- montagem da cronologia a partir do(s) resultado(s) da etapa 1.

Reaproveita quase ao pe da letra o prompt real do site
(ChronologyService.aiAnalyzeItem, em aristoteles-core) -- mesmas chaves de
saida e mesma regra critica de relacionado_com/e_subordinado. So muda a
fonte do texto de entrada: la e' item.searchDump pre-processado; aqui e' o
resultado (ou resultados, se varios itens) da etapa 1.
"""
from typing import Optional

from llama_client import chat_json

# Prompt identico ao de ChronologyService.aiAnalyzeItem (aristoteles-core),
# so trocando a fonte dos dados de entrada -- ver docstring do modulo.
SYSTEM_PROMPT = """Você é um assistente especializado em análise de acervos arquivísticos e museológicos.
Analisa os dados de um item de acervo e cria um registro cronológico para ele.

Responde APENAS com um objeto JSON válido, sem markdown nem texto fora do JSON.
O objeto deve ter EXACTAMENTE estas chaves:
- "titulo": string — título conciso do evento cronológico (máx 120 caracteres)
- "resumo": string — descrição narrativa do evento em 2 a 4 frases
- "data_inicial": string ou null — data de início formato YYYY-MM-DD; se só ano disponível use YYYY-01-01; se desconhecida, null
- "data_final": string ou null — data de fim formato YYYY-MM-DD; null se não encontrada
- "relacionado_com": número inteiro ou null — veja regra abaixo
- "e_subordinado": boolean — veja regra abaixo

REGRA CRÍTICA para "relacionado_com" e "e_subordinado":
Use "relacionado_com" APENAS quando o item tratar EXACTAMENTE do mesmo tema central de uma cronologia existente (mesmo evento, mesma competição, mesma guerra, mesma pessoa). Ser do mesmo século ou do mesmo tipo (ex.: dois eventos históricos diferentes) NÃO é relação. Em caso de dúvida, coloque null.
"e_subordinado": true apenas se o item for um sub-evento direto da cronologia indicada (ex.: uma partida dentro de uma copa, uma batalha dentro de uma guerra do mesmo nome).

Exemplos do que NÃO é relação: "Copa do Mundo 2002" e "Guerra Fria" são temas diferentes, mesmo que ambos sejam históricos. "Copa 2002" e "Copa 2026" são eventos diferentes da mesma competição — podem ser relacionados. "Copa 2002" e "Guerra Fria" — NÃO relacionados.

Exemplo de saída:
{"titulo":"Copa do Mundo 2002","resumo":"Documentação da 17ª Copa do Mundo, realizada na Coreia do Sul e Japão em 2002.","data_inicial":"2002-05-31","data_final":"2002-06-30","relacionado_com":null,"e_subordinado":false}"""


def _formatar_extracao(idx: int, extracao: dict) -> str:
    linhas = [f"Item {idx}:"]
    if extracao.get("resumo"):
        linhas.append(f"Resumo: {extracao['resumo']}")
    locais = [l["valor"] for l in extracao.get("locais", []) if l.get("valor")]
    if locais:
        linhas.append(f"Locais: {', '.join(locais)}")
    datas = [d["valor"] for d in extracao.get("datas", []) if d.get("valor")]
    if datas:
        linhas.append(f"Datas: {', '.join(datas)}")
    nomes = [n["valor"] for n in extracao.get("nomes", []) if n.get("valor")]
    if nomes:
        linhas.append(f"Nomes: {', '.join(nomes)}")
    return "\n".join(linhas)


def montar_cronologia(extracoes: list[dict], cronologias_existentes: Optional[list[dict]] = None) -> dict:
    """
    extracoes: lista de resultados da etapa 1 (um por item/imagem analisada).
    cronologias_existentes: opcional, lista de {"id":..., "titulo":..., "resumo":...}
    para o modelo decidir relacionado_com/e_subordinado.
    """
    blocos = [_formatar_extracao(i + 1, ex) for i, ex in enumerate(extracoes)]
    user_content = "Dados do(s) item(ns) de acervo:\n" + "\n\n".join(blocos)

    if cronologias_existentes:
        user_content += (
            "\n\nCronologias já criadas nesta sessão "
            "(use 'relacionado_com' SOMENTE se o tema central for o mesmo):\n"
        )
        for i, c in enumerate(cronologias_existentes):
            resumo = (c.get("resumo") or "")[:200]
            user_content += f"{i + 1} (id={c.get('id')}): \"{c.get('titulo')}\" — {resumo}\n"

    result = chat_json(SYSTEM_PROMPT, user_content, temperature=0.3, max_tokens=1024)

    return {
        "titulo": (result.get("titulo") or "").strip(),
        "resumo": (result.get("resumo") or "").strip(),
        "data_inicial": result.get("data_inicial") or None,
        "data_final": result.get("data_final") or None,
        "relacionado_com": int(result["relacionado_com"]) if result.get("relacionado_com") else None,
        "e_subordinado": bool(result.get("e_subordinado")),
    }
