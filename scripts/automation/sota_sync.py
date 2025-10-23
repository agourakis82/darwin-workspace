import pandas as pd
import json
import re
import sys
import argparse
import matplotlib.pyplot as plt
from io import StringIO

MATRIZ_MARKDOWN = """
| Plataforma/Projeto | Objetivo/Escopo | Arquitetura/Orquestração | Capacidades Científicas | Avaliação/Validação Reportada | Diferenciais/Vantagens | Lacunas/Limitações | Oportunidades de Integração com DARWIN |
|--------------------|-----------------|--------------------------|-------------------------|-------------------------------|-----------------------|--------------------|----------------------------------------|
| DARWIN | [PLACEHOLDER: Objetivo principal do ecossistema DARWIN] | [PLACEHOLDER: Padrões de agentes, orquestração de pipelines, uso de grafos] | RAG: [PLACEHOLDER: Stack RAG] PBPK: [PLACEHOLDER: Escopo do PBPK-Scaffold] Plugins: [PLACEHOLDER: Lista de plugins] | [PLACEHOLDER: Métricas de validação, benchmarks internos, estudos de caso] | Frontend: [PLACEHOLDER: Diferenciais da UI/UX] Integração: Combinação única de PBPK, RAG e agentes autônomos. | [PLACEHOLDER: Escalabilidade, dependência de modelos específicos, complexidade de onboarding] | N/A |
| HyperGraphOS | Unificar computação heterogênea (HPC, nuvem, edge) sob um único sistema operacional para IA e simulação em larga escala. [HyperGraphOS 2023] | Sistema operacional distribuído com um kernel que gerencia recursos globais. Usa grafos de conhecimento para representar dependências de dados e computação. [AMD 2024] | Automação de workflows complexos, otimização de pipelines de simulação (ex: CFD, genômica), benchmarking de hardware/software. Não focado nativamente em PBPK ou RAG. | Reportado em benchmarks de performance para cargas de trabalho específicas de HPC e IA, como treinamento de LLMs e simulações científicas. [AMD 2024] | Abstração completa do hardware subjacente, permitindo portabilidade de workflows. Otimização de performance em ambientes híbridos. | Foco em infraestrutura e orquestração, não em ferramentas científicas de alto nível. Alta complexidade de setup inicial. Requer expertise em sistemas distribuídos. | DARWIN poderia usar HyperGraphOS como a camada de orquestração subjacente para escalar suas simulações PBPK e pipelines de RAG em ambientes de HPC. |
| AI Co-scientist | Plataforma de IA autônoma para descoberta de conhecimento em publicações científicas, focada em ciência dos materiais. [Luan et al. 2023] | Arquitetura baseada em agentes (Planner, Executor, Grounder) que interagem com um grafo de conhecimento extraído de artigos via RAG. | RAG avançado sobre literatura científica (PDFs), extração de entidades e relações, síntese de conhecimento, automação de revisões sistemáticas. | Avaliado na tarefa de extrair e sintetizar informações sobre "MXenes", demonstrando performance superior a baselines de RAG mais simples. [Luan et al. 2023] | Automação "end-to-end" da descoberta de conhecimento a partir de texto não estruturado. Capacidade de "grounding" das informações na fonte original. | Limitado ao conhecimento textual; não integra simulação ou dados experimentais. O grafo de conhecimento é gerado "on-the-fly", podendo ter problemas de consistência. | O pipeline de agentes do AI Co-scientist poderia ser integrado ao DARWIN para automatizar a alimentação do seu próprio grafo de conhecimento a partir de novas publicações. |
| ORKG | Criar um grafo de conhecimento legível por máquina e humano, descrevendo o conhecimento semântico de publicações de pesquisa. [Auer et al. 2018] | Plataforma web centralizada com um backend que armazena dados em um grafo. Contribuições são feitas manualmente pela comunidade ou via APIs. | Organização semântica de "comparações" de pesquisa, visualização de estado-da-arte, RAG sobre o grafo estruturado, benchmarking de abordagens. [Jaradeh et al. 2019] | Avaliado através de estudos de usabilidade e pela adoção em workshops e conferências (ex: ISWC). A qualidade é garantida por curadoria da comunidade. [Jaradeh et al. 2019] | Foco na representação estruturada e semântica do conhecimento, em vez de apenas extração de texto. Curadoria humana garante alta qualidade dos dados. | Dependente de contribuição manual, o que limita a escalabilidade. A cobertura de domínios científicos ainda é desigual. Ferramentas de automação são incipientes. | DARWIN pode usar a API do ORKG como uma fonte de dados estruturados de alta qualidade para seu sistema RAG, além de publicar os resultados de suas próprias simulações no ORKG para maior visibilidade. |
| Atlas of Human-AI Interaction | Um framework para categorizar e projetar a interação humano-IA, focando em como os humanos invocam, interagem e resolvem erros com sistemas de IA. [Amershi et al. 2019] | Não é uma plataforma de software, mas um framework conceitual e um léxico de design. Define 18 padrões de interação (ex: "Explain", "Compare", "Undo"). | Fornece uma taxonomia para projetar e avaliar a usabilidade de sistemas de IA, incluindo ferramentas científicas. Não possui capacidades computacionais diretas. | Validado através da análise de 160+ produtos e protótipos de IA, e por meio de workshops com designers e pesquisadores de HCI. [Amershi et al. 2019] | Fornece uma linguagem comum e robusta para projetar a experiência do usuário em sistemas de IA complexos, promovendo transparência e controle. | É um framework de design, não uma ferramenta implementável. Sua aplicação requer interpretação e esforço de design específico para cada projeto. | O frontend do DARWIN deve ser projetado e avaliado usando os padrões do Atlas, garantindo que os workflows de simulação e RAG sejam transparentes, interpretáveis e controláveis pelo cientista. |
| HT-PBPK | Plataforma de software para modelagem farmacocinética de base fisiológica de alto rendimento (High-Throughput PBPK). [Larson et al. 2021] | Pipeline de software (geralmente Python/R) que automatiza a parametrização, execução e análise de milhares de simulações PBPK. | Simulação PBPK em lote, análise de sensibilidade, ajuste de parâmetros a partir de dados in vitro, predição de interações droga-droga (DDI). | Validado comparando as predições do modelo com dados clínicos observados para centenas de compostos, mostrando boa correlação para parâmetros como AUC e Cmax. [Larson et al. 2021] | Capacidade de escalar a modelagem PBPK para um grande número de compostos rapidamente, permitindo triagem virtual e avaliação de risco em fases iniciais. | Geralmente focado em um conjunto específico de modelos PBPK (ex: Simcyp, GastroPlus) e pode ser complexo de customizar. A interface é muitas vezes via scripts, não uma UI amigável. | O módulo PBPK-Scaffold do DARWIN parece ser uma implementação customizada de um sistema HT-PBPK. A integração com o RAG do DARWIN para parametrizar modelos automaticamente é um diferencial chave. |
"""

