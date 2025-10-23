"""
Example 4: Swarm Intelligence - Boid Flocking
=============================================

This example demonstrates emergent collective behavior using Craig Reynolds'
Boids algorithm (1987). Simple rules create complex flocking behavior!

Scientific Context:
------------------
Boids follow three simple rules:
1. Separation: Avoid crowding neighbors
2. Alignment: Move in same direction as neighbors
3. Cohesion: Stay near the center of neighbors

These simple local rules create emergent global behavior:
- Flocking, schooling, and swarming
- No central coordination needed!
- Seen in birds, fish, insects, and even bacteria
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from darwin.backend.kec_unified_api.app.plugins.complex_systems.services.multi_agent_simulation import (
    MultiAgentSimulationService, AgentType, EnvironmentType
)


def run_boid_simulation():
    """Run boid flocking simulation"""
    
    print("=" * 80)
    print("SWARM INTELLIGENCE: BOID FLOCKING")
    print("=" * 80)
    print()
    
    # Initialize service
    service = MultiAgentSimulationService()
    
    # Simulation parameters
    num_boids = 30
    environment_size = (200, 200)
    num_steps = 200
    
    print("📊 Simulation Parameters:")
    print(f"  • Number of boids: {num_boids}")
    print(f"  • Environment: {environment_size[0]}x{environment_size[1]}")
    print(f"  • Simulation steps: {num_steps}")
    print()
    
    print("🐦 Boid Rules (Reynolds 1987):")
    print("  1. Separation: Avoid crowding neighbors")
    print("  2. Alignment: Move in same direction as neighbors")
    print("  3. Cohesion: Stay near the center of neighbors")
    print()
    
    # Run simulation
    print("⚙️  Running flocking simulation...")
    result = service.run_simple_simulation(
        num_agents=num_boids,
        agent_type=AgentType.BOID,
        environment_type=EnvironmentType.CONTINUOUS,
        num_steps=num_steps,
        environment_size=environment_size
    )
    print("✓ Simulation complete")
    print()
    
    # Analyze emergent behavior
    print("1. EMERGENT BEHAVIOR ANALYSIS")
    print("-" * 80)
    print()
    
    # Calculate order parameter (alignment)
    final_agents = list(result.final_state.agents.values())
    velocities = np.array([agent.velocity for agent in final_agents])
    
    # Order parameter: average velocity direction
    avg_velocity = np.mean(velocities, axis=0)
    speed = np.linalg.norm(avg_velocity)
    avg_speed = np.mean([np.linalg.norm(v) for v in velocities])
    
    if avg_speed > 0:
        order_parameter = speed / avg_speed
    else:
        order_parameter = 0
    
    print(f"• Order Parameter: {order_parameter:.3f}")
    print(f"  (0 = random, 1 = perfect alignment)")
    
    if order_parameter > 0.7:
        print(f"  → High alignment! Boids are moving as a cohesive flock ✓")
    elif order_parameter > 0.4:
        print(f"  → Moderate alignment. Flock is forming.")
    else:
        print(f"  → Low alignment. Boids still organizing.")
    print()
    
    # Calculate spatial coherence
    positions = np.array([agent.position for agent in final_agents])
    center = np.mean(positions, axis=0)
    distances = [np.linalg.norm(pos - center) for pos in positions]
    avg_distance = np.mean(distances)
    
    print(f"• Flock Cohesion:")
    print(f"  - Average distance from center: {avg_distance:.1f}")
    print(f"  - Flock radius: {max(distances):.1f}")
    print()
    
    # Extract trajectories
    trajectories = result.agent_trajectories
    
    # Calculate metrics over time
    print("2. DYNAMICS OVER TIME")
    print("-" * 80)
    print()
    
    order_over_time = []
    cohesion_over_time = []
    
    # Simplified calculation (using available data)
    if trajectories:
        # Sample at regular intervals
        sample_agent = list(trajectories.keys())[0]
        num_samples = len(trajectories[sample_agent])
        
        for i in range(0, num_samples, max(1, num_samples//20)):
            # Get positions at this timestep
            positions_t = np.array([trajectories[agent_id][i] 
                                   for agent_id in trajectories.keys()])
            
            # Calculate cohesion
            center_t = np.mean(positions_t, axis=0)
            distances_t = [np.linalg.norm(pos - center_t) for pos in positions_t]
            cohesion_over_time.append(np.mean(distances_t))
    
    print(f"• Initial flock radius: {cohesion_over_time[0]:.1f}" if cohesion_over_time else "")
    print(f"• Final flock radius: {cohesion_over_time[-1]:.1f}" if cohesion_over_time else "")
    
    if len(cohesion_over_time) > 1:
        if cohesion_over_time[-1] < cohesion_over_time[0]:
            print(f"  → Flock became more compact over time ✓")
        else:
            print(f"  → Flock spread out (may need parameter tuning)")
    print()
    
    # Visualization
    print("3. VISUALIZATION")
    print("-" * 80)
    print()
    
    # Create snapshots at different times
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.flatten()
    
    timesteps = [0, num_steps//5, 2*num_steps//5, 3*num_steps//5, 4*num_steps//5, num_steps-1]
    
    for idx, t in enumerate(timesteps):
        ax = axes[idx]
        
        if trajectories:
            # Get positions at this timestep
            t_idx = min(t, len(trajectories[list(trajectories.keys())[0]]) - 1)
            positions_t = np.array([trajectories[agent_id][t_idx] 
                                   for agent_id in trajectories.keys()])
            
            # Plot positions
            ax.scatter(positions_t[:, 0], positions_t[:, 1], 
                      c='blue', s=50, alpha=0.6, edgecolors='black', linewidth=0.5)
            
            # Draw center
            center_t = np.mean(positions_t, axis=0)
            ax.plot(center_t[0], center_t[1], 'r*', markersize=20, label='Center')
            
            # Draw flock radius
            radius = np.max([np.linalg.norm(pos - center_t) for pos in positions_t])
            circle = plt.Circle(center_t, radius, color='red', fill=False, 
                              linestyle='--', alpha=0.3, linewidth=2)
            ax.add_patch(circle)
        
        ax.set_xlim(0, environment_size[0])
        ax.set_ylim(0, environment_size[1])
        ax.set_aspect('equal')
        ax.set_title(f'Step {t}')
        ax.grid(True, alpha=0.3)
        if idx == 0:
            ax.legend()
    
    plt.suptitle('Boid Flocking Evolution', fontsize=16, fontweight='bold')
    plt.tight_layout()
    
    output_file = "boid_flocking.png"
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"✓ Visualization saved to: {output_file}")
    print()
    
    # Key insights
    print("4. KEY INSIGHTS ON SWARM INTELLIGENCE")
    print("-" * 80)
    print()
    print("🧠 Emergent Intelligence:")
    print()
    print("1. No Leader Needed:")
    print("   → Each boid follows simple local rules")
    print("   → Complex global behavior emerges automatically")
    print()
    print("2. Robust to Perturbations:")
    print("   → Remove some boids, flock still forms")
    print("   → Add obstacles, flock flows around them")
    print()
    print("3. Scalable:")
    print("   → Works with 10 or 10,000 boids")
    print("   → Computational complexity only depends on neighborhood")
    print()
    print("4. Applications:")
    print("   → Computer graphics (movies, games)")
    print("   → Robotics (drone swarms, underwater vehicles)")
    print("   → Understanding animal behavior")
    print("   → Crowd simulation")
    print("   → Traffic flow optimization")
    print()
    print("5. Biological Examples:")
    print("   → Starling murmurations (millions of birds)")
    print("   → Fish schools avoiding predators")
    print("   → Ant colonies finding food")
    print("   → Bacterial colonies spreading")
    print()
    
    print("=" * 80)
    
    return result


if __name__ == "__main__":
    result = run_boid_simulation()
    
    try:
        plt.show()
    except:
        pass




