import asyncio
import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from schemas import DocumentoExtraido

load_dotenv()

SYSTEM_INSTRUCTION = """
Você é um especialista sênior em triagem fiscal e extração de dados financeiros.
Sua tarefa é analisar o texto bruto extraído de um PDF e preencher o esquema JSON solicitado com precisão absoluta.

REGRAS DE EXTRAÇÃO:
1. Emissor vs. Destinatário: Extraia exclusivamente os dados do EMISSOR / PRESTADOR / FORNECEDOR / TRANSPORTADORA. Ignore dados do tomador, cliente ou destinatário.
2. Valores Financeiros: Extraia o valor total final a pagar (valor líquido/total do documento). Ignore subtotais parciais, descontos isolados ou alíquotas de impostos.
3. Datas: Converta qualquer formato de data encontrado (ex: AAAA-MM-DD, DD-MM-AAAA, DD.MM.AAAA) para o padrão DD/MM/AAAA.
4. Anti-Alucinação: Nunca invente, deduza ou complete dígitos ausentes de CNPJ/CPF, datas ou valores. Extraia apenas o que está explícito no texto.

CRITÉRIOS DE CATEGORIZAÇÃO:
- "Software": Licenças de SaaS, assinaturas digitais, hospedagem cloud, servidores e bancos de dados.
- "Logística": Frete, transporte rodoviário/aéreo, entregas e conhecimentos de transporte.
- "Insumos": Compra de materiais físicos, suprimentos de escritório, peças e equipamentos.
- "Serviços": Mão de obra, consultoria, manutenção, serviços técnicos ou administrativos.
- "Outros": Documentos válidos que não se enquadrem nas categorias acima.

CRITÉRIOS DE CONFIANÇA (campo 'confianca'):
- Marque "Revisar" obrigatoriamente se: o CNPJ/CPF estiver incompleto, rasurado ou ilegível; a data de emissão estiver ausente ou ambígua; o valor total for menor ou igual a zero; ou o texto não parecer um documento fiscal/comercial válido.
- Marque "Alta" apenas quando todos os campos obrigatórios estiverem claros, completos e inequívocos.
"""


async def extrair_dados_com_ia(texto_pdf: str, nome_arquivo: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    modelo_principal = os.getenv("GEMINI_MODEL")
    modelo_reserva = os.getenv("GEMINI_FALLBACK_MODEL")

    if not api_key:
        raise RuntimeError("Variável GEMINI_API_KEY não configurada no arquivo .env")
    if not modelo_principal:
        raise RuntimeError("Variável GEMINI_MODEL não configurada no arquivo .env")

    # Monta a fila de modelos: tenta o principal e, se configurado, o reserva
    modelos_para_tentar = [modelo_principal]
    if modelo_reserva and modelo_reserva != modelo_principal:
        modelos_para_tentar.append(modelo_reserva)

    client = genai.Client(api_key=api_key)

    prompt_usuario = f"""
Analise o documento abaixo (arquivo: "{nome_arquivo}") e extraia os dados conforme as instruções do sistema.

<documento>
{texto_pdf}
</documento>
"""

    ultimo_erro: Exception | None = None

    for modelo in modelos_para_tentar:
        for tentativa in range(2):
            try:
                response = await client.aio.models.generate_content(
                    model=modelo,
                    contents=prompt_usuario,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        response_mime_type="application/json",
                        response_schema=DocumentoExtraido,
                        temperature=0.1,
                    ),
                )
                dados = json.loads(response.text)
                dados["arquivo_origem"] = nome_arquivo
                return dados

            except APIError as err:
                ultimo_erro = err
                if err.code in (429, 503):
                    await asyncio.sleep(1.5 * (tentativa + 1))
                    continue
                raise

    if ultimo_erro:
        raise ultimo_erro
    raise RuntimeError("Falha ao obter resposta dos modelos configurados.")