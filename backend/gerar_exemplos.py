import os
import pymupdf

SAMPLES_DIR = "samples"
os.makedirs(SAMPLES_DIR, exist_ok=True)

DOCUMENTOS_FICTICIOS = {
    "nota_servico_ti.pdf": """
    NOTA FISCAL DE SERVIÇOS ELETRÔNICA - NFS-e
    Número da Nota: 202600481
    Data de Emissão: 14/11/2026

    PRESTADOR DE SERVIÇOS:
    Razão Social: CLOUDCORE INFRAESTRUTURA E DADOS LTDA
    CNPJ: 42.891.305/0001-74
    Endereço: Av. Beira Mar, 1420 - Aracaju/SE

    DISCRIMINAÇÃO DOS SERVIÇOS:
    Hospedagem de servidores cloud, banco de dados PostgreSQL gerenciado
    e monitoramento automatizado referente à competência 11/2026.

    VALOR TOTAL DOS SERVIÇOS: R$ 1.850,00
    """,
    "fatura_logistica.pdf": """
    CONHECIMENTO DE TRANSPORTE E LOGÍSTICA
    Documento Nº: 99812
    Emitido em: 19/11/2026

    TRANSPORTADORA:
    Nome Empresarial: EXPRESSO NORDESTE CARGAS S.A.
    CNPJ: 18452910000188

    DETALHAMENTO DO FRETE:
    Transporte rodoviário de equipamentos eletrônicos e insumos de TI.
    Origem: Salvador/BA -> Destino: Aracaju/SE

    Total a Pagar: R$ 640,50
    """,
    "recibo_insumos.pdf": """
    RECIBO COMERCIAL DE FORNECIMENTO
    Referência: Pedido #409
    Data: 22-11-2026

    FORNECEDOR:
    Distribuidora Papel & Suprimentos Ltda
    CNPJ: 09.441.220/0001 (rasurado / ilegível)

    ITENS FORNECIDOS:
    - 10x Resmas Papel A4 75g
    - 04x Toner compatível laserjet

    Valor Total: R$ 489,90
    """
}

for nome, texto in DOCUMENTOS_FICTICIOS.items():
    caminho = os.path.join(SAMPLES_DIR, nome)
    doc = pymupdf.open()
    pagina = doc.new_page()
    pagina.insert_text((50, 60), texto.strip(), fontsize=11, fontname="helv")
    doc.save(caminho)
    doc.close()
    print(f"Criado: {caminho}")