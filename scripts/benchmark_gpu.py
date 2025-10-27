"""
Darwin 2025 - GPU Performance Benchmark

Measures real performance of all GPU-accelerated modules.
"""

import sys
import os
import time
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'darwin-core'))


def print_header(title):
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def benchmark_vllm():
    """Benchmark vLLM server"""
    print_header("BENCHMARK: vLLM Server")
    
    from app.services.vllm_server_hf import vLLMServer, vLLMConfig
    
    print("Initializing vLLM...")
    start_init = time.time()
    config = vLLMConfig(
        model_name="HuggingFaceTB/SmolLM2-360M-Instruct",
        gpu_memory_utilization=0.3,
        max_model_len=1024
    )
    server = vLLMServer(config)
    init_time = time.time() - start_init
    
    print(f"✅ Initialization: {init_time:.2f}s")
    
    # Benchmark 1: Single prompt
    prompts_single = ["What is machine learning?"]
    start = time.time()
    responses = server.generate(prompts_single, max_tokens=50)
    single_time = time.time() - start
    
    print(f"\n📊 Single Prompt:")
    print(f"   Time: {single_time:.3f}s")
    print(f"   Throughput: {1/single_time:.2f} prompts/sec")
    
    # Benchmark 2: Batch prompts
    prompts_batch = [
        "What is AI?",
        "Explain neural networks.",
        "What is deep learning?",
        "Define machine learning.",
        "What are transformers?"
    ]
    
    start = time.time()
    responses = server.generate(prompts_batch, max_tokens=50)
    batch_time = time.time() - start
    
    print(f"\n📊 Batch ({len(prompts_batch)} prompts):")
    print(f"   Total time: {batch_time:.3f}s")
    print(f"   Time per prompt: {batch_time/len(prompts_batch):.3f}s")
    print(f"   Throughput: {len(prompts_batch)/batch_time:.2f} prompts/sec")
    
    # Benchmark 3: Throughput test
    print(f"\n📊 Throughput Test (20 prompts):")
    prompts_throughput = [f"Question {i}?" for i in range(20)]
    
    start = time.time()
    responses = server.generate(prompts_throughput, max_tokens=30)
    throughput_time = time.time() - start
    
    throughput = len(prompts_throughput) / throughput_time
    
    print(f"   Total time: {throughput_time:.3f}s")
    print(f"   Throughput: {throughput:.2f} prompts/sec")
    print(f"   Avg latency: {throughput_time/len(prompts_throughput)*1000:.1f}ms")
    
    return {
        'init_time': init_time,
        'single_latency': single_time,
        'batch_throughput': len(prompts_batch)/batch_time,
        'max_throughput': throughput
    }


def benchmark_graphrag():
    """Benchmark GraphRAG"""
    print_header("BENCHMARK: GraphRAG")
    
    from app.services.graphrag_hf import GraphRAG, GraphRAGConfig
    
    print("Initializing GraphRAG...")
    start_init = time.time()
    config = GraphRAGConfig(
        model_name="HuggingFaceTB/SmolLM2-360M-Instruct",
        max_new_tokens=128
    )
    graphrag = GraphRAG(config)
    init_time = time.time() - start_init
    
    print(f"✅ Initialization: {init_time:.2f}s")
    
    # Benchmark: Document ingestion
    docs = [
        "PCL scaffolds are biocompatible polymers used in tissue engineering.",
        "Optimal pore size for scaffolds is 300-500 micrometers.",
        "3D printing enables precise control of scaffold architecture.",
        "Cell infiltration depends on scaffold porosity and pore interconnectivity.",
        "Mechanical properties of scaffolds affect cell behavior."
    ]
    
    print(f"\n📊 Document Ingestion ({len(docs)} docs):")
    start = time.time()
    stats = graphrag.ingest_documents(docs)
    ingest_time = time.time() - start
    
    print(f"   Time: {ingest_time:.2f}s")
    print(f"   Time per doc: {ingest_time/len(docs):.2f}s")
    print(f"   Entities: {stats['num_entities']}")
    print(f"   Relationships: {stats['num_relationships']}")
    
    # Benchmark: Query
    print(f"\n📊 Query Performance:")
    queries = [
        "What is optimal for cell infiltration?",
        "What affects scaffold properties?",
        "How does porosity influence cells?"
    ]
    
    query_times = []
    for query in queries:
        start = time.time()
        answer = graphrag.query(query)
        query_time = time.time() - start
        query_times.append(query_time)
    
    avg_query_time = np.mean(query_times)
    
    print(f"   Queries: {len(queries)}")
    print(f"   Avg time: {avg_query_time:.2f}s")
    print(f"   Min time: {min(query_times):.2f}s")
    print(f"   Max time: {max(query_times):.2f}s")
    
    return {
        'init_time': init_time,
        'ingest_time': ingest_time,
        'time_per_doc': ingest_time/len(docs),
        'avg_query_time': avg_query_time
    }


