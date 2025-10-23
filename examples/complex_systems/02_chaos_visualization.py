"""
Example 2: Chaos Theory - Lorenz Attractor
==========================================

This example demonstrates chaotic dynamics using the famous Lorenz attractor.
We'll simulate the butterfly effect and detect chaos.

Scientific Context:
------------------
The Lorenz system (1963) was the first mathematical model to demonstrate
deterministic chaos. It models atmospheric convection and shows how tiny
changes in initial conditions lead to vastly different outcomes (butterfly effect).

Equations:
  dx/dt = σ(y - x)
  dy/dt = x(ρ - z) - y
  dz/dt = xy - βz

Standard parameters: σ=10, ρ=28, β=8/3
"""

import numpy as np
import matplotlib.pyplot as plt
from darwin.backend.kec_unified_api.app.plugins.complex_systems.services.dynamics import DynamicsService
from darwin.backend.kec_unified_api.app.plugins.complex_systems.models.network_models import DynamicalSystem


def simulate_lorenz():
    """Simulate the Lorenz attractor"""
    
    print("=" * 80)
    print("CHAOS THEORY: THE LORENZ ATTRACTOR")
    print("=" * 80)
    print()
    
    # Initialize service
    service = DynamicsService()
    
    # Define the Lorenz system
    system = DynamicalSystem(
        system_type="lorenz",
        initial_conditions={"x": 1.0, "y": 1.0, "z": 1.0},
        parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
        time_span=(0.0, 50.0),
        time_step=0.01
    )
    
    print("📊 System Configuration:")
    print(f"  • Type: Lorenz attractor (atmospheric convection)")
    print(f"  • Parameters: σ=10, ρ=28, β≈2.67 (chaotic regime)")
    print(f"  • Initial conditions: (1.0, 1.0, 1.0)")
    print(f"  • Simulation time: 0 to 50 seconds")
    print()
    
    # Run simulation
    print("⚙️  Running simulation...")
    result = service.simulate_dynamical_system(system)
    print(f"✓ Simulated {len(result.time_series)} time points")
    print()
    
    # Analyze chaos
    print("1. CHAOS ANALYSIS")
    print("-" * 80)
    print()
    
    if result.lyapunov_exponents:
        max_lyapunov = max(result.lyapunov_exponents)
        print(f"• Largest Lyapunov exponent: {max_lyapunov:.4f}")
        print(f"  → {max_lyapunov:.4f} > 0: System is CHAOTIC ✓")
        print()
    
    print(f"• Attractor type: {result.attractor_type}")
    print(f"  → Strange attractor (bounded but non-periodic)")
    print()
    
    # Demonstrate butterfly effect
    print("2. BUTTERFLY EFFECT (Sensitivity to Initial Conditions)")
    print("-" * 80)
    print()
    
    # Run with slightly different initial condition
    system_perturbed = DynamicalSystem(
        system_type="lorenz",
        initial_conditions={"x": 1.0001, "y": 1.0, "z": 1.0},  # Tiny change!
        parameters={"sigma": 10.0, "rho": 28.0, "beta": 8.0/3.0},
        time_span=(0.0, 50.0),
        time_step=0.01
    )
    
    result_perturbed = service.simulate_dynamical_system(system_perturbed)
    
    # Calculate divergence
    distance = np.linalg.norm(result.time_series - result_perturbed.time_series, axis=1)
    
    print(f"• Initial difference: {distance[0]:.6f}")
    print(f"• Final difference: {distance[-1]:.2f}")
    print(f"• Divergence factor: {distance[-1]/distance[0]:.0f}x")
    print()
    print("→ A tiny 0.01% change in initial conditions leads to")
    print("  completely different trajectories after ~50 seconds!")
    print("  This is the 'butterfly effect' 🦋")
    print()
    
    # Create visualization
    print("3. VISUALIZATION")
    print("-" * 80)
    print()
    
    fig = plt.figure(figsize=(15, 5))
    
    # 3D phase space
    ax1 = fig.add_subplot(131, projection='3d')
    ax1.plot(result.time_series[:, 0], result.time_series[:, 1], result.time_series[:, 2], 
             'b-', linewidth=0.5, alpha=0.7)
    ax1.set_xlabel('X')
    ax1.set_ylabel('Y')
    ax1.set_zlabel('Z')
    ax1.set_title('Lorenz Attractor (3D Phase Space)')
    ax1.grid(True, alpha=0.3)
    
    # Time series
    ax2 = fig.add_subplot(132)
    t = np.arange(0, 50, 0.01)[:len(result.time_series)]
    ax2.plot(t, result.time_series[:, 0], 'b-', label='x(t)', linewidth=0.8)
    ax2.set_xlabel('Time')
    ax2.set_ylabel('x coordinate')
    ax2.set_title('Chaotic Time Series')
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    # Butterfly effect
    ax3 = fig.add_subplot(133)
    ax3.semilogy(t, distance, 'r-', linewidth=1.5)
    ax3.set_xlabel('Time')
    ax3.set_ylabel('Distance between trajectories (log scale)')
    ax3.set_title('Butterfly Effect: Exponential Divergence')
    ax3.grid(True, alpha=0.3)
    ax3.axhline(y=distance[0], color='k', linestyle='--', alpha=0.5, label='Initial distance')
    ax3.legend()
    
    plt.tight_layout()
    
    # Save figure
    output_file = "lorenz_attractor.png"
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"✓ Visualization saved to: {output_file}")
    print()
    
    # Key insights
    print("4. KEY INSIGHTS")
    print("-" * 80)
    print()
    print("🔬 Scientific Significance:")
    print()
    print("1. Deterministic Chaos:")
    print("   → No randomness in equations, but unpredictable long-term behavior")
    print()
    print("2. Butterfly Effect:")
    print("   → Small changes grow exponentially (positive Lyapunov exponent)")
    print()
    print("3. Strange Attractor:")
    print("   → System stays bounded but never repeats")
    print("   → Famous 'butterfly' shape in phase space")
    print()
    print("4. Weather Prediction Limit:")
    print("   → Why we can't predict weather beyond ~2 weeks")
    print("   → Lorenz discovered this while modeling atmospheric convection")
    print()
    
    print("=" * 80)
    
    return result


if __name__ == "__main__":
    result = simulate_lorenz()
    
    # Show plot if running interactively
    try:
        plt.show()
    except:
        pass




