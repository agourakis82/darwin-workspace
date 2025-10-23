"""
Example 1: Social Network Analysis
===================================

This example demonstrates how to analyze social networks using the Complex Systems plugin.
We'll analyze a small social network to find influential people and communities.

Scientific Context:
------------------
Social network analysis helps understand:
- Information flow in organizations
- Influence patterns in communities
- Community structures
- Key individuals (influencers, connectors)
"""

from darwin.backend.kec_unified_api.app.plugins.complex_systems.services.network_analyzer import NetworkAnalyzer
from darwin.backend.kec_unified_api.app.plugins.complex_systems.models.network_models import (
    Network, NetworkNode, NetworkEdge, NodeType, EdgeType
)

def create_sample_social_network():
    """Create a sample social network of researchers"""
    
    # Define researchers
    nodes = [
        NetworkNode(id="alice", label="Alice", node_type=NodeType.PERSON, attributes={"role": "Principal Investigator"}),
        NetworkNode(id="bob", label="Bob", node_type=NodeType.PERSON, attributes={"role": "Postdoc"}),
        NetworkNode(id="carol", label="Carol", node_type=NodeType.PERSON, attributes={"role": "PhD Student"}),
        NetworkNode(id="david", label="David", node_type=NodeType.PERSON, attributes={"role": "PhD Student"}),
        NetworkNode(id="eve", label="Eve", node_type=NodeType.PERSON, attributes={"role": "Postdoc"}),
        NetworkNode(id="frank", label="Frank", node_type=NodeType.PERSON, attributes={"role": "PhD Student"}),
        NetworkNode(id="grace", label="Grace", node_type=NodeType.PERSON, attributes={"role": "Research Assistant"}),
        NetworkNode(id="henry", label="Henry", node_type=NodeType.PERSON, attributes={"role": "PhD Student"}),
    ]
    
    # Define collaborations (edges = co-authorship)
    edges = [
        NetworkEdge(source="alice", target="bob", edge_type=EdgeType.UNDIRECTED, weight=5.0),  # 5 papers together
        NetworkEdge(source="alice", target="carol", edge_type=EdgeType.UNDIRECTED, weight=3.0),
        NetworkEdge(source="alice", target="eve", edge_type=EdgeType.UNDIRECTED, weight=4.0),
        NetworkEdge(source="bob", target="carol", edge_type=EdgeType.UNDIRECTED, weight=2.0),
        NetworkEdge(source="bob", target="david", edge_type=EdgeType.UNDIRECTED, weight=3.0),
        NetworkEdge(source="carol", target="david", edge_type=EdgeType.UNDIRECTED, weight=4.0),
        NetworkEdge(source="eve", target="frank", edge_type=EdgeType.UNDIRECTED, weight=3.0),
        NetworkEdge(source="eve", target="grace", edge_type=EdgeType.UNDIRECTED, weight=2.0),
        NetworkEdge(source="frank", target="henry", edge_type=EdgeType.UNDIRECTED, weight=2.0),
    ]
    
    return Network(
        network_id="research_lab",
        nodes=nodes,
        edges=edges,
        directed=False,
        weighted=True,
        properties={"description": "Research collaboration network"}
    )


def analyze_social_network():
    """Analyze the social network"""
    
    print("=" * 80)
    print("SOCIAL NETWORK ANALYSIS EXAMPLE")
    print("=" * 80)
    print()
    
    # Create network
    network = create_sample_social_network()
    print(f"✓ Created network with {len(network.nodes)} researchers")
    print(f"✓ Total collaborations: {len(network.edges)}")
    print()
    
    # Initialize analyzer
    analyzer = NetworkAnalyzer()
    
    # 1. Calculate centrality measures (find influential people)
    print("1. CENTRALITY ANALYSIS (Who are the key people?)")
    print("-" * 80)
    
    centrality = analyzer.calculate_centrality_measures(
        network,
        measures=["degree", "betweenness", "closeness"]
    )
    
    # Degree centrality (number of collaborations)
    print("\n📊 Degree Centrality (Most Connected):")
    degree_sorted = sorted(centrality.degree_centrality.items(), key=lambda x: x[1], reverse=True)
    for person, score in degree_sorted[:3]:
        print(f"  {person:10s}: {score:.3f}")
    
    # Betweenness centrality (bridges between groups)
    print("\n🌉 Betweenness Centrality (Bridges/Connectors):")
    betweenness_sorted = sorted(centrality.betweenness_centrality.items(), key=lambda x: x[1], reverse=True)
    for person, score in betweenness_sorted[:3]:
        print(f"  {person:10s}: {score:.3f}")
    
    # Closeness centrality (reach to everyone)
    print("\n🎯 Closeness Centrality (Fastest Reach):")
    closeness_sorted = sorted(centrality.closeness_centrality.items(), key=lambda x: x[1], reverse=True)
    for person, score in closeness_sorted[:3]:
        print(f"  {person:10s}: {score:.3f}")
    
    print()
    
    # 2. Detect communities (research groups)
    print("2. COMMUNITY DETECTION (Research Groups)")
    print("-" * 80)
    
    communities = analyzer.detect_communities(network, algorithm="louvain")
    
    print(f"\n✓ Found {communities.num_communities} research groups")
    print(f"✓ Network modularity: {communities.modularity:.3f}")
    print(f"  (Higher modularity = more distinct groups)")
    print()
    
    for community_id, members in communities.communities.items():
        print(f"Group {community_id + 1}: {', '.join(members)}")
    
    print()
    
    # 3. Network topology
    print("3. NETWORK TOPOLOGY (Overall Structure)")
    print("-" * 80)
    
    topology = analyzer.calculate_network_topology(network)
    
    print(f"\n• Network density: {topology.density:.3f}")
    print(f"  (How interconnected: 0=sparse, 1=complete)")
    print(f"\n• Average clustering coefficient: {topology.average_clustering:.3f}")
    print(f"  (How much people cluster together)")
    print(f"\n• Average path length: {topology.average_path_length:.2f}")
    print(f"  (Average 'degrees of separation')")
    print(f"\n• Network diameter: {topology.diameter}")
    print(f"  (Maximum distance between any two people)")
    
    print()
    
    # 4. Practical insights
    print("4. PRACTICAL INSIGHTS")
    print("-" * 80)
    print()
    print("🔍 Key Findings:")
    print()
    
    # Find the most central person
    most_connected = degree_sorted[0][0]
    print(f"1. Most Connected: {most_connected}")
    print(f"   → Best person to spread information quickly")
    print()
    
    # Find the best connector
    best_connector = betweenness_sorted[0][0]
    print(f"2. Best Connector: {best_connector}")
    print(f"   → Key person linking different groups")
    print()
    
    # Community insights
    print(f"3. {communities.num_communities} distinct research groups identified")
    print(f"   → Consider cross-group collaborations to increase innovation")
    print()
    
    # Network health
    if topology.density < 0.3:
        print(f"4. Network is relatively sparse (density={topology.density:.3f})")
        print(f"   → More collaborations could improve knowledge sharing")
    else:
        print(f"4. Network is well-connected (density={topology.density:.3f})")
        print(f"   → Good knowledge flow within the lab")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    analyze_social_network()