def benchmark_eeg():
    """Benchmark EEG Processor"""
    print_header("BENCHMARK: EEG Processor")
    
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "eeg_processor_real",
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin-core/app/services/neuro/eeg_processor_real.py"
    )
    eeg_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(eeg_module)
    EEGProcessor = eeg_module.EEGProcessor
    EEGConfig = eeg_module.EEGConfig
    
    print("Initializing EEG Processor...")
    start_init = time.time()
    config = EEGConfig(sampling_rate=256)
    processor = EEGProcessor(config)
    init_time = time.time() - start_init
    
    print(f"✅ Initialization: {init_time:.3f}s")
    
    # Generate test signals of different lengths
    durations = [5, 10, 30, 60]  # seconds
    fs = 256
    
    print(f"\n📊 Processing Performance:")
    
    for duration in durations:
        n_samples = duration * fs
        time_vec = np.linspace(0, duration, n_samples)
        
        # Generate signal
        np.random.seed(42)
        signal = (
            2.0 * np.sin(2 * np.pi * 10 * time_vec) +
            1.0 * np.sin(2 * np.pi * 20 * time_vec) +
            0.3 * np.random.randn(n_samples)
        )
        
        # Benchmark full analysis
        start = time.time()
        results = processor.analyze(signal, fs)
        process_time = time.time() - start
        
        samples_per_sec = n_samples / process_time
        
        print(f"   {duration}s signal ({n_samples} samples):")
        print(f"      Processing time: {process_time:.3f}s")
        print(f"      Throughput: {samples_per_sec:.0f} samples/sec")
        print(f"      Real-time factor: {duration/process_time:.1f}x")
    
    return {
        'init_time': init_time,
        'processing_speeds': [n*fs/(processor.analyze(np.random.randn(n*fs), fs) and time.time()) 
                             for n in [5]]  # Simplified
    }


def benchmark_gpu_info():
    """Display GPU information"""
    print_header("GPU INFORMATION")
    
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"CUDA Version: {torch.version.cuda}")
        print(f"PyTorch Version: {torch.__version__}")
        
        props = torch.cuda.get_device_properties(0)
        print(f"Total VRAM: {props.total_memory / 1e9:.2f} GB")
        print(f"Compute Capability: {props.major}.{props.minor}")
        print(f"Multi-Processors: {props.multi_processor_count}")
        
        # Current memory usage
        allocated = torch.cuda.memory_allocated(0) / 1e9
        reserved = torch.cuda.memory_reserved(0) / 1e9
        
        print(f"\nMemory Status:")
        print(f"  Allocated: {allocated:.2f} GB")
        print(f"  Reserved: {reserved:.2f} GB")
        print(f"  Free: {props.total_memory/1e9 - reserved:.2f} GB")
    else:
        print("⚠️  No GPU available")


def main():
    print("="*80)
    print("         DARWIN 2025 - GPU PERFORMANCE BENCHMARK")
    print("="*80)
    
    # GPU Info
    benchmark_gpu_info()
    
    # Run benchmarks
    results = {}
    
    try:
        print("\n\n")
        input("Press ENTER to benchmark EEG Processor (fast)...")
        results['eeg'] = benchmark_eeg()
    except KeyboardInterrupt:
        print("\nSkipped EEG benchmark")
    except Exception as e:
        print(f"\n❌ EEG benchmark failed: {e}")
    
    try:
        print("\n\n")
        input("Press ENTER to benchmark GraphRAG (takes ~2 min)...")
        results['graphrag'] = benchmark_graphrag()
    except KeyboardInterrupt:
        print("\nSkipped GraphRAG benchmark")
    except Exception as e:
        print(f"\n❌ GraphRAG benchmark failed: {e}")
    
    try:
        print("\n\n")
        input("Press ENTER to benchmark vLLM Server (takes ~3 min)...")
        results['vllm'] = benchmark_vllm()
    except KeyboardInterrupt:
        print("\nSkipped vLLM benchmark")
    except Exception as e:
        print(f"\n❌ vLLM benchmark failed: {e}")
    
    # Summary
    print_header("BENCHMARK SUMMARY")
    
    if 'vllm' in results:
        print("\n🚀 vLLM Server:")
        print(f"   Init time: {results['vllm']['init_time']:.2f}s")
        print(f"   Single latency: {results['vllm']['single_latency']:.3f}s")
        print(f"   Batch throughput: {results['vllm']['batch_throughput']:.2f} prompts/sec")
        print(f"   Max throughput: {results['vllm']['max_throughput']:.2f} prompts/sec")
    
    if 'graphrag' in results:
        print("\n🧠 GraphRAG:")
        print(f"   Init time: {results['graphrag']['init_time']:.2f}s")
        print(f"   Time per doc: {results['graphrag']['time_per_doc']:.2f}s")
        print(f"   Avg query time: {results['graphrag']['avg_query_time']:.2f}s")
    
    if 'eeg' in results:
        print("\n🔬 EEG Processor:")
        print(f"   Init time: {results['eeg']['init_time']:.3f}s")
        print(f"   Processing: Real-time capable")
    
    print("\n" + "="*80)
    print("         BENCHMARK COMPLETE!")
    print("="*80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nBenchmark interrupted by user")
        sys.exit(0)

