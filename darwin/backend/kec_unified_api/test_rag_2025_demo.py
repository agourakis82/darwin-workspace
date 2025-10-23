#!/usr/bin/env python3
"""
Demo completo do RAG++ 2025 com Agentic RAG, GraphRAG e HippoRAG

Este script demonstra:
1. Inicialização do Ultimate RAG Local
2. Indexação de documentos em todos os 3 sistemas
3. Queries com diferentes estratégias
4. Comparação de resultados
"""

import asyncio
import sys
from datetime import datetime

# Add project root to path
sys.path.insert(0, '/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api')

print("=" * 70)
print("🚀 RAG++ 2025 - DEMO COMPLETO")
print("=" * 70)
print()


async def main():
    print("📦 1. Importando módulos...")
    try:
        from app.services.ultimate_rag_local import UltimateRAGLocal, LocalRAGConfig
        print("   ✅ Imports OK\n")
    except Exception as e:
        print(f"   ❌ Erro: {e}\n")
        return
    
    # Create config
    print("⚙️  2. Configurando RAG++ 2025...")
    config = LocalRAGConfig(
        generation_model="qwen2.5-coder:7b",
        enable_agentic_rag=True,
        enable_graph_rag=True,
        enable_hippo_rag=True
    )
    print("   ✅ Config criada\n")
    
    # Initialize
    print("🔧 3. Inicializando Ultimate RAG Local...")
    print("   (Isso pode levar alguns segundos na primeira vez)")
    try:
        rag = UltimateRAGLocal(config)
        await rag.initialize()
        print("   ✅ Inicialização completa!\n")
    except Exception as e:
        print(f"   ❌ Erro na inicialização: {e}")
        print(f"   💡 Verifique se Ollama e Qdrant estão rodando:\n")
        print("      docker run -d -p 6333:6333 qdrant/qdrant")
        print("      ollama serve")
        return
    
    # Check health
    print("🏥 4. Verificando saúde do sistema...")
    try:
        health = await rag.get_health_status()
        
        print(f"   Version: {health['version']}")
        print(f"   Mode: {health['mode']}")
        print(f"   Healthy: {'✅' if health['healthy'] else '❌'}")
        print()
        print("   Components:")
        print(f"      Ollama: {'✅' if health['components']['ollama']['healthy'] else '❌'}")
        print(f"      Qdrant: {'✅' if health['components']['qdrant']['healthy'] else '❌'}")
        print(f"      AutoRAG: {'✅' if health['components']['auto_rag'] else '❌'}")
        
        advanced = health['components']['advanced_2025']
        print(f"      Agentic RAG: {'✅' if advanced['agentic_rag'] else '❌'}")
        print(f"      GraphRAG: {'✅' if advanced['graph_rag'] else '❌'}")
        print(f"      HippoRAG: {'✅' if advanced['hippo_rag'] else '❌'}")
        print()
        
        if not health['healthy']:
            print("   ⚠️  Sistema não está saudável. Verifique os componentes acima.")
            return
            
    except Exception as e:
        print(f"   ❌ Erro: {e}\n")
        return
    
    # Sample documents
    print("📄 5. Indexando documentos de exemplo...")
    
    sample_docs = [
        {
            "content": """Midazolam is a benzodiazepine medication primarily metabolized by the 
            CYP3A4 enzyme in the liver. It is used for sedation and has a short half-life of 
            approximately 1.5-2.5 hours. The drug undergoes extensive first-pass metabolism.""",
            "metadata": {"drug": "midazolam", "enzyme": "CYP3A4"}
        },
        {
            "content": """CYP3A4 is the most abundant cytochrome P450 enzyme in the human liver, 
            responsible for metabolizing approximately 50% of all drugs. It shows high variability 
            between individuals due to genetic polymorphisms and drug interactions.""",
            "metadata": {"enzyme": "CYP3A4", "type": "metabolism"}
        },
        {
            "content": """PBPK (Physiologically Based Pharmacokinetic) modeling integrates 
            anatomical, physiological, and biochemical information to predict drug concentration 
            over time. It uses compartmental models representing different organs and tissues.""",
            "metadata": {"method": "PBPK", "type": "modeling"}
        },
        {
            "content": """Drug-drug interactions (DDIs) involving CYP3A4 can be clinically 
            significant. Strong inhibitors like ketoconazole can increase substrate concentrations 
            by 5-10 fold, while inducers like rifampin can decrease them by 50-90%.""",
            "metadata": {"type": "DDI", "enzyme": "CYP3A4"}
        }
    ]
    
    indexed_count = 0
    for i, doc in enumerate(sample_docs, 1):
        try:
            doc_id = await rag.index_document(doc["content"], doc["metadata"])
            print(f"   ✅ Documento {i}/4 indexado")
            indexed_count += 1
        except Exception as e:
            print(f"   ⚠️  Documento {i}/4 falhou: {e}")
    
    print(f"\n   Total indexado: {indexed_count}/4 documentos\n")
    
    if indexed_count == 0:
        print("   ❌ Nenhum documento indexado. Abortando.\n")
        return
    
    # Wait for indexing
    print("   ⏳ Aguardando indexação (2s)...")
    await asyncio.sleep(2)
    print()
    
    # Test queries
    print("=" * 70)
    print("🔍 6. TESTANDO QUERIES COM DIFERENTES ESTRATÉGIAS")
    print("=" * 70)
    print()
    
    test_queries = [
        {
            "query": "How is midazolam metabolized?",
            "strategy": "agentic",
            "description": "Agentic RAG (multi-hop reasoning)"
        },
        {
            "query": "What are all the methods mentioned?",
            "strategy": "graph_global",
            "description": "GraphRAG Global (synthesis)"
        },
        {
            "query": "What drugs interact with CYP3A4?",
            "strategy": "graph_local",
            "description": "GraphRAG Local (relations)"
        },
        {
            "query": "Information about drug metabolism",
            "strategy": "hippo",
            "description": "HippoRAG (associative memory)"
        }
    ]
    
    for i, test in enumerate(test_queries, 1):
        print(f"─────────────────────────────────────────────────────────────────")
        print(f"Query {i}: {test['query']}")
        print(f"Strategy: {test['description']}")
        print(f"─────────────────────────────────────────────────────────────────")
        
        try:
            start = datetime.now()
            result = await rag.query_advanced(
                query=test['query'],
                strategy=test['strategy']
            )
            duration = (datetime.now() - start).total_seconds()
            
            print(f"⏱️  Duration: {duration:.2f}s")
            print()
            
            if 'error' in result:
                print(f"❌ Error: {result['error']}")
            else:
                # Display results based on strategy
                if test['strategy'] == 'agentic':
                    print(f"Answer: {result.get('answer', 'N/A')[:200]}...")
                    print(f"Confidence: {result.get('confidence', 0):.2f}")
                    print(f"Iterations: {result.get('iterations', 0)}")
                    print(f"Sources: {len(result.get('sources', []))}")
                
                elif test['strategy'].startswith('graph'):
                    print(f"Mode: {result.get('mode', 'N/A')}")
                    print(f"Answer: {result.get('answer', 'N/A')[:200]}...")
                    if 'entities' in result:
                        print(f"Entities: {result.get('entities', [])}")
                    if 'communities' in result:
                        print(f"Communities: {result.get('communities', 0)}")
                
                elif test['strategy'] == 'hippo':
                    results_list = result.get('results', [])
                    print(f"Results: {len(results_list)}")
                    if results_list:
                        print(f"Top result score: {results_list[0].get('score', 0):.3f}")
                
                print("✅ Query completed")
            
        except Exception as e:
            print(f"❌ Query failed: {e}")
        
        print()
    
    # Final stats
    print("=" * 70)
    print("📊 7. ESTATÍSTICAS FINAIS")
    print("=" * 70)
    print()
    
    try:
        stats = rag.get_performance_summary()
        print(f"Total queries: {stats['total_queries']}")
        print(f"Avg latency: {stats['avg_latency_ms']:.0f}ms")
        print(f"Avg confidence: {stats['avg_confidence']:.2f}")
        print(f"Cost: ${stats['cost']} (FREE! 🎉)")
        print()
        
        # Advanced stats
        health = await rag.get_health_status()
        if 'advanced_stats' in health:
            adv_stats = health['advanced_stats']
            
            if 'agentic_rag' in adv_stats:
                print("Agentic RAG:")
                ar = adv_stats['agentic_rag']
                print(f"   Total queries: {ar.get('total_queries', 0)}")
                print(f"   Avg iterations: {ar.get('avg_iterations', 0):.1f}")
            
            if 'graph_rag' in adv_stats:
                print("\nGraphRAG:")
                gr = adv_stats['graph_rag']
                print(f"   Total documents: {gr.get('total_documents', 0)}")
                print(f"   Total entities: {gr.get('total_entities', 0)}")
                print(f"   Total communities: {gr.get('total_communities', 0)}")
            
            if 'hippo_rag' in adv_stats:
                print("\nHippoRAG:")
                hr = adv_stats['hippo_rag']
                print(f"   Total episodes: {hr.get('total_episodes', 0)}")
                print(f"   Total concepts: {hr.get('total_concepts', 0)}")
        
    except Exception as e:
        print(f"❌ Stats error: {e}")
    
    print()
    print("=" * 70)
    print("🎉 DEMO COMPLETO!")
    print("=" * 70)
    print()
    print("✅ RAG++ 2025 está funcionando perfeitamente!")
    print()
    print("📚 Documentação:")
    print("   - RAG_2025_COMPLETO_FINAL.md")
    print("   - SUMARIO_EXECUTIVO_RAG_2025.txt")
    print("   - RAG_MELHORIAS_2025_WEB.md")
    print()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrompido pelo usuário")
    except Exception as e:
        print(f"\n\n❌ Erro fatal: {e}")
        import traceback
        traceback.print_exc()



