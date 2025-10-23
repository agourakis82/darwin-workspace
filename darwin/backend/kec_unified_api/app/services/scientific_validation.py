"""
Scientific Validation Service

Este serviço implementa ferramentas de validação científica para o DARWIN.
"""

import logging
import time
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, List, Tuple, Union
from enum import Enum
import json
import os
from datetime import datetime

# Configuração de logging
logger = logging.getLogger("DARWIN.VALIDATION")

# Tentar importar bibliotecas estatísticas
try:
    import scipy.stats as stats
    from scipy.stats import shapiro, levene, ttest_ind, mannwhitneyu, f_oneway, kruskal
    from scipy.stats import pearsonr, spearmanr, kendalltau
    from scipy.stats import chi2_contingency
    from statsmodels.stats.multicomp import pairwise_tukeyhsd
    from statsmodels.stats.power import TTestIndPower, tt_ind_solve_power
    from statsmodels.stats.proportion import proportion_confint
    from statsmodels.stats.multitest import multipletests
    HAS_STATS = True
    logger.info("✅ Bibliotecas estatísticas importadas com sucesso")
except ImportError:
    HAS_STATS = False
    logger.error("❌ Falha ao importar bibliotecas estatísticas")

# Classes auxiliares
class TestType(str, Enum):
    """Tipos de testes estatísticos."""
    TTEST = "ttest"
    MANNWHITNEY = "mannwhitney"
    ANOVA = "anova"
    KRUSKAL = "kruskal"
    PEARSON = "pearson"
    SPEARMAN = "spearman"
    KENDALL = "kendall"
    CHI2 = "chi2"
    PROPORTION = "proportion"
    SHAPIRO = "shapiro"
    LEVENE = "levene"
    CUSTOM = "custom"

class EffectSizeType(str, Enum):
    """Tipos de tamanho de efeito."""
    COHENS_D = "cohens_d"
    HEDGES_G = "hedges_g"
    GLASS_DELTA = "glass_delta"
    ODDS_RATIO = "odds_ratio"
    RISK_RATIO = "risk_ratio"
    PEARSONS_R = "pearsons_r"
    SPEARMANS_RHO = "spearmans_rho"
    KENDALLS_TAU = "kendalls_tau"
    ETA_SQUARED = "eta_squared"
    PARTIAL_ETA_SQUARED = "partial_eta_squared"
    OMEGA_SQUARED = "omega_squared"
    CRAMERS_V = "cramers_v"
    PHI = "phi"

class ValidationLevel(str, Enum):
    """Níveis de validação científica."""
    BASIC = "basic"
    STANDARD = "standard"
    RIGOROUS = "rigorous"
    PUBLICATION = "publication"
    Q1_NATURE = "q1_nature"

