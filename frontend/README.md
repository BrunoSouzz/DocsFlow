# DocFlow AI

Aplicação full-stack para triagem inteligente e extração estruturada de dados financeiros a partir de notas fiscais, faturas e recibos em PDF, com revisão interativa (*Human-in-the-Loop*) e exportação consolidada para planilhas Excel (`.xlsx`).

---

## Principais Funcionalidades

- **Extração Estruturada com IA (`Structured Outputs`):** Utiliza o SDK oficial `google-genai` com esquema JSON rígido validado via Pydantic (`DocumentoExtraido`), extraindo emissor, CNPJ, data de emissão, categoria e valor total sem depender de expressões regulares frágeis.
- **Resiliência e Contingência (`Retry` + `Model Fallback`):** Tratamento automático de indisponibilidade (`503`) e limites de cota (`429`) com *backoff* exponencial e troca transparente para um modelo secundário configurado via ambiente.
- **Higienização e Auditoria de Confiança:** Normalização automática de máscaras de CNPJ e datas, sinalizando documentos rasurados, incompletos ou ambíguos com o status **`Revisar`**.
- **Revisão Inline (*Human-in-the-Loop*):** Interface reativa em Vue 3 que destaca pendências, permite editar campos diretamente na tabela antes da exportação e recalcula indicadores financeiros em tempo real.
- **Modo Live Demo Integrado:** Permite testar todo o fluxo com 1 clique utilizando documentos PDF de exemplo servidos pelo próprio back-end.
- **Exportação Excel em Memória:** Geração dinâmica de relatórios `.xlsx` estilizados com `openpyxl` via `StreamingResponse`, sem gravar arquivos temporários em disco.

---

## Stack Tecnológica

### Back-end
- **Python 3.11+** & **FastAPI** (processamento assíncrono em lote com `asyncio.gather`)
- **Google GenAI SDK** (`gemini-flash` com *Structured Outputs*)
- **Pydantic v2** (validação de contratos e tipagem)
- **OpenPyXL** (geração de planilhas `.xlsx`)
- **SlowAPI** (controle de *rate limit* por IP) & **Pytest** (testes automatizados)

### Front-end
- **Vue 3** (Composition API com `<script setup>`) & **TypeScript**
- **Pinia** (gerenciamento de estado centralizado)
- **Tailwind CSS v4** (design system Dark Mode)
- **Vite** & **Vitest** (testes unitários da *store*)

---

## Arquitetura do Projeto

```text
DocsFlow/
├── backend/
│   ├── samples/               # PDFs de exemplo para o modo Live Demo
│   ├── services/
│   │   ├── ai_extractor.py    # Integração Gemini com retry e fallback de modelos
│   │   ├── exporter.py        # Geração da planilha Excel em memória
│   │   ├── pdf_reader.py      # Extração de texto bruto dos PDFs
│   │   └── sanitizer.py       # Padronização de CNPJ, datas e regras de revisão
│   ├── tests/
│   │   └── test_docflow.py    # Testes de contrato e exportação (Pytest)
│   ├── main.py                # Rotas FastAPI, middlewares e tratamento de exceções
│   ├── schemas.py             # Modelos Pydantic compartilhados
│   └── requirements.txt
│
└── frontend/
    └── src/
        ├── assets/main.css    # Tokens de tema e configuração Tailwind v4
        ├── components/        # AppIcon, FileDropzone e DocumentsTable
        ├── services/api.ts    # Cliente HTTP tipado com Fetch API nativa
        ├── stores/            # Store Pinia e suíte de testes Vitest
        ├── types/document.ts  # Interfaces TypeScript espelhadas do back-end
        └── App.vue
```

---

## Como Executar Localmente

### 1. Pré-requisitos
- Python 3.11 ou superior
- Node.js 20 ou superior
- Uma chave de API do [Google AI Studio](https://aistudio.google.com/)

### 2. Configurando o Back-end

```bash
cd backend
python -m venv .venv

# Ativar ambiente virtual (Windows PowerShell)
.venv\Scripts\Activate.ps1
# Ou Linux/macOS: source .venv/bin/activate

pip install -r requirements.txt
```

Crie o arquivo `backend/.env` com base no `.env.example`:

```env
GEMINI_API_KEY=sua_chave_api_aqui
GEMINI_MODEL=gemini-2.5-flash
GEMINI_FALLBACK_MODEL=gemini-2.5-flash-lite
ALLOWED_ORIGINS=http://localhost:5173
```

Inicie o servidor da API:

```bash
uvicorn main:app --reload
```

A documentação interativa (Swagger) ficará disponível em `http://localhost:8000/docs`.

### 3. Configurando o Front-end

Em um novo terminal:

```bash
cd frontend
npm install
```

Crie o arquivo `frontend/.env` com base no `.env.example`:

```env
VITE_API_URL=http://localhost:8000
```

Inicie o servidor de desenvolvimento:

```bash
npm run dev
```

Acesse `http://localhost:5173` no navegador.

---

## Endpoints Principais da API

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Verifica a disponibilidade do serviço. |
| `GET` | `/api/samples` | Lista os arquivos PDF disponíveis para demonstração. |
| `GET` | `/api/samples/{filename}` | Faz o download de um PDF de exemplo específico. |
| `POST` | `/api/extract` | Recebe até 5 PDFs (`multipart/form-data`, máx. 5 MB cada) e retorna o JSON extraído. |
| `POST` | `/api/export` | Recebe a lista revisada de documentos e retorna o arquivo `docflow_relatorio.xlsx`. |

---

## Testes Automatizados

**Back-end (Pytest):**
```bash
cd backend
pytest -v
```

**Front-end (Vitest):**
```bash
cd frontend
npm run test:unit -- --run
```