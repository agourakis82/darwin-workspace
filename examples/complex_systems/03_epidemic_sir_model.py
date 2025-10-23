"""
Example 3: Epidemic Modeling on Networks (SIR Model)
====================================================

This example demonstrates how diseases spread through contact networks.
We'll simulate an epidemic using the SIR (Susceptible-Infected-Recovered) model
on a social network.

Scientific Context:
------------------
The SIR model divides population into three compartments:
- S: Susceptible (can catch disease)
- I: Infected (sick, can spread disease)
- R: Recovered (immune, can't spread or catch)

Network structure dramatically affects epidemic dynamics!
"""

import numpy as np
import matplotlib.pyplot as plt
from darwin.backend.kec_unified_api.app.plugins.complex_systems.services.network_analyzer import NetworkAnalyzer
from darwin.backend.kec_unified_api.app.plugins.complex_systems.models.network_models import (
    Network, NetworkNode, NetworkEdge, NodeType, EdgeType
)


def create_contact_network(num_people=50, avg_contacts=4):
    """Create a social contact network"""
    
    # Create nodes (people)
    nodes = [
        NetworkNode(
            id=f"person_{i}",
            label=f"Person {i}",
            node_type=NodeType.PERSON,
            attributes={"state": "S", "days_infected": 0}  # Start susceptible
        )
        for i in range(num_people)
    ]
    
    # Create random contacts (edges)
    edges = []
    edge_id = 0
    
    # Each person has approximately avg_contacts contacts
    for i in range(num_people):
        num_contacts = np.random.poisson(avg_contacts)
        contacts = np.random.choice(
            [j for j in range(num_people) if j != i],
            size=min(num_contacts, num_people-1),
            replace=False
        )
        
        for j in contacts:
            # Avoid duplicate edges
            if i < j:
                edges.append(NetworkEdge(
                    source=f"person_{i}",
                    target=f"person_{j}",
                    edge_type=EdgeType.UNDIRECTED,
                    weight=1.0
                ))
                edge_id += 1
    
    return Network(
        network_id="contact_network",
        nodes=nodes,
        edges=edges,
        directed=False,
        weighted=False
    )


def simulate_sir_epidemic(network, patient_zero_id, transmission_prob=0.3, recovery_days=7, num_days=60):
    """
    Simulate SIR epidemic on a network
    
    Parameters:
    -----------
    network : Network
        Contact network
    patient_zero_id : str
        ID of initial infected person
    transmission_prob : float
        Probability of transmission per contact per day
    recovery_days : int
        Days until recovery
    num_days : int
        Total simulation days
    """
    
    # Initialize states
    states = {node.id: {"state": "S", "days_infected": 0} 
              for node in network.nodes}
    
    # Infect patient zero
    states[patient_zero_id]["state"] = "I"
    states[patient_zero_id]["days_infected"] = 1
    
    # Track time series
    history = {"S": [], "I": [], "R": []}
    
    # Build adjacency for fast lookup
    neighbors = {node.id: [] for node in network.nodes}
    for edge in network.edges:
        neighbors[edge.source].append(edge.target)
        neighbors[edge.target].append(edge.source)
    
    # Simulate day by day
    for day in range(num_days):
        # Count current states
        s_count = sum(1 for s in states.values() if s["state"] == "S")
        i_count = sum(1 for s in states.values() if s["state"] == "I")
        r_count = sum(1 for s in states.values() if s["state"] == "R")
        
        history["S"].append(s_count)
        history["I"].append(i_count)
        history["R"].append(r_count)
        
        # No more infections possible
        if i_count == 0:
            # Fill rest of history
            for _ in range(day, num_days):
                history["S"].append(s_count)
                history["I"].append(i_count)
                history["R"].append(r_count)
            break
        
        # Process infections and recoveries
        new_infections = []
        new_recoveries = []
        
        for person_id, state in states.items():
            if state["state"] == "I":
                # Check for recovery
                state["days_infected"] += 1
                if state["days_infected"] >= recovery_days:
                    new_recoveries.append(person_id)
                
                # Try to infect neighbors
                for neighbor_id in neighbors[person_id]:
                    if states[neighbor_id]["state"] == "S":
                        if np.random.random() < transmission_prob:
                            new_infections.append(neighbor_id)
        
        # Apply state changes
        for person_id in new_infections:
            states[person_id]["state"] = "I"
            states[person_id]["days_infected"] = 1
        
        for person_id in new_recoveries:
            states[person_id]["state"] = "R"
    
    return history, states