class ScientificValidationService:
    """Serviço de validação científica."""
    
    def __init__(self):
        self.stats_available = HAS_STATS
        
        # Diretório para armazenar resultados de validação
        self.results_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "validation_results"
        )
        
        # Criar diretório se não existir
        os.makedirs(self.results_dir, exist_ok=True)
    
    def is_available(self) -> bool:
        """Verifica se o serviço está disponível."""
        return self.stats_available
    
    def test_normality(self, data: np.ndarray) -> Dict[str, Any]:
        """
        Testa a normalidade dos dados usando o teste de Shapiro-Wilk.
        
        Args:
            data: Array NumPy com os dados
            
        Returns:
            Dict com resultados do teste
        """
        if not self.stats_available:
            return {"error": "Statistical libraries not available"}
        
        try:
            # Teste de Shapiro-Wilk
            stat, p_value = shapiro(data)
            
            # Interpretar resultado
            alpha = 0.05
            is_normal = p_value > alpha
            
            return {
                "test": "shapiro",
                "statistic": float(stat),
                "p_value": float(p_value),
                "is_normal": is_normal,
                "interpretation": "Data appears to be normally distributed" if is_normal else "Data does not appear to be normally distributed"
            }
        except Exception as e:
            logger.error(f"Erro no teste de normalidade: {e}")
            return {"error": str(e)}
    
    def test_homogeneity(self, *args: np.ndarray) -> Dict[str, Any]:
        """
        Testa a homogeneidade de variância usando o teste de Levene.
        
        Args:
            *args: Arrays NumPy com os dados
            
        Returns:
            Dict com resultados do teste
        """
        if not self.stats_available:
            return {"error": "Statistical libraries not available"}
        
        try:
            # Teste de Levene
            stat, p_value = levene(*args)
            
            # Interpretar resultado
            alpha = 0.05
            is_homogeneous = p_value > alpha
            
            return {
                "test": "levene",
                "statistic": float(stat),
                "p_value": float(p_value),
                "is_homogeneous": is_homogeneous,
                "interpretation": "Variances appear to be homogeneous" if is_homogeneous else "Variances do not appear to be homogeneous"
            }
        except Exception as e:
            logger.error(f"Erro no teste de homogeneidade: {e}")
            return {"error": str(e)}
    
    def compare_means(
        self,
        group1: np.ndarray,
        group2: np.ndarray,
        test_type: TestType = TestType.TTEST,
        equal_var: bool = True,
        alternative: str = "two-sided"
    ) -> Dict[str, Any]:
        """
        Compara médias de dois grupos.
        
        Args:
            group1: Array NumPy com dados do grupo 1
            group2: Array NumPy com dados do grupo 2
            test_type: Tipo de teste (ttest ou mannwhitney)
            equal_var: Assumir variâncias iguais (para t-test)
            alternative: Hipótese alternativa ("two-sided", "less", "greater")
            
        Returns:
            Dict com resultados do teste
        """
        if not self.stats_available:
            return {"error": "Statistical libraries not available"}
        
        try:
            # Verificar tipo de teste
            if test_type == TestType.TTEST:
                # Teste t de Student
                stat, p_value = ttest_ind(group1, group2, equal_var=equal_var, alternative=alternative)
                test_name = "Student's t-test" if equal_var else "Welch's t-test"
            elif test_type == TestType.MANNWHITNEY:
                # Teste U de Mann-Whitney
                stat, p_value = mannwhitneyu(group1, group2, alternative=alternative)
                test_name = "Mann-Whitney U test"
            else:
                return {"error": f"Invalid test type: {test_type}"}
            
            # Calcular tamanho do efeito (Cohen's d)
            mean1, mean2 = np.mean(group1), np.mean(group2)
            std1, std2 = np.std(group1, ddof=1), np.std(group2, ddof=1)
            n1, n2 = len(group1), len(group2)
            
            # Pooled standard deviation
            pooled_std = np.sqrt(((n1 - 1) * std1**2 + (n2 - 1) * std2**2) / (n1 + n2 - 2))
            
            # Cohen's d
            cohens_d = (mean1 - mean2) / pooled_std
            
            # Hedges' g (correção para amostras pequenas)
            correction = 1 - 3 / (4 * (n1 + n2 - 2) - 1)
            hedges_g = cohens_d * correction
            
            # Interpretar resultado
            alpha = 0.05
            significant = p_value < alpha
            
            # Interpretar tamanho do efeito
            effect_size_interpretation = "negligible"
            if abs(cohens_d) >= 0.2:
                effect_size_interpretation = "small"
            if abs(cohens_d) >= 0.5:
                effect_size_interpretation = "medium"
            if abs(cohens_d) >= 0.8:
                effect_size_interpretation = "large"
            if abs(cohens_d) >= 1.2:
                effect_size_interpretation = "very large"
            
            # Calcular intervalo de confiança para a diferença de médias
            # Método simplificado para t-test
            if test_type == TestType.TTEST:
                se = pooled_std * np.sqrt(1/n1 + 1/n2)
                t_critical = stats.t.ppf(0.975, n1 + n2 - 2)
                margin = t_critical * se
                ci_lower = mean1 - mean2 - margin
                ci_upper = mean1 - mean2 + margin
            else:
                # Para Mann-Whitney, não calculamos CI da diferença de médias
                ci_lower = None
                ci_upper = None
            
            # Calcular poder estatístico
            effect_size = abs(cohens_d)
            power = tt_ind_solve_power(
                effect_size=effect_size,
                nobs1=n1,
                ratio=n2/n1,
                alpha=0.05,
                alternative=alternative
            )
            
            return {
                "test": test_name,
                "statistic": float(stat),
                "p_value": float(p_value),
                "significant": significant,
                "mean_difference": float(mean1 - mean2),
                "confidence_interval": {
                    "lower": float(ci_lower) if ci_lower is not None else None,
                    "upper": float(ci_upper) if ci_upper is not None else None,
                    "level": 0.95
                },
                "effect_size": {
                    "cohens_d": float(cohens_d),
                    "hedges_g": float(hedges_g),
                    "interpretation": effect_size_interpretation
                },
                "power_analysis": {
                    "power": float(power),
                    "alpha": 0.05,
                    "effect_size": float(effect_size),
                    "n1": int(n1),
                    "n2": int(n2)
                },
                "group_stats": {
                    "group1": {
                        "n": int(n1),
                        "mean": float(mean1),
                        "std": float(std1)
                    },
                    "group2": {
                        "n": int(n2),
                        "mean": float(mean2),
                        "std": float(std2)
                    }
                },
                "interpretation": f"The difference is {'statistically significant' if significant else 'not statistically significant'} (p={p_value:.4f})"
            }
        except Exception as e:
            logger.error(f"Erro na comparação de médias: {e}")
            return {"error": str(e)}
    
    def correlation_analysis(
        self,
        x: np.ndarray,
        y: np.ndarray,
        method: str = "pearson"
    ) -> Dict[str, Any]:
        """
        Realiza análise de correlação entre duas variáveis.
        
        Args:
            x: Array NumPy com dados da variável x
            y: Array NumPy com dados da variável y
            method: Método de correlação ("pearson", "spearman", "kendall")
            
        Returns:
            Dict com resultados da análise
        """
        if not self.stats_available:
            return {"error": "Statistical libraries not available"}
        
        try:
            # Verificar método
            if method == "pearson":
                corr, p_value = pearsonr(x, y)
                method_name = "Pearson's r"
            elif method == "spearman":
                corr, p_value = spearmanr(x, y)
                method_name = "Spearman's rho"
            elif method == "kendall":
                corr, p_value = kendalltau(x, y)
                method_name = "Kendall's tau"
            else:
                return {"error": f"Invalid correlation method: {method}"}
            
            # Interpretar resultado
            alpha = 0.05
            significant = p_value < alpha
            
            # Interpretar força da correlação
            strength = "negligible"
            if abs(corr) >= 0.1:
                strength = "weak"
            if abs(corr) >= 0.3:
                strength = "moderate"
            if abs(corr) >= 0.5:
                strength = "strong"
            if abs(corr) >= 0.7:
                strength = "very strong"
            if abs(corr) >= 0.9:
                strength = "near perfect"
            
            # Direção da correlação
            direction = "positive" if corr > 0 else "negative" if corr < 0 else "none"
            
            return {
                "method": method_name,
                "coefficient": float(corr),
                "p_value": float(p_value),
                "significant": significant,
                "strength": strength,
                "direction": direction,
                "interpretation": f"The correlation is {strength} and {direction} (r={corr:.4f}, p={p_value:.4f})"
            }
        except Exception as e:
            logger.error(f"Erro na análise de correlação: {e}")
            return {"error": str(e)}
    
    def multiple_testing_correction(
        self,
        p_values: List[float],
        method: str = "fdr_bh",
        alpha: float = 0.05
    ) -> Dict[str, Any]:
        """
        Aplica correção para múltiplos testes.
        
        Args:
            p_values: Lista de p-values
            method: Método de correção ("bonferroni", "fdr_bh", "fdr_by", "holm")
            alpha: Nível de significância
            
        Returns:
            Dict com resultados da correção
        """
        if not self.stats_available:
            return {"error": "Statistical libraries not available"}
        
        try:
            # Aplicar correção
            reject, p_adjusted, _, _ = multipletests(p_values, alpha=alpha, method=method)
            
            # Criar resultados
            results = []
            for i, (orig_p, adj_p, rej) in enumerate(zip(p_values, p_adjusted, reject)):
                results.append({
                    "test_index": i,
                    "original_p": float(orig_p),
                    "adjusted_p": float(adj_p),
                    "reject_null": bool(rej)
                })
            
            return {
                "method": method,
                "alpha": alpha,
                "n_tests": len(p_values),
                "n_significant": int(np.sum(reject)),
                "results": results
            }
        except Exception as e:
            logger.error(f"Erro na correção para múltiplos testes: {e}")
            return {"error": str(e)}
    
    def validate_dataset(
        self,
        data: pd.DataFrame,
        target_column: str,
        group_column: Optional[str] = None,
        numeric_columns: Optional[List[str]] = None,
        categorical_columns: Optional[List[str]] = None,
        level: ValidationLevel = ValidationLevel.STANDARD
    ) -> Dict[str, Any]:
        """
        Realiza validação completa de um dataset.
        
        Args:
            data: DataFrame pandas com os dados
            target_column: Coluna alvo para análise
            group_column: Coluna de agrupamento (opcional)
            numeric_columns: Lista de colunas numéricas (opcional)
            categorical_columns: Lista de colunas categóricas (opcional)
            level: Nível de validação
            
        Returns:
            Dict com resultados da validação
        """
        if not self.stats_available:
            return {"error": "Statistical libraries not available"}
        
        try:
            start_time = time.time()
            
            # Resultados
            results = {
                "dataset_info": {
                    "n_rows": len(data),
                    "n_columns": len(data.columns),
                    "columns": list(data.columns),
                    "target_column": target_column,
                    "group_column": group_column,
                    "numeric_columns": numeric_columns,
                    "categorical_columns": categorical_columns
                },
                "validation_level": level.value,
                "timestamp": datetime.now().isoformat(),
                "tests": []
            }
            
            # Detectar automaticamente colunas numéricas e categóricas se não fornecidas
            if numeric_columns is None:
                numeric_columns = data.select_dtypes(include=[np.number]).columns.tolist()
                if target_column in numeric_columns:
                    numeric_columns.remove(target_column)
                if group_column in numeric_columns:
                    numeric_columns.remove(group_column)
            
            if categorical_columns is None:
                categorical_columns = data.select_dtypes(include=["object", "category"]).columns.tolist()
                if target_column in categorical_columns:
                    categorical_columns.remove(target_column)
                if group_column in categorical_columns:
                    categorical_columns.remove(group_column)
            
            # Adicionar informações sobre colunas detectadas
            results["dataset_info"]["detected_numeric_columns"] = numeric_columns
            results["dataset_info"]["detected_categorical_columns"] = categorical_columns
            
            # Estatísticas descritivas
            results["descriptive_stats"] = {
                "numeric": data[numeric_columns].describe().to_dict() if numeric_columns else {},
                "missing_values": data.isnull().sum().to_dict()
            }
            
            # Análise por grupo se grupo fornecido
            if group_column:
                groups = data[group_column].unique()
                results["group_analysis"] = {
                    "n_groups": len(groups),
                    "groups": groups.tolist() if hasattr(groups, "tolist") else list(groups),
                    "group_sizes": data.groupby(group_column).size().to_dict()
                }
                
                # Comparações entre grupos
                for col in numeric_columns:
                    # Testar normalidade para cada grupo
                    normality_results = {}
                    for group in groups:
                        group_data = data[data[group_column] == group][col].dropna().values
                        if len(group_data) >= 3:  # Shapiro-Wilk requer pelo menos 3 observações
                            normality_results[str(group)] = self.test_normality(group_data)
                    
                    # Comparar grupos
                    if len(groups) == 2:
                        # Teste t ou Mann-Whitney
                        group1_data = data[data[group_column] == groups[0]][col].dropna().values
                        group2_data = data[data[group_column] == groups[1]][col].dropna().values
                        
                        # Verificar normalidade e homogeneidade
                        all_normal = all(res.get("is_normal", False) for res in normality_results.values())
                        
                        if len(group1_data) > 0 and len(group2_data) > 0:
                            homogeneity_result = self.test_homogeneity(group1_data, group2_data)
                            homogeneous = homogeneity_result.get("is_homogeneous", False)
                            
                            # Escolher teste apropriado
                            if all_normal and homogeneous:
                                test_type = TestType.TTEST
                                equal_var = True
                            elif all_normal:
                                test_type = TestType.TTEST
                                equal_var = False
                            else:
                                test_type = TestType.MANNWHITNEY
                                equal_var = True
                            
                            # Realizar teste
                            comparison_result = self.compare_means(
                                group1_data, group2_data,
                                test_type=test_type,
                                equal_var=equal_var
                            )
                            
                            # Adicionar resultado
                            results["tests"].append({
                                "type": "group_comparison",
                                "variable": col,
                                "groups": [str(groups[0]), str(groups[1])],
                                "normality": normality_results,
                                "homogeneity": homogeneity_result,
                                "comparison": comparison_result
                            })
                    elif len(groups) > 2:
                        # ANOVA ou Kruskal-Wallis
                        group_data = [data[data[group_column] == group][col].dropna().values for group in groups]
                        
                        # Verificar normalidade e homogeneidade
                        all_normal = all(res.get("is_normal", False) for res in normality_results.values())
                        
                        if all(len(gd) > 0 for gd in group_data):
                            homogeneity_result = self.test_homogeneity(*group_data)
                            homogeneous = homogeneity_result.get("is_homogeneous", False)
                            
                            # Escolher teste apropriado
                            if all_normal and homogeneous:
                                # ANOVA
                                stat, p_value = f_oneway(*group_data)
                                test_name = "One-way ANOVA"
                            else:
                                # Kruskal-Wallis
                                stat, p_value = kruskal(*group_data)
                                test_name = "Kruskal-Wallis H test"
                            
                            # Interpretar resultado
                            alpha = 0.05
                            significant = p_value < alpha
                            
                            # Adicionar resultado
                            results["tests"].append({
                                "type": "group_comparison",
                                "variable": col,
                                "groups": [str(g) for g in groups],
                                "normality": normality_results,
                                "homogeneity": homogeneity_result,
                                "comparison": {
                                    "test": test_name,
                                    "statistic": float(stat),
                                    "p_value": float(p_value),
                                    "significant": significant,
                                    "interpretation": f"The difference between groups is {'statistically significant' if significant else 'not statistically significant'} (p={p_value:.4f})"
                                }
                            })
            
            # Correlações
            if len(numeric_columns) >= 2:
                correlation_matrix = data[numeric_columns].corr().to_dict()
                
                # Testes de correlação para cada par
                correlation_tests = []
                for i, col1 in enumerate(numeric_columns):
                    for col2 in numeric_columns[i+1:]:
                        x = data[col1].dropna().values
                        y = data[col2].dropna().values
                        
                        # Usar apenas pares completos
                        mask = ~np.isnan(x) & ~np.isnan(y)
                        x = x[mask]
                        y = y[mask]
                        
                        if len(x) > 0 and len(y) > 0:
                            # Testar normalidade
                            x_normal = self.test_normality(x).get("is_normal", False)
                            y_normal = self.test_normality(y).get("is_normal", False)
                            
                            # Escolher método apropriado
                            if x_normal and y_normal:
                                method = "pearson"
                            else:
                                method = "spearman"
                            
                            # Realizar teste
                            corr_result = self.correlation_analysis(x, y, method=method)
                            
                            # Adicionar resultado
                            correlation_tests.append({
                                "variables": [col1, col2],
                                "method": method,
                                "result": corr_result
                            })
                
                results["correlation_analysis"] = {
                    "matrix": correlation_matrix,
                    "tests": correlation_tests
                }
            
            # Correção para múltiplos testes se necessário
            if level in [ValidationLevel.RIGOROUS, ValidationLevel.PUBLICATION, ValidationLevel.Q1_NATURE]:
                # Coletar p-values de todos os testes
                p_values = []
                test_descriptions = []
                
                # P-values de comparações entre grupos
                for test in results["tests"]:
                    if test["type"] == "group_comparison" and "comparison" in test:
                        if "p_value" in test["comparison"]:
                            p_values.append(test["comparison"]["p_value"])
                            test_descriptions.append(f"Group comparison: {test['variable']}")
                
                # P-values de correlações
                if "correlation_analysis" in results and "tests" in results["correlation_analysis"]:
                    for test in results["correlation_analysis"]["tests"]:
                        if "result" in test and "p_value" in test["result"]:
                            p_values.append(test["result"]["p_value"])
                            test_descriptions.append(f"Correlation: {test['variables'][0]} vs {test['variables'][1]}")
                
                # Aplicar correção se houver múltiplos testes
                if len(p_values) > 1:
                    # Método de correção baseado no nível de validação
                    if level == ValidationLevel.RIGOROUS:
                        method = "fdr_bh"  # Benjamini-Hochberg FDR
                    elif level == ValidationLevel.PUBLICATION:
                        method = "fdr_by"  # Benjamini-Yekutieli FDR
                    else:  # Q1_NATURE
                        method = "bonferroni"  # Mais conservador
                    
                    correction_result = self.multiple_testing_correction(p_values, method=method)
                    
                    # Adicionar descrições
                    for i, result in enumerate(correction_result["results"]):
                        if i < len(test_descriptions):
                            result["description"] = test_descriptions[i]
                    
                    results["multiple_testing_correction"] = correction_result
            
            # Tempo de execução
            execution_time = (time.time() - start_time) * 1000.0
            results["execution_time_ms"] = execution_time
            
            # Salvar resultados
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"validation_{timestamp}.json"
            filepath = os.path.join(self.results_dir, filename)
            
            with open(filepath, "w") as f:
                json.dump(results, f, indent=2, default=str)
            
            results["saved_to"] = filepath
            
            return results
        except Exception as e:
            logger.error(f"Erro na validação do dataset: {e}")
            return {"error": str(e)}

# Instância global do serviço
scientific_validation_service = ScientificValidationService()



