"""
DARWIN RAG Metrics Dashboard

Simple Streamlit dashboard for visualizing RAG metrics and performance.

Metrics displayed:
- Latency over time (p50, p95, p99)
- Cache hit rates (embedding, semantic)
- Quality metrics (NDCG@5, Recall@5, MRR)
- A/B test results

Usage:
    streamlit run scripts/dashboard.py
    
Dependencies:
    pip install streamlit plotly pandas
"""

try:
    import streamlit as st
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from pathlib import Path
    import json
    from datetime import datetime, timedelta
    STREAMLIT_AVAILABLE = True
except ImportError:
    STREAMLIT_AVAILABLE = False
    print("⚠️  Streamlit not installed. Install with: pip install streamlit plotly")


def load_benchmark_results(results_dir: str = "benchmarks/results") -> pd.DataFrame:
    """
    Load benchmark results from JSON files.
    
    Args:
        results_dir: Directory containing benchmark results
    
    Returns:
        DataFrame with all benchmark results
    """
    results_path = Path(results_dir)
    if not results_path.exists():
        st.warning(f"Results directory not found: {results_dir}")
        return pd.DataFrame()
    
    data = []
    
    for json_file in results_path.glob("*.json"):
        try:
            with open(json_file, 'r') as f:
                result = json.load(f)
            
            data.append({
                'config': result['config_name'],
                'timestamp': datetime.fromtimestamp(result['timestamp']),
                'p50_ms': result['latency']['p50_ms'],
                'p95_ms': result['latency']['p95_ms'],
                'p99_ms': result['latency']['p99_ms'],
                'mean_ms': result['latency']['mean_ms'],
                'ndcg_at_5': result['quality']['ndcg_at_5'],
                'mrr': result['quality']['mrr'],
                'recall_at_5': result['quality']['recall_at_5'],
                'emb_cache_hit_rate': result['cache']['embedding_cache_hit_rate'],
                'sem_cache_hit_rate': result['cache']['semantic_cache_hit_rate'],
            })
        except Exception as e:
            st.warning(f"Failed to load {json_file.name}: {e}")
    
    return pd.DataFrame(data)


def load_ab_test_results(results_dir: str = "benchmarks/ab_results") -> dict:
    """
    Load A/B test results from JSONL files.
    
    Args:
        results_dir: Directory containing A/B test results
    
    Returns:
        Dictionary of test_name -> DataFrame
    """
    results_path = Path(results_dir)
    if not results_path.exists():
        st.warning(f"A/B results directory not found: {results_dir}")
        return {}
    
    tests = {}
    
    for jsonl_file in results_path.glob("*.jsonl"):
        test_name = jsonl_file.stem
        data = []
        
        try:
            with open(jsonl_file, 'r') as f:
                for line in f:
                    result = json.loads(line)
                    result['timestamp_dt'] = datetime.fromtimestamp(result['timestamp'])
                    data.append(result)
            
            tests[test_name] = pd.DataFrame(data)
        except Exception as e:
            st.warning(f"Failed to load {jsonl_file.name}: {e}")
    
    return tests


def main():
    """Main dashboard"""
    
    if not STREAMLIT_AVAILABLE:
        print("❌ Streamlit not available. Install with: pip install streamlit plotly")
        return
    
    st.set_page_config(
        page_title="DARWIN RAG Metrics",
        page_icon="🧠",
        layout="wide"
    )
    
    st.title("🧠 DARWIN RAG Metrics Dashboard")
    st.markdown("Real-time metrics and performance monitoring for DARWIN semantic memory")
    
    # Load data
    benchmark_df = load_benchmark_results()
    ab_tests = load_ab_test_results()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select View",
        ["Overview", "Latency Metrics", "Quality Metrics", "Cache Performance", "A/B Tests"]
    )
    
    if page == "Overview":
        show_overview(benchmark_df)
    elif page == "Latency Metrics":
        show_latency_metrics(benchmark_df)
    elif page == "Quality Metrics":
        show_quality_metrics(benchmark_df)
    elif page == "Cache Performance":
        show_cache_metrics(benchmark_df)
    elif page == "A/B Tests":
        show_ab_tests(ab_tests)


def show_overview(df: pd.DataFrame):
    """Show overview dashboard"""
    st.header("📊 System Overview")
    
    if df.empty:
        st.info("No benchmark data available. Run benchmarks first!")
        st.code("python benchmarks/benchmark_rag.py")
        return
    
    # Latest metrics
    latest = df.sort_values('timestamp').iloc[-1]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "P95 Latency",
            f"{latest['p95_ms']:.0f}ms",
            delta=None
        )
    
    with col2:
        st.metric(
            "NDCG@5",
            f"{latest['ndcg_at_5']:.3f}",
            delta=None
        )
    
    with col3:
        st.metric(
            "Embedding Cache",
            f"{latest['emb_cache_hit_rate']:.0%}",
            delta=None
        )
    
    with col4:
        st.metric(
            "Semantic Cache",
            f"{latest['sem_cache_hit_rate']:.0%}",
            delta=None
        )
    
    # Configuration comparison
    st.subheader("Configuration Comparison")
    
    comparison_df = df[['config', 'p95_ms', 'ndcg_at_5', 'emb_cache_hit_rate']].copy()
    comparison_df.columns = ['Config', 'P95 Latency (ms)', 'NDCG@5', 'Cache Hit Rate']
    
    st.dataframe(comparison_df, use_container_width=True)