def analyze_epidemic():
    """Run and analyze epidemic simulation"""
    
    print("=" * 80)
    print("EPIDEMIC MODELING: SIR MODEL ON CONTACT NETWORKS")
    print("=" * 80)
    print()
    
    # Create contact network
    num_people = 100
    avg_contacts = 5
    
    print("1. NETWORK SETUP")
    print("-" * 80)
    print()
    print(f"• Population: {num_people} people")
    print(f"• Average contacts per person: {avg_contacts}")
    print()
    
    network = create_contact_network(num_people, avg_contacts)
    print(f"✓ Created contact network with {len(network.edges)} connections")
    print()
    
    # Analyze network structure
    analyzer = NetworkAnalyzer()
    topology = analyzer.calculate_network_topology(network)
    
    print(f"• Network density: {topology.density:.3f}")
    print(f"• Average clustering: {topology.average_clustering:.3f}")
    print(f"• Is connected: {topology.is_connected}")
    print()
    
    # Run simulation
    print("2. EPIDEMIC SIMULATION")
    print("-" * 80)
    print()
    
    # Simulation parameters
    transmission_prob = 0.2  # 20% chance per contact per day
    recovery_days = 10       # 10 days to recover
    num_days = 90
    
    print("📊 Epidemic Parameters:")
    print(f"  • Transmission probability: {transmission_prob:.0%}")
    print(f"  • Recovery time: {recovery_days} days")
    print(f"  • Simulation period: {num_days} days")
    print()
    
    # Start with patient zero (random central person)
    centrality = analyzer.calculate_centrality_measures(network, measures=["degree"])
    patient_zero = max(centrality.degree_centrality.items(), key=lambda x: x[1])[0]
    
    print(f"🦠 Patient Zero: {patient_zero}")
    print(f"   (Most connected person - worst case scenario)")
    print()
    
    print("⚙️  Running epidemic simulation...")
    history, final_states = simulate_sir_epidemic(
        network, patient_zero, transmission_prob, recovery_days, num_days
    )
    print("✓ Simulation complete")
    print()
    
    # Analyze results
    print("3. EPIDEMIC DYNAMICS")
    print("-" * 80)
    print()
    
    peak_infected = max(history["I"])
    peak_day = history["I"].index(peak_infected)
    total_infected = history["R"][-1] + history["I"][-1]
    attack_rate = total_infected / num_people
    
    print(f"• Peak infections: {peak_infected} people on day {peak_day}")
    print(f"• Total infected (ever): {total_infected} people")
    print(f"• Attack rate: {attack_rate:.1%} of population")
    print(f"• Final state:")
    print(f"  - Susceptible: {history['S'][-1]}")
    print(f"  - Infected: {history['I'][-1]}")
    print(f"  - Recovered: {history['R'][-1]}")
    print()
    
    # Visualization
    print("4. VISUALIZATION")
    print("-" * 80)
    print()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # SIR curves
    days = list(range(len(history["S"])))
    ax1.plot(days, history["S"], 'b-', linewidth=2, label='Susceptible')
    ax1.plot(days, history["I"], 'r-', linewidth=2, label='Infected')
    ax1.plot(days, history["R"], 'g-', linewidth=2, label='Recovered')
    ax1.axvline(x=peak_day, color='k', linestyle='--', alpha=0.5, label=f'Peak (day {peak_day})')
    ax1.set_xlabel('Days')
    ax1.set_ylabel('Number of People')
    ax1.set_title('SIR Epidemic Dynamics')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Percentage view
    total = num_people
    ax2.fill_between(days, 0, np.array(history["S"])/total*100, color='b', alpha=0.3, label='Susceptible')
    ax2.fill_between(days, np.array(history["S"])/total*100, 
                     (np.array(history["S"])+np.array(history["I"]))/total*100,
                     color='r', alpha=0.3, label='Infected')
    ax2.fill_between(days, (np.array(history["S"])+np.array(history["I"]))/total*100,
                     100, color='g', alpha=0.3, label='Recovered')
    ax2.set_xlabel('Days')
    ax2.set_ylabel('Percentage of Population')
    ax2.set_title('Epidemic Progression (Stacked %)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim([0, 100])
    
    plt.tight_layout()
    
    output_file = "sir_epidemic.png"
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"✓ Visualization saved to: {output_file}")
    print()
    
    # Key insights
    print("5. PUBLIC HEALTH INSIGHTS")
    print("-" * 80)
    print()
    print("🏥 Key Findings:")
    print()
    print(f"1. Epidemic Peak: Day {peak_day}")
    print(f"   → Healthcare system needs maximum capacity by day {peak_day}")
    print()
    print(f"2. Attack Rate: {attack_rate:.1%}")
    print(f"   → {attack_rate:.1%} of population will eventually get infected")
    print()
    print(f"3. Network Structure Matters:")
    if topology.average_clustering > 0.3:
        print(f"   → High clustering ({topology.average_clustering:.2f}) creates local outbreaks")
        print(f"   → Targeted interventions in clusters could be effective")
    else:
        print(f"   → Low clustering ({topology.average_clustering:.2f}) spreads more uniformly")
        print(f"   → Population-wide measures more important")
    print()
    print(f"4. Intervention Strategies:")
    print(f"   → Reducing contacts by 50% could cut attack rate significantly")
    print(f"   → Isolating high-degree nodes (hubs) most effective")
    print(f"   → Early intervention critical (before day {peak_day//2})")
    print()
    
    print("=" * 80)
    
    return history, final_states


if __name__ == "__main__":
    history, states = analyze_epidemic()
    
    try:
        plt.show()
    except:
        pass

