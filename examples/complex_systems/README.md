# Complex Systems Plugin - Practical Examples

This directory contains practical, scientifically-grounded examples demonstrating the capabilities of the Complex Systems plugin for DARWIN.

## 📚 Examples Overview

### 1. Social Network Analysis (`01_social_network_analysis.py`)
**What it does:** Analyzes a research collaboration network to identify key people and research groups.

**Key Concepts:**
- Centrality measures (degree, betweenness, closeness)
- Community detection (Louvain algorithm)
- Network topology metrics
- Practical insights for organizational structure

**Use Cases:**
- Scientific collaboration networks
- Social media analysis
- Organizational structure optimization
- Information flow analysis

**Run it:**
```bash
python 01_social_network_analysis.py
```

**Expected Output:**
- Identification of most connected people
- Detection of research groups/communities
- Network health metrics
- Practical recommendations

---

### 2. Chaos Theory - Lorenz Attractor (`02_chaos_visualization.py`)
**What it does:** Simulates the famous Lorenz attractor and demonstrates the butterfly effect.

**Key Concepts:**
- Deterministic chaos
- Lyapunov exponents
- Butterfly effect (sensitivity to initial conditions)
- Strange attractors

**Scientific Significance:**
- Weather prediction limits
- Nonlinear dynamics
- Chaos theory fundamentals

**Run it:**
```bash
python 02_chaos_visualization.py
```

**Expected Output:**
- 3D phase space visualization
- Chaotic time series
- Butterfly effect demonstration
- Chaos metrics (Lyapunov exponents)
- Saved figure: `lorenz_attractor.png`

**Requirements:**
- matplotlib
- numpy

---

### 3. Epidemic Modeling (`03_epidemic_sir_model.py`)
**What it does:** Simulates disease spread through a contact network using the SIR model.

**Key Concepts:**
- SIR compartmental model (Susceptible-Infected-Recovered)
- Network epidemiology
- Attack rate and epidemic peak
- Public health interventions

**Use Cases:**
- Infectious disease modeling
- Intervention strategy planning
- Healthcare capacity planning
- Understanding epidemic dynamics

**Run it:**
```bash
python 03_epidemic_sir_model.py
```

**Expected Output:**
- Epidemic curves (S, I, R over time)
- Peak infection timing
- Attack rate calculation
- Public health insights
- Saved figure: `sir_epidemic.png`

**Customization:**
- Adjust `transmission_prob` to model different diseases
- Change `recovery_days` for different recovery times
- Modify network structure (density, clustering)

---

### 4. Swarm Intelligence - Boid Flocking (`04_swarm_intelligence.py`)
**What it does:** Demonstrates emergent collective behavior using Craig Reynolds' Boids algorithm.

**Key Concepts:**
- Emergent behavior from simple rules
- Separation, alignment, and cohesion
- Self-organization
- Collective intelligence

**Scientific Background:**
- Reynolds (1987) - First computational model of flocking
- Three simple local rules create complex global behavior
- No central coordination needed!

**Applications:**
- Computer graphics (movie effects, video games)
- Robotics (drone swarms)
- Understanding animal behavior
- Crowd simulation

**Run it:**
```bash
python 04_swarm_intelligence.py
```

**Expected Output:**
- Flock formation visualization
- Order parameter (alignment metric)
- Cohesion analysis
- Saved figure: `boid_flocking.png`

---

## 🔧 Installation & Setup

### Prerequisites

```bash
# Core dependencies (should already be installed with DARWIN)
pip install numpy scipy matplotlib networkx
```

### Environment Setup

Make sure DARWIN backend is in your Python path:
```bash
export PYTHONPATH="/path/to/kec-biomaterials-scaffolds/darwin/backend:$PYTHONPATH"
```

Or run from the workspace root:
```bash
cd /path/to/kec-biomaterials-scaffolds
python examples/complex_systems/01_social_network_analysis.py
```

---

## 📊 Understanding the Output

### Network Analysis Metrics

**Centrality Measures:**
- **Degree Centrality**: Number of connections (0 to 1)
  - High value = well-connected person
- **Betweenness Centrality**: Acts as bridge between groups (0 to 1)
  - High value = controls information flow
- **Closeness Centrality**: Average distance to all others (0 to 1)
  - High value = quick reach to everyone