def show_latency_metrics(df: pd.DataFrame):
    """Show latency metrics"""
    st.header("⚡ Latency Metrics")
    
    if df.empty:
        st.info("No latency data available.")
        return
    
    # Latency over time
    fig = px.line(
        df,
        x='timestamp',
        y=['p50_ms', 'p95_ms', 'p99_ms'],
        title='Latency Over Time',
        labels={'value': 'Latency (ms)', 'timestamp': 'Time', 'variable': 'Percentile'},
        color_discrete_map={'p50_ms': '#00CC96', 'p95_ms': '#636EFA', 'p99_ms': '#EF553B'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Latency by configuration
    fig2 = go.Figure()
    
    for config in df['config'].unique():
        config_data = df[df['config'] == config]
        fig2.add_trace(go.Bar(
            name=config,
            x=['P50', 'P95', 'P99', 'Mean'],
            y=[
                config_data['p50_ms'].mean(),
                config_data['p95_ms'].mean(),
                config_data['p99_ms'].mean(),
                config_data['mean_ms'].mean()
            ]
        ))
    
    fig2.update_layout(
        title='Latency by Configuration',
        xaxis_title='Metric',
        yaxis_title='Latency (ms)',
        barmode='group'
    )
    
    st.plotly_chart(fig2, use_container_width=True)


def show_quality_metrics(df: pd.DataFrame):
    """Show quality metrics"""
    st.header("✨ Quality Metrics")
    
    if df.empty:
        st.info("No quality data available.")
        return
    
    # Quality metrics by configuration
    fig = go.Figure()
    
    metrics = ['ndcg_at_5', 'mrr', 'recall_at_5']
    metric_names = ['NDCG@5', 'MRR', 'Recall@5']
    
    for config in df['config'].unique():
        config_data = df[df['config'] == config]
        fig.add_trace(go.Bar(
            name=config,
            x=metric_names,
            y=[config_data[m].mean() for m in metrics]
        ))
    
    fig.update_layout(
        title='Quality Metrics by Configuration',
        xaxis_title='Metric',
        yaxis_title='Score',
        barmode='group'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Quality over time
    fig2 = px.line(
        df,
        x='timestamp',
        y=['ndcg_at_5', 'mrr', 'recall_at_5'],
        title='Quality Metrics Over Time',
        labels={'value': 'Score', 'timestamp': 'Time', 'variable': 'Metric'}
    )
    
    st.plotly_chart(fig2, use_container_width=True)


def show_cache_metrics(df: pd.DataFrame):
    """Show cache performance"""
    st.header("💾 Cache Performance")
    
    if df.empty:
        st.info("No cache data available.")
        return
    
    # Cache hit rates
    fig = px.line(
        df,
        x='timestamp',
        y=['emb_cache_hit_rate', 'sem_cache_hit_rate'],
        title='Cache Hit Rates Over Time',
        labels={'value': 'Hit Rate', 'timestamp': 'Time', 'variable': 'Cache Type'},
        color_discrete_map={'emb_cache_hit_rate': '#00CC96', 'sem_cache_hit_rate': '#636EFA'}
    )
    
    fig.update_yaxis(tickformat=".0%")
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Cache hit rates by configuration
    fig2 = go.Figure()
    
    for config in df['config'].unique():
        config_data = df[df['config'] == config]
        fig2.add_trace(go.Bar(
            name=config,
            x=['Embedding Cache', 'Semantic Cache'],
            y=[
                config_data['emb_cache_hit_rate'].mean(),
                config_data['sem_cache_hit_rate'].mean()
            ]
        ))
    
    fig2.update_layout(
        title='Cache Hit Rates by Configuration',
        xaxis_title='Cache Type',
        yaxis_title='Hit Rate',
        barmode='group',
        yaxis_tickformat=".0%"
    )
    
    st.plotly_chart(fig2, use_container_width=True)


def show_ab_tests(ab_tests: dict):
    """Show A/B test results"""
    st.header("🧪 A/B Tests")
    
    if not ab_tests:
        st.info("No A/B test data available.")
        return
    
    # Test selector
    test_name = st.selectbox("Select Test", list(ab_tests.keys()))
    
    if test_name:
        df = ab_tests[test_name]
        
        # Summary statistics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Control Group")
            control = df[df['variant'] == 'control']
            st.metric("Sample Size", len(control))
            st.metric("Mean Latency", f"{control['latency_ms'].mean():.2f}ms")
            st.metric("Success Rate", f"{control['success'].mean():.1%}")
        
        with col2:
            st.subheader("Treatment Group")
            treatment = df[df['variant'] == 'treatment']
            st.metric("Sample Size", len(treatment))
            st.metric("Mean Latency", f"{treatment['latency_ms'].mean():.2f}ms")
            st.metric("Success Rate", f"{treatment['success'].mean():.1%}")
        
        # Latency distribution
        fig = go.Figure()
        
        fig.add_trace(go.Histogram(
            x=control['latency_ms'],
            name='Control',
            opacity=0.75
        ))
        
        fig.add_trace(go.Histogram(
            x=treatment['latency_ms'],
            name='Treatment',
            opacity=0.75
        ))
        
        fig.update_layout(
            title='Latency Distribution',
            xaxis_title='Latency (ms)',
            yaxis_title='Count',
            barmode='overlay'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Latency over time
        fig2 = px.scatter(
            df,
            x='timestamp_dt',
            y='latency_ms',
            color='variant',
            title='Latency Over Time',
            labels={'timestamp_dt': 'Time', 'latency_ms': 'Latency (ms)', 'variant': 'Variant'}
        )
        
        st.plotly_chart(fig2, use_container_width=True)


if __name__ == "__main__":
    main()



