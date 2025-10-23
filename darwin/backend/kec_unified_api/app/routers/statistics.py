"""
API Endpoints for Robust Statistical Suite
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from typing import Optional, List, Dict, Any
import tempfile
import os
import json
from datetime import datetime
from pathlib import Path

from ..statistics import RobustDataLoader, ComprehensiveStatistics, MetaAnalysis, StatisticalVisualizations
from ..models import BaseResponse

router = APIRouter(prefix="/api/v1/statistics", tags=["Statistical Analysis"])

# Global data cache (in production, use Redis or database)
data_cache = {}

@router.post("/upload-data", response_model=BaseResponse, summary="Upload Data File")
async def upload_data(
    file: UploadFile = File(...),
    sheet_name: Optional[str] = Form(None)
):
    """
    Upload CSV, Excel, or other data files for analysis.
    
    Returns: data_id, summary statistics, column info
    """
    try:
        loader = RobustDataLoader()
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        try:
            # Load data
            df = loader.load(tmp_path, sheet_name=sheet_name)
            
            # Generate unique data_id and cache
            data_id = f"data_{datetime.now().timestamp()}"
            data_cache[data_id] = df
            
            # Summary
            stats = ComprehensiveStatistics()
            summary = stats.descriptive_summary(df)
            
            return BaseResponse(
                success=True,
                data={
                    "data_id": data_id,
                    "filename": file.filename,
                    "shape": df.shape,
                    "columns": df.columns.tolist(),
                    "dtypes": df.dtypes.astype(str).to_dict(),
                    "summary_statistics": summary,
                    "preview": df.head(10).to_dict(orient='records'),
                    "loading_stats": loader.get_loading_stats()
                },
                message="Data uploaded and processed successfully"
            )
        
        finally:
            os.unlink(tmp_path)
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to process file: {str(e)}")

@router.post("/analyze/descriptive", response_model=BaseResponse, summary="Descriptive Statistics")
async def descriptive_analysis(
    data_id: str,
    group_by: Optional[str] = None
):
    """Full descriptive statistical analysis"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        stats = ComprehensiveStatistics()
        results = stats.descriptive_summary(df, group_by=group_by)
        
        return BaseResponse(
            success=True,
            data=results,
            message="Descriptive analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/analyze/t-test", response_model=BaseResponse, summary="T-Test")
async def t_test_analysis(
    data_id: str,
    group_col: str,
    value_col: str,
    paired: bool = False,
    alternative: str = "two-sided"
):
    """Independent or paired t-test"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        # Prepare groups
        groups = df.groupby(group_col)[value_col].apply(lambda x: x.dropna().values)
        
        if len(groups) != 2:
            raise HTTPException(status_code=400, detail="T-test requires exactly 2 groups")
        
        group1, group2 = groups.iloc[0], groups.iloc[1]
        
        if len(group1) < 2 or len(group2) < 2:
            raise HTTPException(status_code=400, detail="Each group must have at least 2 observations")
        
        stats = ComprehensiveStatistics()
        results = stats.t_test(group1, group2, paired=paired, alternative=alternative)
        
        return BaseResponse(
            success=True,
            data=results,
            message="T-test analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"T-test failed: {str(e)}")

@router.post("/analyze/anova", response_model=BaseResponse, summary="ANOVA")
async def anova_analysis(
    data_id: str,
    group_col: str,
    value_col: str,
    post_hoc: bool = True
):
    """One-way ANOVA with post-hoc tests"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        # Prepare groups
        groups = [group.dropna().values for name, group in df.groupby(group_col)[value_col]]
        
        if len(groups) < 2:
            raise HTTPException(status_code=400, detail="ANOVA requires at least 2 groups")
        
        # Check minimum group sizes
        if any(len(g) < 2 for g in groups):
            raise HTTPException(status_code=400, detail="Each group must have at least 2 observations")
        
        stats = ComprehensiveStatistics()
        results = stats.anova(*groups, post_hoc=post_hoc)
        
        return BaseResponse(
            success=True,
            data=results,
            message="ANOVA analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ANOVA failed: {str(e)}")

@router.post("/analyze/correlation", response_model=BaseResponse, summary="Correlation Analysis")
async def correlation_analysis(
    data_id: str,
    method: str = "pearson"
):
    """Correlation matrix with p-values"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        if method not in ["pearson", "spearman", "kendall"]:
            raise HTTPException(status_code=400, detail="Method must be 'pearson', 'spearman', or 'kendall'")
        
        stats = ComprehensiveStatistics()
        results = stats.correlation_matrix(df, method=method)
        
        return BaseResponse(
            success=True,
            data=results,
            message="Correlation analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Correlation analysis failed: {str(e)}")

@router.post("/analyze/regression", response_model=BaseResponse, summary="Linear Regression")
async def regression_analysis(
    data_id: str,
    target_col: str,
    predictor_cols: List[str]
):
    """Multiple linear regression"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        # Validate columns
        missing_cols = [col for col in [target_col] + predictor_cols if col not in df.columns]
        if missing_cols:
            raise HTTPException(status_code=400, detail=f"Columns not found: {missing_cols}")
        
        X = df[predictor_cols]
        y = df[target_col]
        
        # Check for sufficient data
        if len(X.dropna()) < len(predictor_cols) + 1:
            raise HTTPException(status_code=400, detail="Insufficient data for regression analysis")
        
        stats = ComprehensiveStatistics()
        results = stats.linear_regression(X, y)
        
        return BaseResponse(
            success=True,
            data=results,
            message="Regression analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Regression analysis failed: {str(e)}")

