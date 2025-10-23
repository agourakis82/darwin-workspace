"""
Multi-Agent Simulation Service for Complex Systems Plugin

This service provides multi-agent simulation capabilities including
agent-based modeling, emergent behavior analysis, and collective intelligence.
"""

import logging
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum
import random
from collections import defaultdict
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
import networkx as nx

logger = logging.getLogger(__name__)

class AgentType(Enum):
    """Types of agents"""
    RANDOM_WALKER = "random_walker"
    BOID = "boid"
    CELLULAR_AUTOMATON = "cellular_automaton"
    GAME_THEORY = "game_theory"
    SWARM = "swarm"
    SOCIAL = "social"
    ECONOMIC = "economic"
    BIOLOGICAL = "biological"

class BehaviorType(Enum):
    """Types of agent behaviors"""
    COOPERATIVE = "cooperative"
    COMPETITIVE = "competitive"
    NEUTRAL = "neutral"
    ADAPTIVE = "adaptive"
    EMERGENT = "emergent"

class EnvironmentType(Enum):
    """Types of simulation environments"""
    CONTINUOUS = "continuous"
    DISCRETE = "discrete"
    GRID = "grid"
    NETWORK = "network"
    TORUS = "torus"

@dataclass
class Agent:
    """Individual agent in the simulation"""
    agent_id: str
    agent_type: AgentType
    position: np.ndarray
    velocity: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0]))
    state: Dict[str, Any] = field(default_factory=dict)
    properties: Dict[str, Any] = field(default_factory=dict)
    memory: List[Any] = field(default_factory=list)
    neighbors: List[str] = field(default_factory=list)
    energy: float = 100.0
    age: int = 0

@dataclass
class Environment:
    """Simulation environment"""
    environment_type: EnvironmentType
    dimensions: Tuple[int, int]
    boundaries: Dict[str, Any]
    obstacles: List[Dict[str, Any]] = field(default_factory=list)
    resources: List[Dict[str, Any]] = field(default_factory=list)
    properties: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SimulationState:
    """State of the simulation at a given time"""
    time_step: int
    agents: Dict[str, Agent]
    environment: Environment
    global_state: Dict[str, Any]
    metrics: Dict[str, float]
    events: List[Dict[str, Any]] = field(default_factory=list)

@dataclass
class SimulationResult:
    """Result of a multi-agent simulation"""
    simulation_name: str
    total_steps: int
    final_state: SimulationState
    time_series_data: Dict[str, List[float]]
    agent_trajectories: Dict[str, List[np.ndarray]]
    emergent_patterns: List[Dict[str, Any]]
    collective_metrics: Dict[str, Any]
    convergence_analysis: Dict[str, Any]