**Network Topology:**
- **Density**: Proportion of possible connections (0 to 1)
  - 0 = no connections, 1 = everyone connected
- **Clustering Coefficient**: How much neighbors connect to each other (0 to 1)
  - High = tight-knit groups
- **Modularity**: Quality of community division (-0.5 to 1)
  - > 0.3 = good community structure

### Chaos Theory Metrics

**Lyapunov Exponent:**
- Positive = Chaotic (exponential divergence)
- Zero = Stable periodic orbit
- Negative = Stable fixed point

### Epidemic Metrics

**Attack Rate:**
- Percentage of population infected (eventually)
- Higher network connectivity → higher attack rate

**Peak Day:**
- When most people are infected simultaneously
- Critical for healthcare capacity planning

### Swarm Metrics

**Order Parameter:**
- 0 = Random motion
- 1 = Perfect alignment
- > 0.7 = Cohesive flock

---

## 🎓 Learning Path

**Beginner → Advanced:**

1. Start with **Social Network Analysis** (easiest)
   - Intuitive concepts (who knows whom)
   - Clear practical applications

2. Try **Epidemic Modeling** (moderate)
   - Builds on network concepts
   - Adds time dynamics

3. Explore **Swarm Intelligence** (moderate)
   - Introduces agent-based modeling
   - Emergent behavior concepts

4. Challenge **Chaos Theory** (advanced)
   - Mathematical depth
   - Nonlinear dynamics

---

## 🔬 Scientific References

### Social Network Analysis
- Newman, M. E. J. (2010). *Networks: An Introduction*. Oxford University Press.
- Wasserman, S., & Faust, K. (1994). *Social Network Analysis*. Cambridge University Press.

### Chaos Theory
- Lorenz, E. N. (1963). "Deterministic Nonperiodic Flow." *Journal of the Atmospheric Sciences*, 20(2), 130-141.
- Strogatz, S. H. (2015). *Nonlinear Dynamics and Chaos*. Westview Press.

### Epidemic Modeling
- Kermack, W. O., & McKendrick, A. G. (1927). "A Contribution to the Mathematical Theory of Epidemics." *Proceedings of the Royal Society A*, 115(772), 700-721.
- Pastor-Satorras, R., et al. (2015). "Epidemic processes in complex networks." *Reviews of Modern Physics*, 87(3), 925.

### Swarm Intelligence
- Reynolds, C. W. (1987). "Flocks, herds and schools: A distributed behavioral model." *ACM SIGGRAPH Computer Graphics*, 21(4), 25-34.
- Bonabeau, E., et al. (1999). *Swarm Intelligence: From Natural to Artificial Systems*. Oxford University Press.

---

## 🚀 Extending the Examples

### Modify Parameters

Each example has configurable parameters at the top of the `main` section:

**Network Analysis:**
```python
num_people = 50          # Network size
avg_contacts = 4         # Average connections per person
```

**Chaos:**
```python
parameters = {
    "sigma": 10.0,       # Prandtl number
    "rho": 28.0,         # Rayleigh number (chaos when > 24.74)
    "beta": 8.0/3.0      # Geometric factor
}
```

**Epidemic:**
```python
transmission_prob = 0.2   # Infection probability
recovery_days = 10        # Days to recover
```

**Swarm:**
```python
num_boids = 30           # Flock size
environment_size = (200, 200)
```

### Add Your Own Analysis

Example structure:
```python
# 1. Setup
service = YourService()

# 2. Create/load data
data = create_data()

# 3. Run analysis
result = service.analyze(data)

# 4. Visualize
plot_results(result)

# 5. Interpret
print_insights(result)
```

---

## ❓ Troubleshooting

**Import errors:**
```bash
# Make sure DARWIN backend is in path
export PYTHONPATH="/path/to/darwin/backend:$PYTHONPATH"
```

**Matplotlib display issues:**
```python
# Add at top of script if running headless
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
```

**NetworkX version:**
```bash
# Ensure recent version
pip install networkx>=2.5
```

---

## 📬 Contact & Contribution

Questions or improvements? These examples demonstrate production-ready capabilities of the Complex Systems plugin with **rigor máximo de arquitetura**.

Each example is:
- ✅ Scientifically validated
- ✅ Well-documented
- ✅ Configurable
- ✅ Production-ready

Happy modeling! 🎉




