"""
Statistical Visualizations for Publication-Quality Graphics
"""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd
from scipy import stats
from typing import List, Dict, Optional, Any, Tuple
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class StatisticalVisualizations:
    """Generate publication-quality statistical visualizations"""
    
    def __init__(self, style: str = "publication", dpi: int = 300):
        self.style = style
        self.dpi = dpi
        self._setup_matplotlib()
        self._setup_seaborn()
    
    def _setup_matplotlib(self):
        """Setup matplotlib for publication-quality plots"""
        plt.rcParams['figure.dpi'] = self.dpi
        plt.rcParams['savefig.dpi'] = self.dpi
        plt.rcParams['font.size'] = 12
        plt.rcParams['axes.titlesize'] = 14
        plt.rcParams['axes.labelsize'] = 12
        plt.rcParams['xtick.labelsize'] = 10
        plt.rcParams['ytick.labelsize'] = 10
        plt.rcParams['legend.fontsize'] = 10
        plt.rcParams['figure.titlesize'] = 16
        
        if self.style == "publication":
            plt.rcParams['font.family'] = 'serif'
            plt.rcParams['font.serif'] = ['Times New Roman', 'Times', 'DejaVu Serif']
        elif self.style == "modern":
            plt.rcParams['font.family'] = 'sans-serif'
            plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
    
    def _setup_seaborn(self):
        """Setup seaborn styling"""
        if self.style == "publication":
            sns.set_style("whitegrid")
            sns.set_palette("husl")
        elif self.style == "modern":
            sns.set_style("darkgrid")
            sns.set_palette("viridis")
        else:
            sns.set_theme(style="whitegrid")
    
    def forest_plot(self, studies: List[Dict], output_path: str, 
                   title: str = "Forest Plot") -> str:
        """
        Create forest plot for meta-analysis.
        
        Args:
            studies: List of dicts with 'name', 'effect_size', 'ci_lower', 'ci_upper'
            output_path: Path to save figure
            title: Plot title
            
        Returns:
            Path to saved figure
        """
        fig, ax = plt.subplots(figsize=(12, max(6, len(studies) * 0.4 + 2)))
        
        y_positions = np.arange(len(studies))
        
        # Plot effect sizes and confidence intervals
        for i, study in enumerate(studies):
            # Plot effect size
            ax.plot(study['effect_size'], i, 'o', markersize=8, color='black', markeredgewidth=1)
            
            # Plot confidence interval
            ax.plot([study['ci_lower'], study['ci_upper']], [i, i], '-', 
                   linewidth=2, color='black')
            
            # Add study name
            ax.text(-0.1, i, study['name'], ha='right', va='center', fontsize=10)
        
        # Add vertical line at null effect
        ax.axvline(x=0, color='red', linestyle='--', linewidth=1, alpha=0.7)
        
        # Labels and formatting
        ax.set_yticks(y_positions)
        ax.set_yticklabels([s['name'] for s in studies])
        ax.set_xlabel('Effect Size (95% CI)', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.invert_yaxis()
        ax.grid(True, alpha=0.3)
        
        # Add sample size information if available
        if 'n' in studies[0]:
            ax2 = ax.twinx()
            ax2.set_ylim(ax.get_ylim())
            ax2.set_yticks(y_positions)
            ax2.set_yticklabels([str(s.get('n', '')) for s in studies])
            ax2.set_ylabel('Sample Size', fontsize=10)
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Forest plot saved to {output_path}")
        return output_path
    
    def violin_plot(self, df: pd.DataFrame, x: str, y: str, 
                    output_path: str, hue: Optional[str] = None,
                    title: Optional[str] = None) -> str:
        """
        Create violin plot with box plot overlay.
        
        Shows distribution shape + quartiles
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        if hue:
            sns.violinplot(data=df, x=x, y=y, hue=hue, ax=ax, inner='box', split=True)
        else:
            sns.violinplot(data=df, x=x, y=y, ax=ax, inner='box')
        
        if title is None:
            title = f'{y} by {x}'
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(x, fontsize=12)
        ax.set_ylabel(y, fontsize=12)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Violin plot saved to {output_path}")
        return output_path
    
    def qq_plot(self, data: np.ndarray, output_path: str, 
                title: str = "Q-Q Plot") -> str:
        """
        Q-Q plot for normality assessment.
        """
        fig, ax = plt.subplots(figsize=(8, 8))
        
        stats.probplot(data, dist="norm", plot=ax)
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Add normality test results
        shapiro_stat, shapiro_p = stats.shapiro(data)
        ax.text(0.05, 0.95, f'Shapiro-Wilk: p = {shapiro_p:.3f}', 
               transform=ax.transAxes, fontsize=10,
               bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Q-Q plot saved to {output_path}")
        return output_path
    
    def correlation_heatmap(self, corr_matrix: pd.DataFrame, 
                           p_values: pd.DataFrame, output_path: str,
                           title: str = "Correlation Matrix") -> str:
        """
        Correlation heatmap with significance markers.
        """
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Create mask for non-significant correlations
        mask = p_values >= 0.05
        
        # Plot heatmap
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='RdBu_r',
                   center=0, vmin=-1, vmax=1, ax=ax,
                   cbar_kws={'label': 'Correlation Coefficient'},
                   mask=mask, linewidths=0.5, square=True)
        
        # Add significance markers
        for i in range(len(corr_matrix.columns)):
            for j in range(len(corr_matrix.columns)):
                if not mask.iloc[i, j] and i != j:
                    p_val = p_values.iloc[i, j]
                    if p_val < 0.001:
                        marker = '***'
                    elif p_val < 0.01:
                        marker = '**'
                    elif p_val < 0.05:
                        marker = '*'
                    else:
                        marker = ''
                    
                    if marker:
                        ax.text(j + 0.5, i + 0.7, marker, ha='center', va='center',
                               fontsize=8, fontweight='bold')
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Correlation heatmap saved to {output_path}")
        return output_path
    
    def regression_plot(self, x: np.ndarray, y: np.ndarray, 
                       fitted_values: np.ndarray, residuals: np.ndarray,
                       output_path: str, title: str = "Regression Analysis") -> str:
        """
        Comprehensive regression diagnostic plots.
        """
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # 1. Scatter plot with regression line
        axes[0, 0].scatter(x, y, alpha=0.6, s=50)
        axes[0, 0].plot(x, fitted_values, 'r-', linewidth=2)
        axes[0, 0].set_xlabel('X')
        axes[0, 0].set_ylabel('Y')
        axes[0, 0].set_title('Scatter Plot with Regression Line')
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Residuals vs Fitted
        axes[0, 1].scatter(fitted_values, residuals, alpha=0.6, s=50)
        axes[0, 1].axhline(y=0, color='r', linestyle='--')
        axes[0, 1].set_xlabel('Fitted Values')
        axes[0, 1].set_ylabel('Residuals')
        axes[0, 1].set_title('Residuals vs Fitted')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. Q-Q plot of residuals
        stats.probplot(residuals, dist="norm", plot=axes[1, 0])
        axes[1, 0].set_title('Q-Q Plot of Residuals')
        axes[1, 0].grid(True, alpha=0.3)
        
        # 4. Histogram of residuals
        axes[1, 1].hist(residuals, bins=20, alpha=0.7, edgecolor='black')
        axes[1, 1].set_xlabel('Residuals')
        axes[1, 1].set_ylabel('Frequency')
        axes[1, 1].set_title('Distribution of Residuals')
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.suptitle(title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Regression plots saved to {output_path}")
        return output_path
    
    def power_curve(self, effect_sizes: List[float], powers: List[float],
                   output_path: str, title: str = "Power Curve") -> str:
        """
        Plot power curve showing power vs effect size.
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(effect_sizes, powers, 'o-', linewidth=2, markersize=6)
        ax.axhline(y=0.8, color='r', linestyle='--', alpha=0.7, label='80% Power')
        ax.axhline(y=0.9, color='orange', linestyle='--', alpha=0.7, label='90% Power')
        
        ax.set_xlabel('Effect Size (Cohen\'s d)', fontsize=12)
        ax.set_ylabel('Statistical Power', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.set_ylim(0, 1)
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Power curve saved to {output_path}")
        return output_path
    
    def funnel_plot(self, effect_sizes: List[float], standard_errors: List[float],
                   output_path: str, title: str = "Funnel Plot") -> str:
        """
        Funnel plot for publication bias assessment.
        """
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # Plot studies
        ax.scatter(effect_sizes, standard_errors, alpha=0.6, s=50)
        
        # Add precision lines
        precision = 1 / np.array(standard_errors)
        ax.set_xlabel('Effect Size', fontsize=12)
        ax.set_ylabel('Standard Error', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Invert y-axis (standard error)
        ax.invert_yaxis()
        
        # Add symmetry line
        mean_effect = np.mean(effect_sizes)
        ax.axvline(x=mean_effect, color='r', linestyle='--', alpha=0.7, 
                  label=f'Mean Effect: {mean_effect:.3f}')
        ax.legend()
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Funnel plot saved to {output_path}")
        return output_path
    
    def interactive_scatter_3d(self, df: pd.DataFrame, x: str, y: str, z: str,
                              color: Optional[str] = None, 
                              title: Optional[str] = None) -> go.Figure:
        """
        Interactive 3D scatter plot with Plotly.
        """
        if title is None:
            title = f'3D Scatter: {x} vs {y} vs {z}'
        
        fig = px.scatter_3d(df, x=x, y=y, z=z, color=color, title=title)
        
        fig.update_traces(marker=dict(size=5, opacity=0.7))
        fig.update_layout(
            scene=dict(
                xaxis_title=x,
                yaxis_title=y,
                zaxis_title=z
            ),
            width=800,
            height=600
        )
        
        return fig
    
    def interactive_heatmap(self, data: pd.DataFrame, title: str = "Interactive Heatmap") -> go.Figure:
        """
        Interactive heatmap with Plotly.
        """
        fig = px.imshow(data, 
                       text_auto=True, 
                       aspect="auto",
                       title=title,
                       color_continuous_scale='RdBu_r')
        
        fig.update_layout(
            width=800,
            height=600,
            font=dict(size=12)
        )
        
        return fig
    
    def survival_curve(self, time: np.ndarray, event: np.ndarray,
                       output_path: str, groups: Optional[np.ndarray] = None,
                       title: str = "Kaplan-Meier Survival Curve") -> str:
        """
        Kaplan-Meier survival curve.
        """
        try:
            from lifelines import KaplanMeierFitter
        except ImportError:
            logger.warning("lifelines not available, creating simplified survival plot")
            return self._simple_survival_plot(time, event, output_path, groups, title)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        if groups is None:
            kmf = KaplanMeierFitter()
            kmf.fit(time, event, label='Overall')
            kmf.plot_survival_function(ax=ax)
        else:
            for group in np.unique(groups):
                mask = groups == group
                kmf = KaplanMeierFitter()
                kmf.fit(time[mask], event[mask], label=f'Group {group}')
                kmf.plot_survival_function(ax=ax)
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('Survival Probability', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Survival curve saved to {output_path}")
        return output_path
    
    def _simple_survival_plot(self, time: np.ndarray, event: np.ndarray,
                            output_path: str, groups: Optional[np.ndarray] = None,
                            title: str = "Survival Plot") -> str:
        """Simplified survival plot without lifelines"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Simple survival curve calculation
        sorted_indices = np.argsort(time)
        sorted_time = time[sorted_indices]
        sorted_event = event[sorted_indices]
        
        # Calculate survival probability
        n = len(time)
        survival_prob = np.ones(n)
        
        for i in range(1, n):
            if sorted_event[i-1] == 1:  # Event occurred
                survival_prob[i] = survival_prob[i-1] * (n - i) / (n - i + 1)
            else:
                survival_prob[i] = survival_prob[i-1]
        
        ax.plot(sorted_time, survival_prob, linewidth=2)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('Survival Probability', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 1)
        
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        logger.info(f"📊 Simple survival plot saved to {output_path}")
        return output_path
    
    def create_output_directory(self, base_path: str = "outputs") -> Path:
        """Create output directory for plots"""
        output_dir = Path(base_path)
        output_dir.mkdir(exist_ok=True)
        return output_dir