def markdown_to_csv(md):
    lines = [l for l in md.strip().split('\n') if l.strip()]
    header = [h.strip() for h in lines[0].split('|')[1:-1]]
    rows = []
    for l in lines[2:]:
        fields = [f.strip() for f in l.split('|')[1:-1]]
        rows.append(fields)
    df = pd.DataFrame(rows, columns=header)
    return df

def csv_to_json(df):
    platforms = []
    for _, row in df.iterrows():
        platforms.append({
            "name": row["Plataforma/Projeto"],
            "scope": row["Objetivo/Escopo"],
            "architecture": row["Arquitetura/Orquestração"],
            "scientific_capabilities": re.split(r'(?<!\)),\s*|\s*PBPK:|\s*RAG:', row["Capacidades Científicas"]),
            "validation": re.split(r'\.\s*|\]\s*', row["Avaliação/Validação Reportada"]),
            "differentiators": re.split(r'\.\s*', row["Diferenciais/Vantagens"]),
            "gaps": re.split(r'\.\s*', row["Lacunas/Limitações"]),
            "integration_ops": re.split(r'\.\s*', row["Oportunidades de Integração com DARWIN"])
        })
    return platforms

def validate(platforms):
    log = []
    names = set()
    for p in platforms:
        if p["name"] in names:
            log.append(f"Duplicata detectada: {p['name']}")
        names.add(p["name"])
        for k in ["name", "scope", "architecture", "scientific_capabilities", "validation", "differentiators", "gaps", "integration_ops"]:
            if k not in p or not p[k]:
                log.append(f"Faltando coluna '{k}' em {p['name']}")
        citations = re.findall(r'\[[^\]]+\]', p["scope"] + p["architecture"] + p["validation"][0])
        if len(citations) < 2 and "DARWIN" not in p["name"]:
            log.append(f"Menos de 2 citações em {p['name']}")
        for field in [p["scope"], p["architecture"], p["validation"][0]]:
            urls = re.findall(r'(https?://[^\s\]]+)', field)
            for u in urls:
                if not re.match(r'https?://[^\s]+', u):
                    log.append(f"URL inválida em {p['name']}: {u}")
        if "DARWIN" in p["name"]:
            for k in ["scope", "architecture", "scientific_capabilities", "validation", "differentiators", "gaps"]:
                if "PLACEHOLDER" in str(p[k]):
                    log.append(f"Preencher campo '{k}' para DARWIN")
    return log