class MultiAgentSimulationService:
    """Service for multi-agent simulations"""
    
    def __init__(self):
        self.agent_behaviors = self._initialize_agent_behaviors()
        self.environment_types = self._initialize_environment_types()
        self.interaction_rules = self._initialize_interaction_rules()
        self.analysis_methods = self._initialize_analysis_methods()
        
    def _initialize_agent_behaviors(self) -> Dict[str, Callable]:
        """Initialize agent behavior functions"""
        return {
            "random_walk": self._random_walk_behavior,
            "boid_flocking": self._boid_flocking_behavior,
            "cellular_automaton": self._cellular_automaton_behavior,
            "game_theory": self._game_theory_behavior,
            "swarm_intelligence": self._swarm_intelligence_behavior,
            "social_interaction": self._social_interaction_behavior,
            "economic_trading": self._economic_trading_behavior,
            "biological_evolution": self._biological_evolution_behavior
        }
    
    def _initialize_environment_types(self) -> Dict[str, Dict[str, Any]]:
        """Initialize environment type configurations"""
        return {
            "continuous": {
                "boundary_type": "reflecting",
                "collision_detection": True,
                "spatial_resolution": 0.1
            },
            "discrete": {
                "boundary_type": "periodic",
                "collision_detection": False,
                "spatial_resolution": 1.0
            },
            "grid": {
                "boundary_type": "absorbing",
                "collision_detection": True,
                "spatial_resolution": 1.0
            },
            "network": {
                "boundary_type": "none",
                "collision_detection": False,
                "spatial_resolution": 1.0
            }
        }
    
    def _initialize_interaction_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize interaction rules between agents"""
        return {
            "attraction": {
                "strength": 1.0,
                "range": 5.0,
                "decay": "exponential"
            },
            "repulsion": {
                "strength": -2.0,
                "range": 2.0,
                "decay": "inverse_square"
            },
            "alignment": {
                "strength": 0.5,
                "range": 3.0,
                "decay": "linear"
            },
            "communication": {
                "strength": 1.0,
                "range": 4.0,
                "decay": "step"
            }
        }
    
    def _initialize_analysis_methods(self) -> Dict[str, str]:
        """Initialize analysis methods"""
        return {
            "collective_behavior": "Analysis of emergent collective behaviors",
            "swarm_intelligence": "Analysis of swarm intelligence patterns",
            "phase_transitions": "Detection of phase transitions in agent behavior",
            "network_formation": "Analysis of agent interaction networks",
            "spatial_patterns": "Analysis of spatial pattern formation",
            "temporal_dynamics": "Analysis of temporal dynamics and oscillations",
            "convergence_analysis": "Analysis of system convergence to equilibrium",
            "complexity_metrics": "Calculation of complexity metrics"
        }
    
    def run_simulation(
        self,
        simulation_name: str,
        agents: List[Agent],
        environment: Environment,
        num_steps: int,
        behavior_type: str = "random_walk",
        interaction_rules: Optional[Dict[str, Any]] = None,
        save_frequency: int = 10
    ) -> SimulationResult:
        """
        Run a multi-agent simulation
        
        Args:
            simulation_name: Name of the simulation
            agents: List of agents
            environment: Simulation environment
            num_steps: Number of simulation steps
            behavior_type: Type of agent behavior
            interaction_rules: Custom interaction rules
            save_frequency: Frequency of state saving
            
        Returns:
            Simulation result
        """
        try:
            logger.info(f"Starting simulation: {simulation_name}")
            
            # Initialize simulation state
            agent_dict = {agent.agent_id: agent for agent in agents}
            current_state = SimulationState(
                time_step=0,
                agents=agent_dict,
                environment=environment,
                global_state={},
                metrics={}
            )
            
            # Initialize tracking data
            time_series_data = defaultdict(list)
            agent_trajectories = {agent.agent_id: [agent.position.copy()] for agent in agents}
            
            # Get behavior function
            behavior_func = self.agent_behaviors.get(behavior_type, self._random_walk_behavior)
            
            # Run simulation steps
            for step in range(num_steps):
                # Update agent states
                self._update_agents(current_state, behavior_func, interaction_rules)
                
                # Update environment
                self._update_environment(current_state)
                
                # Calculate metrics
                metrics = self._calculate_metrics(current_state)
                current_state.metrics = metrics
                
                # Save state data
                if step % save_frequency == 0:
                    for metric_name, value in metrics.items():
                        time_series_data[metric_name].append(value)
                    
                    # Save agent trajectories
                    for agent_id, agent in current_state.agents.items():
                        agent_trajectories[agent_id].append(agent.position.copy())
                
                current_state.time_step = step + 1
            
            # Analyze emergent patterns
            emergent_patterns = self._analyze_emergent_patterns(time_series_data, agent_trajectories)
            
            # Calculate collective metrics
            collective_metrics = self._calculate_collective_metrics(current_state, time_series_data)
            
            # Analyze convergence
            convergence_analysis = self._analyze_convergence(time_series_data)
            
            return SimulationResult(
                simulation_name=simulation_name,
                total_steps=num_steps,
                final_state=current_state,
                time_series_data=dict(time_series_data),
                agent_trajectories=agent_trajectories,
                emergent_patterns=emergent_patterns,
                collective_metrics=collective_metrics,
                convergence_analysis=convergence_analysis
            )
            
        except Exception as e:
            logger.error(f"Error running simulation: {e}")
            raise
    
    def _update_agents(
        self,
        state: SimulationState,
        behavior_func: Callable,
        interaction_rules: Optional[Dict[str, Any]]
    ):
        """Update all agents in the simulation"""
        # Update neighbors for each agent
        self._update_neighbors(state)
        
        # Apply behavior to each agent
        for agent_id, agent in state.agents.items():
            # Get neighboring agents
            neighbors = [state.agents[nid] for nid in agent.neighbors if nid in state.agents]
            
            # Apply behavior function
            new_position, new_velocity, new_state = behavior_func(
                agent, neighbors, state.environment, interaction_rules
            )
            
            # Update agent
            agent.position = new_position
            agent.velocity = new_velocity
            agent.state.update(new_state)
            agent.age += 1
            
            # Apply boundary conditions
            self._apply_boundary_conditions(agent, state.environment)
    
    def _update_neighbors(self, state: SimulationState):
        """Update neighbor lists for all agents"""
        agent_list = list(state.agents.values())
        
        for agent in agent_list:
            agent.neighbors = []
            
            for other_agent in agent_list:
                if other_agent.agent_id != agent.agent_id:
                    distance = np.linalg.norm(agent.position - other_agent.position)
                    if distance <= 5.0:  # Interaction radius
                        agent.neighbors.append(other_agent.agent_id)
    
    def _random_walk_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Random walk behavior for agents"""
        # Random velocity change
        velocity_change = np.random.normal(0, 0.1, 2)
        new_velocity = agent.velocity + velocity_change
        
        # Limit maximum velocity
        max_velocity = 2.0
        velocity_magnitude = np.linalg.norm(new_velocity)
        if velocity_magnitude > max_velocity:
            new_velocity = new_velocity / velocity_magnitude * max_velocity
        
        # Update position
        new_position = agent.position + new_velocity
        
        # Update state
        new_state = {
            "energy": agent.energy - 0.1,
            "last_move": "random"
        }
        
        return new_position, new_velocity, new_state
    
    def _boid_flocking_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Boid flocking behavior (separation, alignment, cohesion)"""
        if not neighbors:
            return self._random_walk_behavior(agent, neighbors, environment, interaction_rules)
        
        # Separation: avoid crowding neighbors
        separation = np.array([0.0, 0.0])
        for neighbor in neighbors:
            distance = np.linalg.norm(agent.position - neighbor.position)
            if distance < 2.0:  # Separation distance
                diff = agent.position - neighbor.position
                separation += diff / (distance + 1e-6)
        
        # Alignment: steer towards average heading of neighbors
        alignment = np.array([0.0, 0.0])
        for neighbor in neighbors:
            alignment += neighbor.velocity
        if len(neighbors) > 0:
            alignment /= len(neighbors)
        
        # Cohesion: steer towards average position of neighbors
        cohesion = np.array([0.0, 0.0])
        for neighbor in neighbors:
            cohesion += neighbor.position
        if len(neighbors) > 0:
            cohesion /= len(neighbors)
            cohesion = cohesion - agent.position
        
        # Combine behaviors with weights
        separation_weight = 1.5
        alignment_weight = 1.0
        cohesion_weight = 1.0
        
        new_velocity = (
            separation_weight * separation +
            alignment_weight * alignment +
            cohesion_weight * cohesion
        )
        
        # Limit velocity
        max_velocity = 3.0
        velocity_magnitude = np.linalg.norm(new_velocity)
        if velocity_magnitude > max_velocity:
            new_velocity = new_velocity / velocity_magnitude * max_velocity
        
        # Update position
        new_position = agent.position + new_velocity
        
        # Update state
        new_state = {
            "energy": agent.energy - 0.05,
            "flock_size": len(neighbors),
            "last_move": "flocking"
        }
        
        return new_position, new_velocity, new_state
    
    def _cellular_automaton_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Cellular automaton behavior"""
        # Simple rule: if more than half of neighbors are active, become active
        active_neighbors = sum(1 for n in neighbors if n.state.get("active", False))
        
        if active_neighbors > len(neighbors) / 2:
            new_state = {"active": True, "energy": agent.energy + 0.1}
        else:
            new_state = {"active": False, "energy": agent.energy - 0.1}
        
        # No movement for cellular automaton
        return agent.position, agent.velocity, new_state
    
    def _game_theory_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Game theory behavior (Prisoner's Dilemma)"""
        if not neighbors:
            return agent.position, agent.velocity, agent.state
        
        # Simple Prisoner's Dilemma: cooperate or defect
        cooperation_rate = agent.state.get("cooperation_rate", 0.5)
        
        # Decide action based on cooperation rate
        action = "cooperate" if random.random() < cooperation_rate else "defect"
        
        # Calculate payoff based on neighbor actions
        payoff = 0
        for neighbor in neighbors:
            neighbor_action = neighbor.state.get("last_action", "cooperate")
            
            if action == "cooperate" and neighbor_action == "cooperate":
                payoff += 3  # Mutual cooperation
            elif action == "cooperate" and neighbor_action == "defect":
                payoff += 0  # Sucker's payoff
            elif action == "defect" and neighbor_action == "cooperate":
                payoff += 5  # Temptation
            else:  # Both defect
                payoff += 1  # Mutual defection
        
        # Update cooperation rate based on payoff
        if payoff > 2:  # Good outcome
            new_cooperation_rate = min(1.0, cooperation_rate + 0.1)
        else:  # Poor outcome
            new_cooperation_rate = max(0.0, cooperation_rate - 0.1)
        
        new_state = {
            "cooperation_rate": new_cooperation_rate,
            "last_action": action,
            "payoff": payoff,
            "energy": agent.energy + payoff * 0.1
        }
        
        return agent.position, agent.velocity, new_state
    
    def _swarm_intelligence_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Swarm intelligence behavior (ant colony optimization)"""
        # Find nearest resource
        nearest_resource = None
        min_distance = float('inf')
        
        for resource in environment.resources:
            distance = np.linalg.norm(agent.position - np.array(resource["position"]))
            if distance < min_distance:
                min_distance = distance
                nearest_resource = resource
        
        # Move towards nearest resource
        if nearest_resource:
            direction = np.array(nearest_resource["position"]) - agent.position
            direction = direction / (np.linalg.norm(direction) + 1e-6)
            new_velocity = direction * 2.0
        else:
            # Random exploration
            new_velocity = np.random.normal(0, 1.0, 2)
        
        # Update position
        new_position = agent.position + new_velocity
        
        # Update state
        new_state = {
            "energy": agent.energy - 0.1,
            "target_resource": nearest_resource["id"] if nearest_resource else None,
            "last_move": "swarm"
        }
        
        return new_position, new_velocity, new_state
    
    def _social_interaction_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Social interaction behavior"""
        # Calculate social influence
        social_influence = 0
        for neighbor in neighbors:
            # Influence based on similarity and distance
            similarity = self._calculate_similarity(agent, neighbor)
            distance = np.linalg.norm(agent.position - neighbor.position)
            influence = similarity / (distance + 1e-6)
            social_influence += influence
        
        # Move towards or away from social influence
        if social_influence > 0:
            # Move towards positive influence
            direction = np.random.normal(0, 0.5, 2)
        else:
            # Move away from negative influence
            direction = np.random.normal(0, 0.5, 2)
        
        new_velocity = direction
        new_position = agent.position + new_velocity
        
        new_state = {
            "social_influence": social_influence,
            "energy": agent.energy - 0.05,
            "last_move": "social"
        }
        
        return new_position, new_velocity, new_state
    
    def _economic_trading_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Economic trading behavior"""
        # Simple trading: exchange resources with neighbors
        wealth = agent.state.get("wealth", 100)
        
        for neighbor in neighbors:
            neighbor_wealth = neighbor.state.get("wealth", 100)
            
            # Trade if wealth difference is significant
            if abs(wealth - neighbor_wealth) > 20:
                if wealth > neighbor_wealth:
                    # Give to neighbor
                    trade_amount = min(10, wealth - neighbor_wealth)
                    wealth -= trade_amount
                else:
                    # Receive from neighbor
                    trade_amount = min(10, neighbor_wealth - wealth)
                    wealth += trade_amount
        
        # Move towards areas with higher average wealth
        avg_wealth = np.mean([n.state.get("wealth", 100) for n in neighbors]) if neighbors else wealth
        if avg_wealth > wealth:
            direction = np.random.normal(0, 0.3, 2)
        else:
            direction = np.random.normal(0, 0.1, 2)
        
        new_velocity = direction
        new_position = agent.position + new_velocity
        
        new_state = {
            "wealth": wealth,
            "energy": agent.energy - 0.02,
            "last_move": "economic"
        }
        
        return new_position, new_velocity, new_state
    
    def _biological_evolution_behavior(
        self,
        agent: Agent,
        neighbors: List[Agent],
        environment: Environment,
        interaction_rules: Optional[Dict[str, Any]]
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
        """Biological evolution behavior"""
        # Fitness-based behavior
        fitness = agent.state.get("fitness", 0.5)
        
        # Reproduce if fitness is high and energy is sufficient
        if fitness > 0.8 and agent.energy > 80:
            new_state = {
                "fitness": fitness * 0.9,  # Fitness decreases after reproduction
                "energy": agent.energy - 20,
                "offspring": 1,
                "last_move": "reproduction"
            }
        else:
            # Normal behavior based on fitness
            if fitness > 0.6:
                # High fitness: explore
                direction = np.random.normal(0, 1.0, 2)
            else:
                # Low fitness: conserve energy
                direction = np.random.normal(0, 0.2, 2)
            
            new_velocity = direction
            new_position = agent.position + new_velocity
            
            new_state = {
                "fitness": fitness + np.random.normal(0, 0.01),
                "energy": agent.energy - 0.1,
                "last_move": "evolution"
            }
        
        return new_position, new_velocity, new_state
    
    def _calculate_similarity(self, agent1: Agent, agent2: Agent) -> float:
        """Calculate similarity between two agents"""
        # Simple similarity based on properties
        similarity = 0.0
        
        for key in agent1.properties:
            if key in agent2.properties:
                if agent1.properties[key] == agent2.properties[key]:
                    similarity += 1.0
        
        return similarity / max(len(agent1.properties), 1)
    
    def _apply_boundary_conditions(self, agent: Agent, environment: Environment):
        """Apply boundary conditions to agent"""
        env_config = self.environment_types.get(environment.environment_type.value, {})
        boundary_type = env_config.get("boundary_type", "reflecting")
        
        x, y = agent.position
        width, height = environment.dimensions
        
        if boundary_type == "reflecting":
            if x < 0:
                agent.position[0] = -x
                agent.velocity[0] = -agent.velocity[0]
            elif x > width:
                agent.position[0] = 2 * width - x
                agent.velocity[0] = -agent.velocity[0]
            
            if y < 0:
                agent.position[1] = -y
                agent.velocity[1] = -agent.velocity[1]
            elif y > height:
                agent.position[1] = 2 * height - y
                agent.velocity[1] = -agent.velocity[1]
        
        elif boundary_type == "periodic":
            agent.position[0] = agent.position[0] % width
            agent.position[1] = agent.position[1] % height
        
        elif boundary_type == "absorbing":
            if x < 0 or x > width or y < 0 or y > height:
                agent.energy = 0  # Agent dies at boundary
    
    def _update_environment(self, state: SimulationState):
        """Update environment state"""
        # Simple environment updates
        # In practice, this could include resource regeneration, obstacle movement, etc.
        pass
    
    def _calculate_metrics(self, state: SimulationState) -> Dict[str, float]:
        """Calculate simulation metrics"""
        agents = list(state.agents.values())
        
        if not agents:
            return {}
        
        # Basic metrics
        num_agents = len(agents)
        avg_energy = np.mean([agent.energy for agent in agents])
        avg_velocity = np.mean([np.linalg.norm(agent.velocity) for agent in agents])
        
        # Spatial metrics
        positions = np.array([agent.position for agent in agents])
        center_of_mass = np.mean(positions, axis=0)
        spread = np.mean([np.linalg.norm(pos - center_of_mass) for pos in positions])
        
        # Connectivity metrics
        total_connections = sum(len(agent.neighbors) for agent in agents)
        avg_connections = total_connections / num_agents if num_agents > 0 else 0
        
        return {
            "num_agents": num_agents,
            "avg_energy": avg_energy,
            "avg_velocity": avg_velocity,
            "spread": spread,
            "avg_connections": avg_connections,
            "center_of_mass_x": center_of_mass[0],
            "center_of_mass_y": center_of_mass[1]
        }
    
    def _analyze_emergent_patterns(
        self,
        time_series_data: Dict[str, List[float]],
        agent_trajectories: Dict[str, List[np.ndarray]]
    ) -> List[Dict[str, Any]]:
        """Analyze emergent patterns in the simulation"""
        patterns = []
        
        # Analyze collective movement patterns
        if "center_of_mass_x" in time_series_data and "center_of_mass_y" in time_series_data:
            com_x = time_series_data["center_of_mass_x"]
            com_y = time_series_data["center_of_mass_y"]
            
            # Check for circular motion
            if len(com_x) > 10:
                # Calculate angular momentum
                angular_momentum = []
                for i in range(1, len(com_x)):
                    dx = com_x[i] - com_x[i-1]
                    dy = com_y[i] - com_y[i-1]
                    angular_momentum.append(dx * com_y[i] - dy * com_x[i])
                
                if np.std(angular_momentum) < 0.1 * np.mean(np.abs(angular_momentum)):
                    patterns.append({
                        "type": "circular_motion",
                        "description": "Collective circular motion detected",
                        "strength": np.mean(np.abs(angular_momentum))
                    })
        
        # Analyze clustering patterns
        if "spread" in time_series_data:
            spread_values = time_series_data["spread"]
            if len(spread_values) > 10:
                # Check for clustering (decreasing spread)
                if spread_values[-1] < spread_values[0] * 0.5:
                    patterns.append({
                        "type": "clustering",
                        "description": "Agents forming clusters",
                        "strength": (spread_values[0] - spread_values[-1]) / spread_values[0]
                    })
        
        # Analyze synchronization patterns
        if "avg_velocity" in time_series_data:
            velocity_values = time_series_data["avg_velocity"]
            if len(velocity_values) > 10:
                # Check for velocity synchronization
                velocity_std = np.std(velocity_values[-10:])
                if velocity_std < 0.1:
                    patterns.append({
                        "type": "velocity_synchronization",
                        "description": "Agents synchronizing velocities",
                        "strength": 1.0 / (velocity_std + 1e-6)
                    })
        
        return patterns
    
    def _calculate_collective_metrics(
        self,
        final_state: SimulationState,
        time_series_data: Dict[str, List[float]]
    ) -> Dict[str, Any]:
        """Calculate collective metrics"""
        agents = list(final_state.agents.values())
        
        if not agents:
            return {}
        
        # Calculate network properties
        G = nx.Graph()
        for agent in agents:
            G.add_node(agent.agent_id)
            for neighbor_id in agent.neighbors:
                if neighbor_id in final_state.agents:
                    G.add_edge(agent.agent_id, neighbor_id)
        
        # Network metrics
        network_metrics = {}
        if G.number_of_nodes() > 0:
            network_metrics = {
                "num_components": nx.number_connected_components(G),
                "avg_clustering": nx.average_clustering(G),
                "density": nx.density(G)
            }
            
            if nx.is_connected(G):
                network_metrics["diameter"] = nx.diameter(G)
                network_metrics["avg_path_length"] = nx.average_shortest_path_length(G)
        
        # Collective behavior metrics
        collective_metrics = {
            "survival_rate": len([a for a in agents if a.energy > 0]) / len(agents),
            "avg_final_energy": np.mean([a.energy for a in agents]),
            "energy_distribution": np.std([a.energy for a in agents]),
            "network_metrics": network_metrics
        }
        
        # Time series analysis
        if time_series_data:
            for metric_name, values in time_series_data.items():
                if len(values) > 1:
                    collective_metrics[f"{metric_name}_trend"] = np.polyfit(range(len(values)), values, 1)[0]
                    collective_metrics[f"{metric_name}_volatility"] = np.std(values)
        
        return collective_metrics
    
    def _analyze_convergence(self, time_series_data: Dict[str, List[float]]) -> Dict[str, Any]:
        """Analyze convergence of the simulation"""
        convergence_analysis = {}
        
        for metric_name, values in time_series_data.items():
            if len(values) < 10:
                continue
            
            # Check for convergence using variance of last 20% of data
            last_portion = int(0.2 * len(values))
            if last_portion > 0:
                recent_values = values[-last_portion:]
                variance = np.var(recent_values)
                mean_value = np.mean(recent_values)
                
                # Convergence threshold: coefficient of variation < 0.05
                cv = np.sqrt(variance) / (abs(mean_value) + 1e-6)
                converged = cv < 0.05
                
                convergence_analysis[metric_name] = {
                    "converged": converged,
                    "final_value": mean_value,
                    "coefficient_of_variation": cv,
                    "variance": variance
                }
        
        return convergence_analysis
    
    def create_agent(
        self,
        agent_id: str,
        agent_type: AgentType,
        position: np.ndarray,
        properties: Optional[Dict[str, Any]] = None
    ) -> Agent:
        """Create a new agent"""
        return Agent(
            agent_id=agent_id,
            agent_type=agent_type,
            position=position,
            properties=properties or {}
        )
    
    def create_agents(
        self,
        num_agents: int,
        agent_type: AgentType,
        environment_size: Tuple[float, float],
        properties: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Agent]:
        """Create multiple agents with random initial positions"""
        if num_agents <= 0:
            raise ValueError("Number of agents must be positive")
        
        agents = {}
        for i in range(num_agents):
            position = np.array([
                np.random.uniform(0, environment_size[0]),
                np.random.uniform(0, environment_size[1])
            ])
            agent = self.create_agent(
                agent_id=f"agent_{i:03d}",
                agent_type=agent_type,
                position=position,
                properties=properties
            )
            agents[agent.agent_id] = agent
        
        return agents
    
    def run_simple_simulation(
        self,
        num_agents: int,
        agent_type: AgentType,
        environment_type: EnvironmentType,
        num_steps: int,
        environment_size: Tuple[float, float] = (100, 100)
    ) -> SimulationResult:
        """Simplified simulation API for testing"""
        if num_agents <= 0:
            raise ValueError("Number of agents must be positive")
        if num_steps <= 0:
            raise ValueError("Number of steps must be positive")
        
        # Create agents and environment
        agents = self.create_agents(num_agents, agent_type, environment_size)
        environment = self.create_environment(environment_type, (int(environment_size[0]), int(environment_size[1])))
        
        # Determine behavior from agent type
        behavior_map = {
            AgentType.RANDOM_WALKER: "random_walk",
            AgentType.BOID: "boid_flocking",
            AgentType.SWARM: "swarm_intelligence",
            AgentType.SOCIAL: "social_interaction",
            AgentType.GAME_THEORY: "game_theory",
        }
        behavior = behavior_map.get(agent_type, "random_walk")
        
        # Run simulation
        return self.run_simulation(
            simulation_name=f"{agent_type.value}_sim",
            agents=list(agents.values()),
            environment=environment,
            num_steps=num_steps,
            behavior_type=behavior
        )
    
    def create_environment(
        self,
        environment_type: EnvironmentType,
        dimensions: Tuple[int, int],
        properties: Optional[Dict[str, Any]] = None
    ) -> Environment:
        """Create a new environment"""
        return Environment(
            environment_type=environment_type,
            dimensions=dimensions,
            boundaries={},
            properties=properties or {}
        )
    
    def get_available_behaviors(self) -> List[str]:
        """Get list of available agent behaviors"""
        return list(self.agent_behaviors.keys())
    
    def get_available_environment_types(self) -> List[str]:
        """Get list of available environment types"""
        return list(self.environment_types.keys())



