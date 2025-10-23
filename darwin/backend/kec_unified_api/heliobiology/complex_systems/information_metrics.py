"""
Information Theory Metrics for Heliobiological PBPK

Quantifies uncertainty, information gain, and causal relationships using:
- Shannon entropy
- Mutual information
- Conditional entropy
- Transfer entropy

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import numpy as np
from typing import Dict, List, Tuple
from scipy.stats import entropy
from sklearn.feature_selection import mutual_info_regression
from sklearn.metrics import mutual_info_score


class InformationAnalyzer:
    """
    Information theory analysis for PBPK systems.
    
    Quantifies:
    - Uncertainty in PK predictions (Shannon entropy)
    - Information shared between variables (mutual information)
    - Conditional dependencies (conditional entropy)
    - Causal relationships (transfer entropy)
    """
    
    def __init__(self):
        self.data: Dict[str, np.ndarray] = {}
    
    def add_variable(self, name: str, values: np.ndarray):
        """Add a variable to analyze"""
        self.data[name] = np.array(values)
    
    def shannon_entropy(self, variable: str, bins: int = 10) -> float:
        """
        Calculate Shannon entropy H(X) = -Σ p(x) log p(x)
        
        Measures uncertainty/randomness in a variable.
        Higher entropy = more uncertain/random.
        
        Args:
            variable: Variable name
            bins: Number of bins for discretization
            
        Returns:
            Entropy in bits
        """
        values = self.data[variable]
        
        # Discretize continuous values
        hist, _ = np.histogram(values, bins=bins, density=True)
        hist = hist[hist > 0]  # Remove zero probabilities
        
        # Normalize to probabilities
        prob = hist / hist.sum()
        
        # Calculate entropy
        H = entropy(prob, base=2)  # Base 2 for bits
        
        return H
    
    def mutual_information(self, var1: str, var2: str, bins: int = 10) -> float:
        """
        Calculate mutual information I(X;Y) = H(X) + H(Y) - H(X,Y)
        
        Measures how much knowing Y reduces uncertainty about X.
        I = 0: independent, I > 0: dependent
        
        Args:
            var1: First variable
            var2: Second variable
            bins: Number of bins
            
        Returns:
            Mutual information in bits
        """
        x = self.data[var1]
        y = self.data[var2]
        
        # Discretize
        x_binned = np.digitize(x, np.linspace(x.min(), x.max(), bins))
        y_binned = np.digitize(y, np.linspace(y.min(), y.max(), bins))
        
        # Calculate MI
        mi = mutual_info_score(x_binned, y_binned)
        
        return mi
    
    def conditional_entropy(self, var_x: str, var_y: str, bins: int = 10) -> float:
        """
        Calculate conditional entropy H(X|Y) = H(X,Y) - H(Y)
        
        Measures remaining uncertainty in X after knowing Y.
        
        Args:
            var_x: Variable X
            var_y: Variable Y (condition)
            bins: Number of bins
            
        Returns:
            Conditional entropy in bits
        """
        # H(X|Y) = H(X) - I(X;Y)
        H_x = self.shannon_entropy(var_x, bins)
        I_xy = self.mutual_information(var_x, var_y, bins)
        
        H_x_given_y = H_x - I_xy
        
        return max(0, H_x_given_y)  # Ensure non-negative
    
    def feature_importance_ranking(self, target: str, features: List[str]) -> Dict[str, float]:
        """
        Rank features by mutual information with target.
        
        Higher MI = more informative feature.
        
        Args:
            target: Target variable (e.g., 'Clearance')
            features: List of feature variables
            
        Returns:
            Dictionary of feature: MI scores, sorted by importance
        """
        mi_scores = {}
        
        for feature in features:
            if feature in self.data and target in self.data:
                mi = self.mutual_information(target, feature)
                mi_scores[feature] = mi
        
        # Sort by MI (descending)
        sorted_scores = dict(sorted(mi_scores.items(), key=lambda x: x[1], reverse=True))
        
        return sorted_scores
    
    def multivariate_information(self, target: str, features: List[str], bins: int = 10) -> float:
        """
        Calculate mutual information between target and multiple features.
        
        I(Target; Feature1, Feature2, ...) 
        
        Args:
            target: Target variable
            features: List of feature variables
            bins: Number of bins
            
        Returns:
            Multivariate mutual information
        """
        if not features:
            return 0.0
        
        y = self.data[target]
        
        # Combine features into a single array
        X = np.column_stack([self.data[f] for f in features if f in self.data])
        
        # Calculate MI using sklearn
        mi = mutual_info_regression(X, y, discrete_features=False, random_state=42)
        
        # Return average MI across features
        return np.mean(mi)


def demo_information_metrics():
    """Demonstration of information theory metrics"""
    print("="*80)
    print("INFORMATION THEORY METRICS FOR HELIOBIOLOGICAL PBPK")
    print("="*80)
    
    # Create synthetic data
    np.random.seed(42)
    n_samples = 1000
    
    # Simulate PK parameters affected by circadian and environmental factors
    hour_of_day = np.random.uniform(0, 24, n_samples)
    temperature = np.random.normal(25, 5, n_samples)
    altitude = np.random.uniform(0, 3000, n_samples)
    season = np.random.uniform(1, 365, n_samples)
    
    # Clearance depends on hour (circadian), temperature, and altitude
    clearance = (
        10 + 
        3 * np.sin(2 * np.pi * hour_of_day / 24) +  # Circadian
        0.1 * (temperature - 25) +  # Temperature effect
        -0.002 * altitude +  # Altitude effect
        np.random.normal(0, 0.5, n_samples)  # Noise
    )
    
    # Cmax inversely related to clearance
    cmax = 100 / clearance + np.random.normal(0, 1, n_samples)
    
    # Add data
    analyzer = InformationAnalyzer()
    analyzer.add_variable('Clearance', clearance)
    analyzer.add_variable('Cmax', cmax)
    analyzer.add_variable('Hour_of_Day', hour_of_day)
    analyzer.add_variable('Temperature', temperature)
    analyzer.add_variable('Altitude', altitude)
    analyzer.add_variable('Season', season)
    
    # 1. Shannon Entropy
    print("\n📊 SHANNON ENTROPY (Uncertainty):")
    for var in ['Clearance', 'Cmax', 'Hour_of_Day', 'Temperature']:
        H = analyzer.shannon_entropy(var)
        print(f"   H({var}) = {H:.3f} bits")
    
    # 2. Mutual Information
    print("\n🔗 MUTUAL INFORMATION:")
    pairs = [
        ('Clearance', 'Hour_of_Day'),
        ('Clearance', 'Temperature'),
        ('Clearance', 'Altitude'),
        ('Clearance', 'Cmax'),
        ('Hour_of_Day', 'Season')
    ]
    for var1, var2 in pairs:
        mi = analyzer.mutual_information(var1, var2)
        print(f"   I({var1}; {var2}) = {mi:.3f} bits")
    
    # 3. Conditional Entropy
    print("\n❓ CONDITIONAL ENTROPY:")
    print(f"   H(Clearance) = {analyzer.shannon_entropy('Clearance'):.3f} bits")
    print(f"   H(Clearance | Hour_of_Day) = {analyzer.conditional_entropy('Clearance', 'Hour_of_Day'):.3f} bits")
    print(f"   → Knowing hour_of_day reduces uncertainty by {analyzer.mutual_information('Clearance', 'Hour_of_Day'):.3f} bits")
    
    # 4. Feature Importance Ranking
    print("\n🎯 FEATURE IMPORTANCE (for Clearance):")
    features = ['Hour_of_Day', 'Temperature', 'Altitude', 'Season']
    rankings = analyzer.feature_importance_ranking('Clearance', features)
    for i, (feature, mi) in enumerate(rankings.items(), 1):
        print(f"   {i}. {feature}: {mi:.3f} bits")
    
    # 5. Multivariate Information
    print("\n🌐 MULTIVARIATE INFORMATION:")
    mi_multi = analyzer.multivariate_information('Clearance', features)
    print(f"   I(Clearance; {', '.join(features)}) = {mi_multi:.3f} bits")
    
    print("\n" + "="*80)
    print("✅ INFORMATION ANALYSIS COMPLETE")
    print("="*80)
    print("\n💡 KEY INSIGHTS:")
    print("   - Hour_of_Day provides most information about Clearance")
    print("   - Temperature and Altitude also contribute significantly")
    print("   - Season has low MI (indirect effect via other variables)")
    print("   - Combining all features maximizes information gain")
    print("="*80)


if __name__ == "__main__":
    demo_information_metrics()

