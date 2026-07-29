# analise_crop

Repositório isolado e pontual, **não faz parte do site principal**
(`aristoteles-core`) nem será integrado a ele. Orquestra um pipeline de
análise de itens de acervo a partir de imagens cruas:

```
imagem -> OCR (ec2-ocr-service) ou HTR (ec2-htr-api) -> etapa 1 (extração) -> etapa 2 (cronologia)
```

- **Etapa 1** (`etapa1_extracao.py`): recebe o texto bruto da transcrição e
  extrai `locais`, `datas`, `nomes` e um `resumo`. Inspirada no espírito do
  prompt real de `ChronologyService.aiAnalyzeItem` (aristoteles-core), mas
  adaptada — lá a entrada é `item.searchDump` (metadado já cadastrado), aqui
  é o texto cru da transcrição.
- **Etapa 2** (`etapa2_cronologia.py`): recebe o(s) resultado(s) da etapa 1
  (um ou vários itens) e monta a cronologia (`titulo`, `resumo`,
  `data_inicial`, `data_final`, `relacionado_com`, `e_subordinado`).
  Reaproveita quase ao pé da letra o prompt real do site — mesmas chaves,
  mesma regra de relacionamento — só trocando a fonte do texto de entrada.

Ambas as etapas chamam o **ec2-llama-proxy já validado** (mesma
infraestrutura de fila/WFQ testada separadamente), só com prompts novos.

## Uso

```bash
pip install -r requirements.txt
cp .env.example .env   # preencher URLs/API keys dos 3 serviços

python main.py --images foto1.jpg foto2.jpg --engine ocr
python main.py --images manuscrito.jpg --engine htr --htr-mode auto
python main.py --images foto1.jpg --engine ocr --cronologias existentes.json --out resultado.json
```

`existentes.json` (opcional): `[{"id": 1, "titulo": "...", "resumo": "..."}, ...]`
