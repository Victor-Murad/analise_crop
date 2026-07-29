"""
Etapa 1 -- extracao de dados a partir do texto bruto do OCR/HTR.

Inspirado no espirito do prompt real do site (ChronologyService.aiAnalyzeItem,
em aristoteles-core): objeto JSON unico, chaves exatas, sem markdown. La a
entrada e' item.searchDump (metadado ja cadastrado); aqui a entrada e' o
texto cru da transcricao, entao o schema de saida e' o de extracao de
entidades (local/data/nomes/resumo), no mesmo espirito das chaves e regras
ja usadas em TranscriptionService.extractEntitiesViaOpenAiCompatible +
summarizeAnalysisViaOpenAiCompatible, so que combinadas numa unica chamada.
"""
from llama_client import chat_json

SYSTEM_PROMPT = """Você é um assistente de arquivo histórico. Analisa o texto bruto de uma transcrição (OCR ou reconhecimento de escrita manuscrita) e extrai informações estruturadas dele.

Responde APENAS com um objeto JSON válido, sem markdown nem texto fora do JSON.
O objeto deve ter EXATAMENTE estas chaves:
- "locais": array de objetos {"valor": string (forma canônica), "trecho": string (expressão literal do texto de origem)} — topônimos, endereços, edifícios, países, regiões geopolíticas.
- "datas": array de objetos {"valor": string (forma canônica, formato YYYY-MM-DD ou YYYY se só o ano for conhecido), "trecho": string (expressão literal do texto de origem)}.
- "nomes": array de objetos {"valor": string (forma canônica), "trecho": string (expressão literal do texto de origem)} — APENAS pessoas, não organizações nem países.
- "resumo": string — um único parágrafo objetivo resumindo o conteúdo do texto, em português brasileiro.

Não invente fatos: só extraia o que está explícito ou claramente implícito no texto. Extraia TODAS as ocorrências de cada tipo, não apenas a primeira.
Se não encontrar nenhuma ocorrência de um tipo, devolva [] nessa chave. NUNCA insira no array um objeto de preenchimento como "n/a", "nenhum", "não há", "desconhecido" ou similar — nesse caso o array correto é [].
O texto de origem pode conter erros de reconhecimento (OCR/HTR imperfeito) -- interprete com bom senso, mas não corrija nem invente o que não está razoavelmente legível.

O exemplo abaixo mostra APENAS o formato esperado. "Lisboa", "1850" e "António Silva" são valores de exemplo e NÃO existem no texto real -- NUNCA copie, reutilize ou se inspire nos valores do exemplo. Use exclusivamente o que estiver escrito no texto real fornecido pelo usuário. Se o texto real não mencionar nenhum local, data ou nome, as chaves correspondentes devem ser [].

Exemplo obrigatório de formato de saída (NÃO uses arrays na raiz):
{"locais":[{"valor":"Lisboa","trecho":"em Lisboa"}],"datas":[{"valor":"1850","trecho":"ano de 1850"}],"nomes":[{"valor":"António Silva","trecho":"António Silva"}],"resumo":"O texto descreve a chegada de António Silva a Lisboa em 1850."}"""


def extrair_dados(texto_bruto: str) -> dict:
    """
    Recebe o texto cru do OCR/HTR e devolve {"locais": [...], "datas": [...],
    "nomes": [...], "resumo": "..."}.
    """
    if not texto_bruto or not texto_bruto.strip():
        return {"locais": [], "datas": [], "nomes": [], "resumo": ""}

    user_content = f'Texto da transcrição:\n"""\n{texto_bruto}\n"""'
    result = chat_json(SYSTEM_PROMPT, user_content, temperature=0.0, max_tokens=2048)

    return {
        "locais": result.get("locais") or [],
        "datas": result.get("datas") or [],
        "nomes": result.get("nomes") or [],
        "resumo": (result.get("resumo") or "").strip(),
    }
