# 📄 DocFlow AI — Automação Inteligente de Triagem de Documentos

> Pipeline automatizado de extração, validação e estruturação de dados a partir de documentos PDF não estruturados, transformando arquivos avulsos em planilhas prontas para análise.

![Status](https://img.shields.io/badge/status-em_desenvolvimento-orange)
![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Vue.js](https://img.shields.io/badge/Vue.js-3.x-4FC08D?logo=vuedotjs&logoColor=white)

---

## 🎯 Sobre o Projeto

Empresas, escritórios e clínicas perdem horas digitando manualmente informações de notas fiscais, recibos e laudos recebidos em PDF. O **DocFlow AI** automatiza esse fluxo ponta a ponta combinando **IA generativa com saídas estruturadas** e **regras determinísticas de higienização de dados**.

### Principais Funcionalidades
- **Upload em Lote & Modo Demonstração:** Processamento simultâneo de múltiplos PDFs ou teste instantâneo com documentos de exemplo embutidos.
- **Extração Estruturada (Structured Outputs):** Uso da API do Google Gemini com esquemas Pydantic estritos para extrair fornecedor, CNPJ/CPF, data de emissão, valor total e categoria.
- **Camada de Higienização (Sanitizer):** Validação pós-IA em Python para padronizar datas (`DD/MM/AAAA`), formatar documentos e sinalizar campos que exigem revisão humana.
- **Revisão Interativa & Exportação:** Interface web para conferência rápida dos dados extraídos e exportação direta para Excel (`.xlsx`) gerado em memória.

---

## 🏗️ Arquitetura e Fluxo de Dados

O sistema separa a interpretação semântica (feita pela IA) da validação de regras de negócio (feita via código tradicional), garantindo confiabilidade no resultado final:

```mermaid
flowchart LR
    A[Upload PDFs / Exemplos] --> B[FastAPI Backend]
    B --> C[PyMuPDF: Extração de Texto]
    C --> D[Gemini API: JSON Estruturado]
    D --> E[Sanitizer: Limpeza e Validação]
    E --> F[Interface Vue 3: Revisão]
    F --> G[Exportação Excel .xlsx]
```

---

## 🛠️ Tecnologias Utilizadas

### Back-end (`/backend`)
- **Python 3.11+** & **FastAPI** — API REST assíncrona e validação de contratos com **Pydantic**.
- **PyMuPDF (`fitz`)** — Leitura rápida de texto em memória (`BytesIO`) sem armazenamento em disco.
- **Google GenAI SDK** — Extração inteligente com resposta tipada em JSON.
- **Pandas & OpenPyXL** — Tratamento tabular e geração de arquivos `.xlsx`.
- **SlowAPI** — Controle de *Rate Limiting* para proteção da API em ambiente público.

### Front-end (`/frontend`)
- **Vue 3 (Composition API)** — Interface reativa e componentizada.
- **Tailwind CSS** — Estilização responsiva com tema Dark Mode minimalista.

---

## 📂 Estrutura do Repositório

```text
docflow-ai/
├── backend/                  # API FastAPI, motor de extração e sanitização
│   ├── app/
│   │   ├── main.py           # Rotas, middlewares de CORS e Rate Limit
│   │   ├── schemas.py        # Contratos Pydantic (Schema da IA)
│   │   ├── services/         # Módulos isolados (leitura PDF, IA, limpeza, Excel)
│   │   └── samples/          # PDFs fictícios para testes rápidos
│   ├── requirements.txt
│   └── .env.example
├── frontend/                 # Aplicação Web em Vue 3
│   ├── src/
│   │   ├── assets/css/       # Estilos modulares (variáveis, layout, componentes)
│   │   ├── components/       # Componentes reutilizáveis (DropZone, DataTable)
│   │   └── services/         # Integração com a API
│   └── .env.example
└── README.md
```

---

## 🚀 Como Executar Localmente

### Pré-requisitos
- **Python 3.11** ou superior
- **Node.js 18** ou superior
- Uma chave de API gratuita do **Google AI Studio (Gemini)**

### 1. Configurando o Back-end

```bash
# Acesse a pasta do back-end
cd backend

# Crie e ative um ambiente virtual
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt

# Configure as variáveis de ambiente
cp .env.example .env
# Abra o arquivo .env e adicione sua GEMINI_API_KEY

# Inicie o servidor de desenvolvimento
uvicorn app.main:app --reload
```
A API estará disponível em `http://localhost:8000` e a documentação interativa (Swagger) em `http://localhost:8000/docs`.

### 2. Configurando o Front-end

```bash
# Em outro terminal, acesse a pasta do front-end
cd frontend

# Instale as dependências
npm install

# Configure as variáveis de ambiente
cp .env.example .env

# Inicie o servidor de desenvolvimento
npm run dev
```
Acesse a interface no navegador pelo endereço indicado no terminal (geralmente `http://localhost:5173`).

---

## 🤝 Como Contribuir

Contribuições são muito bem-vindas! Se você quiser sugerir melhorias, novos extratores (ex: suporte a OCR para PDFs escaneados/imagens) ou ajustes na interface:

1. Faça um **Fork** deste repositório.
2. Crie uma branch para sua feature (`git checkout -b feat/nova-funcionalidade`).
3. Faça o commit das suas alterações (`git commit -m 'feat: adiciona suporte a OCR'`).
4. Envie para a branch (`git push origin feat/nova-funcionalidade`).
5. Abra um **Pull Request** descrevendo o problema resolvido e como testar.