@router.post("/analyze/power", response_model=BaseResponse, summary="Power Analysis")
async def power_analysis(
    effect_size: float,
    sample_size: int,
    alpha: float = 0.05,
    test_type: str = "two_sample"
):
    """Statistical power analysis"""
    try:
        if test_type not in ["two_sample", "paired", "anova"]:
            raise HTTPException(status_code=400, detail="Test type must be 'two_sample', 'paired', or 'anova'")
        
        if alpha <= 0 or alpha >= 1:
            raise HTTPException(status_code=400, detail="Alpha must be between 0 and 1")
        
        if sample_size < 2:
            raise HTTPException(status_code=400, detail="Sample size must be at least 2")
        
        stats = ComprehensiveStatistics()
        results = stats.power_analysis(effect_size, sample_size, alpha, test_type)
        
        return BaseResponse(
            success=True,
            data=results,
            message="Power analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Power analysis failed: {str(e)}")

@router.post("/analyze/nonparametric", response_model=BaseResponse, summary="Non-parametric Tests")
async def nonparametric_analysis(
    data_id: str,
    test_type: str,
    group_col: str,
    value_col: str
):
    """Non-parametric statistical tests"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        if test_type not in ["mann_whitney", "kruskal_wallis", "wilcoxon"]:
            raise HTTPException(status_code=400, detail="Test type must be 'mann_whitney', 'kruskal_wallis', or 'wilcoxon'")
        
        stats = ComprehensiveStatistics()
        
        if test_type == "mann_whitney":
            groups = df.groupby(group_col)[value_col].apply(lambda x: x.dropna().values)
            if len(groups) != 2:
                raise HTTPException(status_code=400, detail="Mann-Whitney U test requires exactly 2 groups")
            group1, group2 = groups.iloc[0], groups.iloc[1]
            results = stats.mann_whitney_u(group1, group2)
            
        elif test_type == "kruskal_wallis":
            groups = [group.dropna().values for name, group in df.groupby(group_col)[value_col]]
            if len(groups) < 2:
                raise HTTPException(status_code=400, detail="Kruskal-Wallis test requires at least 2 groups")
            results = stats.kruskal_wallis(*groups)
            
        elif test_type == "wilcoxon":
            groups = df.groupby(group_col)[value_col].apply(lambda x: x.dropna().values)
            if len(groups) != 2:
                raise HTTPException(status_code=400, detail="Wilcoxon signed-rank test requires exactly 2 groups")
            group1, group2 = groups.iloc[0], groups.iloc[1]
            if len(group1) != len(group2):
                raise HTTPException(status_code=400, detail="Wilcoxon signed-rank test requires paired data")
            results = stats.wilcoxon_signed_rank(group1, group2)
        
        return BaseResponse(
            success=True,
            data=results,
            message=f"{test_type} analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Non-parametric analysis failed: {str(e)}")

@router.post("/meta-analysis/fixed-effects", response_model=BaseResponse, summary="Fixed-Effects Meta-Analysis")
async def fixed_effects_meta(
    effect_sizes: List[float],
    standard_errors: List[float]
):
    """Fixed-effects meta-analysis"""
    try:
        if len(effect_sizes) != len(standard_errors):
            raise HTTPException(status_code=400, detail="Effect sizes and standard errors must have the same length")
        
        if len(effect_sizes) < 2:
            raise HTTPException(status_code=400, detail="Need at least 2 studies for meta-analysis")
        
        meta = MetaAnalysis()
        results = meta.fixed_effects_model(effect_sizes, standard_errors)
        
        return BaseResponse(
            success=True,
            data=results,
            message="Fixed-effects meta-analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Meta-analysis failed: {str(e)}")

@router.post("/meta-analysis/random-effects", response_model=BaseResponse, summary="Random-Effects Meta-Analysis")
async def random_effects_meta(
    effect_sizes: List[float],
    standard_errors: List[float]
):
    """Random-effects meta-analysis"""
    try:
        if len(effect_sizes) != len(standard_errors):
            raise HTTPException(status_code=400, detail="Effect sizes and standard errors must have the same length")
        
        if len(effect_sizes) < 2:
            raise HTTPException(status_code=400, detail="Need at least 2 studies for meta-analysis")
        
        meta = MetaAnalysis()
        results = meta.random_effects_model(effect_sizes, standard_errors)
        
        return BaseResponse(
            success=True,
            data=results,
            message="Random-effects meta-analysis completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Meta-analysis failed: {str(e)}")

@router.post("/meta-analysis/publication-bias", response_model=BaseResponse, summary="Publication Bias Tests")
async def publication_bias_tests(
    effect_sizes: List[float],
    standard_errors: List[float]
):
    """Test for publication bias"""
    try:
        if len(effect_sizes) != len(standard_errors):
            raise HTTPException(status_code=400, detail="Effect sizes and standard errors must have the same length")
        
        if len(effect_sizes) < 3:
            raise HTTPException(status_code=400, detail="Need at least 3 studies for publication bias tests")
        
        meta = MetaAnalysis()
        results = meta.publication_bias_tests(effect_sizes, standard_errors)
        
        return BaseResponse(
            success=True,
            data=results,
            message="Publication bias tests completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Publication bias tests failed: {str(e)}")

@router.post("/visualize/forest-plot", response_model=BaseResponse, summary="Generate Forest Plot")
async def generate_forest_plot(
    studies: List[Dict],
    output_filename: str = "forest_plot.png"
):
    """Generate publication-quality forest plot"""
    try:
        if not studies:
            raise HTTPException(status_code=400, detail="No studies provided")
        
        # Validate study data
        required_fields = ['name', 'effect_size', 'ci_lower', 'ci_upper']
        for i, study in enumerate(studies):
            missing_fields = [field for field in required_fields if field not in study]
            if missing_fields:
                raise HTTPException(status_code=400, detail=f"Study {i} missing fields: {missing_fields}")
        
        viz = StatisticalVisualizations()
        output_dir = viz.create_output_directory()
        output_path = output_dir / output_filename
        
        viz.forest_plot(studies, str(output_path))
        
        return BaseResponse(
            success=True,
            data={
                "plot_path": str(output_path),
                "download_url": f"/api/v1/statistics/download/{output_filename}"
            },
            message="Forest plot generated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Forest plot generation failed: {str(e)}")

@router.post("/visualize/correlation-heatmap", response_model=BaseResponse, summary="Generate Correlation Heatmap")
async def generate_correlation_heatmap(
    data_id: str,
    method: str = "pearson",
    output_filename: str = "correlation_heatmap.png"
):
    """Generate correlation heatmap"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        stats = ComprehensiveStatistics()
        corr_results = stats.correlation_matrix(df, method=method)
        
        # Convert back to DataFrames for plotting
        corr_matrix = pd.DataFrame(corr_results['correlation_matrix'])
        p_values = pd.DataFrame(corr_results['p_values'])
        
        viz = StatisticalVisualizations()
        output_dir = viz.create_output_directory()
        output_path = output_dir / output_filename
        
        viz.correlation_heatmap(corr_matrix, p_values, str(output_path))
        
        return BaseResponse(
            success=True,
            data={
                "plot_path": str(output_path),
                "download_url": f"/api/v1/statistics/download/{output_filename}",
                "correlation_data": corr_results
            },
            message="Correlation heatmap generated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Correlation heatmap generation failed: {str(e)}")

