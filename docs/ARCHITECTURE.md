
# Arquitetura do Sistema DARWIN

*Última atualização: 2025-10-06*

## 1. Visão Geral

O projeto DARWIN é uma plataforma de meta-pesquisa de IA com uma arquitetura de microsserviços, projetada para ser flexível e extensível. A orquestração dos serviços é primariamente gerenciada via `docker-compose`.

Os serviços principais são:

-   **`web` (Frontend):** Uma interface de usuário moderna construída com Next.js e React, localizada em `darwin/frontend/ui/`.
-   **`api` (Backend):** O cérebro do sistema, uma API em Python construída com FastAPI, localizada em `darwin/backend/kec_unified_api/`.
-   **`redis`:** Usado para caching de dados e aceleração de respostas.
-   **`vectordb` (Chroma):** Banco de dados vetorial para o sistema de RAG (Retrieval-Augmented Generation).
-   **`ollama`:** Permite a execução de modelos de linguagem (LLMs) localmente.
-   **`jupyter`:** Ambiente para análise de dados interativa e prototipação.

## 2. Arquitetura do Backend (`api`)

O backend segue um design modular robusto, separando claramente as funcionalidades do núcleo da aplicação de "plugins" extensíveis.

### 2.1. Core da Aplicação

O núcleo é responsável pela estrutura base da API, configurações e serviços essenciais.

-   **Ponto de Entrada (`main.py`):** Arquivo principal que inicializa a aplicação FastAPI, carrega configurações, aplica middlewares (ex: CORS) e, mais importante, inclui os roteadores dos módulos e plugins.
-   **Configuração (`app/config/`):** Gerencia as configurações da aplicação de forma centralizada, provavelmente lendo variáveis de ambiente e arquivos `.yaml`.
-   **Serviços (`app/services/`):** Contém a lógica de negócio principal que é consumida pelos endpoints da API.
-   **Modelos (`app/models/`):** Define os esquemas de dados (usando Pydantic) para validação, serialização e documentação da API.

### 2.2. Módulos Core (Features)

Funcionalidades centrais, porém modulares, que são parte integral do produto. Elas são organizadas como roteadores independentes.

-   **Localização:** `app/routers/`
-   **Módulos Identificados:**
    -   `kec_metrics`: Rota para as métricas KEC.
    -   `rag_plus_basic`: Rota para a funcionalidade básica do RAG.
    -   `scientific_discovery`: Rota para o motor de descoberta científica.
    -   `data_pipeline`: Rota para os pipelines de dados.

### 2.3. Sistema de Plugins

A arquitetura foi projetada para ser estendida através de um sistema de plugins, permitindo que novas funcionalidades sejam adicionadas com mínimo impacto no núcleo.

-   **Localização:** `app/plugins/` e `app/domains/` (este último parece ser uma especialização de plugin).
-   **Carregamento:** Atualmente, os plugins são carregados estaticamente no `main.py` através de `app.include_router()`.
-   **Exemplo (`q1_scholar`):** O módulo `q1_scholar` é um exemplo claro de um plugin autocontido que é importado e registrado na aplicação principal.

## 3. Arquitetura do Frontend (`web`)

A interface do usuário é uma aplicação Next.js moderna.

-   **Localização:** `darwin/frontend/ui/`
-   **Tecnologias:**
    -   **Next.js & React:** Framework principal para construção da UI.
    -   **TypeScript:** Para tipagem estática e maior segurança no código.
    -   **Tailwind CSS:** Para estilização.
    -   **Tauri:** Configurado para permitir o empacotamento da aplicação web como um aplicativo de desktop nativo.
-   **Comunicação:** O frontend interage com o backend através de chamadas de API para o serviço `api` (ex: `http://localhost:8091`).

---