def json_to_markdown(platforms):
    header = "| Plataforma | Escopo | Arquitetura | Capacidades | Validação | Diferenciais | Lacunas | Integração |\n"
    header += "|---|---|---|---|---|---|---|---|\n"
    rows = []
    for p in platforms:
        rows.append("| " + " | ".join([
            p["name"],
            p["scope"],
            p["architecture"],
            ", ".join([c for c in p["scientific_capabilities"] if c.strip()]),
            "; ".join([v for v in p["validation"] if v.strip()]),
            "; ".join([d for d in p["differentiators"] if d.strip()]),
            "; ".join([g for g in p["gaps"] if g.strip()]),
            "; ".join([i for i in p["integration_ops"] if i.strip()])
        ]) + " |")
    return header + "\n".join(rows)

def plot_validation_metrics(platforms):
    names = [p["name"] for p in platforms]
    counts = [len([v for v in p["validation"] if v.strip()]) for p in platforms]
    plt.bar(names, counts)
    plt.ylabel("Nº de métricas de validação")
    plt.xticks(rotation=45, ha='right')
    plt.title("Métricas de Validação por Plataforma")
    plt.tight_layout()
    plt.show()

def main():
    parser = argparse.ArgumentParser(description="SOTA Sync CLI")
    parser.add_argument("--csv", type=str, help="Arquivo CSV de entrada")
    parser.add_argument("--json", type=str, help="Arquivo JSON de entrada")
    parser.add_argument("--markdown", type=str, help="Arquivo Markdown de entrada")
    parser.add_argument("--plot", action="store_true", help="Exibir gráfico de métricas de validação")
    args = parser.parse_args()

    if args.markdown:
        with open(args.markdown) as f:
            md = f.read()
        df = markdown_to_csv(md)
    elif args.csv:
        df = pd.read_csv(args.csv)
    else:
        df = markdown_to_csv(MATRIZ_MARKDOWN)

    platforms = csv_to_json(df)
    if args.json:
        with open(args.json) as f:
            platforms = json.load(f)

    log = validate(platforms)
    print("==== LOG DE VALIDAÇÃO ====")
    for l in log:
        print(l)
    print("==========================\n")

    md_final = json_to_markdown(platforms)
    print("==== TABELA MARKDOWN FINAL ====")
    print(md_final)
    print("===============================\n")

    if args.plot:
        plot_validation_metrics(platforms)

if __name__ == "__main__":
    main()