@router.get("/data/{data_id}/summary", response_model=BaseResponse, summary="Get Data Summary")
async def get_data_summary(data_id: str):
    """Get summary information about uploaded data"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        loader = RobustDataLoader()
        summary = loader.get_data_summary(df)
        
        return BaseResponse(
            success=True,
            data=summary,
            message="Data summary retrieved successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get data summary: {str(e)}")

@router.get("/data/{data_id}/validate/{analysis_type}", response_model=BaseResponse, summary="Validate Data for Analysis")
async def validate_data_for_analysis(data_id: str, analysis_type: str):
    """Validate data suitability for specific analysis types"""
    df = data_cache.get(data_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Data not found")
    
    try:
        if analysis_type not in ["t_test", "anova", "correlation", "regression"]:
            raise HTTPException(status_code=400, detail="Analysis type must be 't_test', 'anova', 'correlation', or 'regression'")
        
        loader = RobustDataLoader()
        validation = loader.validate_for_analysis(df, analysis_type)
        
        return BaseResponse(
            success=True,
            data=validation,
            message="Data validation completed"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data validation failed: {str(e)}")

@router.get("/cache/status", response_model=BaseResponse, summary="Get Cache Status")
async def get_cache_status():
    """Get status of data cache"""
    return BaseResponse(
        success=True,
        data={
            "cached_datasets": len(data_cache),
            "dataset_ids": list(data_cache.keys()),
            "total_memory_usage": sum(df.memory_usage(deep=True).sum() for df in data_cache.values())
        },
        message="Cache status retrieved successfully"
    )

@router.delete("/cache/{data_id}", response_model=BaseResponse, summary="Clear Data from Cache")
async def clear_data_from_cache(data_id: str):
    """Remove data from cache"""
    if data_id not in data_cache:
        raise HTTPException(status_code=404, detail="Data not found in cache")
    
    del data_cache[data_id]
    
    return BaseResponse(
        success=True,
        data={"removed_data_id": data_id},
        message="Data removed from cache successfully"
    )
