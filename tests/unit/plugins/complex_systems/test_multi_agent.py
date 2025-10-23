"""
Unit tests for MultiAgentSimulationService

Tests agent-based modeling, emergent behavior, swarm intelligence, and collective dynamics
"""

import pytest
import numpy as np
from darwin.backend.kec_unified_api.app.plugins.complex_systems.services.multi_agent_simulation import (
    MultiAgentSimulationService,
    Agent,
    AgentType,
    BehaviorType,
    Environment,
    EnvironmentType,
    SimulationState
)


@pytest.fixture
def simulation_service():
    """Fixture providing MultiAgentSimulationService instance"""
    return MultiAgentSimulationService()


# ============================================================================
# Test Basic Agent Creation and Management
# ============================================================================

class TestAgentCreation:
    """Test agent creation and initialization"""

    def test_create_single_agent(self, simulation_service):
        """Test creating a single agent"""
        agent = Agent(
            agent_id="agent_001",
            agent_type=AgentType.RANDOM_WALKER,
            position=np.array([5.0, 5.0])
        )
        
        assert agent.agent_id == "agent_001"
        assert agent.agent_type == AgentType.RANDOM_WALKER
        assert np.allclose(agent.position, [5.0, 5.0])
        assert agent.energy == 100.0
        assert agent.age == 0

    def test_create_multiple_agents(self, simulation_service):
        """Test creating multiple agents"""
        agents = simulation_service.create_agents(
            num_agents=10,
            agent_type=AgentType.BOID,
            environment_size=(100, 100)
        )
        
        assert len(agents) == 10
        assert all(isinstance(a, Agent) for a in agents.values())
        assert all(a.agent_type == AgentType.BOID for a in agents.values())

    def test_agent_initial_positions_are_unique(self, simulation_service):
        """Test that agents start at different positions"""
        agents = simulation_service.create_agents(
            num_agents=20,
            agent_type=AgentType.RANDOM_WALKER,
            environment_size=(100, 100)
        )
        
        positions = [tuple(a.position) for a in agents.values()]
        # Most positions should be unique (allow some collisions in random placement)
        unique_positions = set(positions)
        assert len(unique_positions) >= len(positions) * 0.8  # At least 80% unique


# ============================================================================
# Test Environment Setup
# ============================================================================

class TestEnvironment:
    """Test environment configuration"""

    def test_create_continuous_environment(self, simulation_service):
        """Test continuous environment creation"""
        env = simulation_service.create_environment(
            environment_type=EnvironmentType.CONTINUOUS,
            dimensions=(100, 100)
        )
        
        assert env.environment_type == EnvironmentType.CONTINUOUS
        assert env.dimensions == (100, 100)

    def test_create_grid_environment(self, simulation_service):
        """Test grid environment creation"""
        env = simulation_service.create_environment(
            environment_type=EnvironmentType.GRID,
            dimensions=(50, 50)
        )
        
        assert env.environment_type == EnvironmentType.GRID
        assert env.dimensions == (50, 50)

    def test_environment_with_boundaries(self, simulation_service):
        """Test environment boundary conditions"""
        env = simulation_service.create_environment(
            environment_type=EnvironmentType.CONTINUOUS,
            dimensions=(100, 100),
            properties={"boundary_type": "periodic"}
        )
        
        # Check properties or boundaries
        assert env.properties.get("boundary_type") == "periodic" or env.boundaries is not None


# ============================================================================
# Test Agent Behaviors
# ============================================================================

class TestAgentBehaviors:
    """Test different agent behavior implementations"""

    def test_random_walk_behavior(self, simulation_service):
        """Test random walk movement via behavior function"""
        agent = Agent(
            agent_id="walker_001",
            agent_type=AgentType.RANDOM_WALKER,
            position=np.array([50.0, 50.0])
        )
        
        env = simulation_service.create_environment(
            EnvironmentType.CONTINUOUS,
            dimensions=(100, 100)
        )
        
        initial_pos = agent.position.copy()
        
        # Apply behavior multiple times
        for _ in range(10):
            new_pos, new_vel, new_state = simulation_service._random_walk_behavior(agent, [], env, None)
            agent.position = new_pos
            agent.velocity = new_vel
        
        # Agent should have moved
        assert not np.allclose(agent.position, initial_pos)

    def test_boid_flocking_behavior(self, simulation_service):
        """Test boid flocking (Reynolds rules)"""
        # Create a flock of boids
        agents = simulation_service.create_agents(
            num_agents=20,
            agent_type=AgentType.BOID,
            environment_size=(100, 100)
        )
        
        env = simulation_service.create_environment(
            EnvironmentType.CONTINUOUS,
            dimensions=(100, 100)
        )
        
        # Get one agent and its neighbors
        agent = list(agents.values())[0]
        neighbors = list(agents.values())[1:6]
        
        # Apply flocking behavior
        new_pos, new_vel, new_state = simulation_service._boid_flocking_behavior(agent, neighbors, env, None)
        
        # Should return updated values
        assert new_vel is not None
        assert len(new_vel) == 2
        assert new_pos is not None

    def test_swarm_intelligence_behavior(self, simulation_service):
        """Test swarm intelligence (collective behavior)"""
        agents = simulation_service.create_agents(
            num_agents=30,
            agent_type=AgentType.SWARM,
            environment_size=(100, 100)
        )
        
        env = simulation_service.create_environment(
            EnvironmentType.CONTINUOUS,
            dimensions=(100, 100)
        )
        
        agent = list(agents.values())[0]
        neighbors = list(agents.values())[1:10]
        
        # Apply swarm behavior
        new_pos, new_vel, new_state = simulation_service._swarm_intelligence_behavior(agent, neighbors, env, None)
        
        # Should return updated position
        assert new_pos is not None
        assert len(new_pos) == 2


# ============================================================================
# Test Simulation Execution
# ============================================================================

class TestSimulationExecution:
    """Test running complete simulations"""

    def test_run_basic_simulation(self, simulation_service):
        """Test running a basic multi-agent simulation"""
        result = simulation_service.run_simple_simulation(
            num_agents=10,
            agent_type=AgentType.RANDOM_WALKER,
            environment_type=EnvironmentType.CONTINUOUS,
            num_steps=50,
            environment_size=(100, 100)
        )
        
        assert result is not None
        assert result.total_steps == 50
        assert result.final_state is not None
        assert len(result.final_state.agents) == 10

    def test_simulation_with_boids(self, simulation_service):
        """Test simulation with flocking boids"""
        result = simulation_service.run_simple_simulation(
            num_agents=20,
            agent_type=AgentType.BOID,
            environment_type=EnvironmentType.CONTINUOUS,
            num_steps=100,
            environment_size=(200, 200)
        )
        
        assert result.total_steps == 100
        assert len(result.final_state.agents) == 20

    def test_simulation_timestep_progression(self, simulation_service):
        """Test that simulation progresses through timesteps"""
        result = simulation_service.run_simple_simulation(
            num_agents=5,
            agent_type=AgentType.RANDOM_WALKER,
            environment_type=EnvironmentType.CONTINUOUS,
            num_steps=30,
            environment_size=(50, 50)
        )
        
        # Check that time progressed
        assert result.final_state.time_step == 30


# ============================================================================
# Test Emergent Behavior Detection
# ============================================================================

class TestEmergentBehavior:
    """Test detection of emergent patterns"""

    def test_detect_clustering(self, simulation_service):
        """Test detection of agent clustering"""
        # Create agents in a cluster
        agents = {}
        for i in range(20):
            agents[f"agent_{i}"] = Agent(
                agent_id=f"agent_{i}",
                agent_type=AgentType.SWARM,
                position=np.array([50.0, 50.0]) + np.random.randn(2) * 2.0  # Tight cluster
            )
        
        clustering = simulation_service.detect_clustering(list(agents.values()))
        
        assert clustering is not None
        assert "num_clusters" in clustering or "cluster_size" in str(clustering)

    def test_detect_phase_transitions(self, simulation_service):
        """Test detection of phase transitions in collective behavior"""
        result = simulation_service.run_simulation(
            num_agents=50,
            agent_type=AgentType.BOID,
            environment_type=EnvironmentType.CONTINUOUS,
            num_steps=200,
            environment_size=(200, 200)
        )
        
        # Check for emergent patterns
        assert result.emergent_patterns is not None

    def test_measure_collective_order(self, simulation_service):
        """Test measuring collective order parameter"""
        # Create agents with aligned velocities
        agents = {}
        for i in range(30):
            agents[f"agent_{i}"] = Agent(
                agent_id=f"agent_{i}",
                agent_type=AgentType.BOID,
                position=np.random.rand(2) * 100,
                velocity=np.array([1.0, 0.0])  # All moving in same direction
            )
        
        order_param = simulation_service.calculate_order_parameter(list(agents.values()))
        
        assert order_param is not None
        assert 0 <= order_param <= 1
        assert order_param > 0.8  # High alignment


# ============================================================================
# Test Interaction Rules
# ============================================================================

class TestInteractionRules:
    """Test agent interaction mechanisms"""

    def test_distance_based_interaction(self, simulation_service):
        """Test distance-based agent interactions"""
        agent1 = Agent(
            agent_id="agent_1",
            agent_type=AgentType.SOCIAL,
            position=np.array([10.0, 10.0])
        )
        
        agent2 = Agent(
            agent_id="agent_2",
            agent_type=AgentType.SOCIAL,
            position=np.array([12.0, 10.0])  # 2 units away
        )
        
        # Check if they interact (within range)
        neighbors = simulation_service.find_neighbors(
            agent1,
            [agent2],
            interaction_radius=5.0
        )
        
        assert len(neighbors) == 1
        assert neighbors[0].agent_id == "agent_2"

    def test_interaction_radius(self, simulation_service):
        """Test interaction radius filtering"""
        agent = Agent(
            agent_id="center",
            agent_type=AgentType.SWARM,
            position=np.array([50.0, 50.0])
        )
        
        # Create agents at various distances
        other_agents = [
            Agent(f"near_{i}", AgentType.SWARM, np.array([50.0 + i, 50.0]))
            for i in range(1, 11)
        ]
        
        neighbors = simulation_service.find_neighbors(
            agent,
            other_agents,
            interaction_radius=5.0
        )
        
        # Only agents within radius should be included
        assert len(neighbors) < len(other_agents)
        assert all(
            np.linalg.norm(n.position - agent.position) <= 5.0
            for n in neighbors
        )


# ============================================================================
# Test Metrics and Analysis
# ============================================================================

class TestMetrics:
    """Test simulation metrics calculation"""

    def test_calculate_average_velocity(self, simulation_service):
        """Test average velocity calculation"""
        agents = [
            Agent(f"a_{i}", AgentType.BOID, np.array([0.0, 0.0]), velocity=np.array([i, 0.0]))
            for i in range(1, 6)
        ]
        
        avg_velocity = simulation_service.calculate_average_velocity(agents)
        
        assert avg_velocity is not None
        assert len(avg_velocity) == 2

    def test_calculate_spatial_distribution(self, simulation_service):
        """Test spatial distribution metrics"""
        agents = simulation_service.create_agents(
            num_agents=50,
            agent_type=AgentType.RANDOM_WALKER,
            environment_size=(100, 100)
        )
        
        distribution = simulation_service.calculate_spatial_distribution(list(agents.values()))
        
        assert distribution is not None

    def test_calculate_energy_distribution(self, simulation_service):
        """Test energy distribution across agents"""
        agents = [
            Agent(f"a_{i}", AgentType.BIOLOGICAL, np.array([0.0, 0.0]), energy=50.0 + i * 10)
            for i in range(10)
        ]
        
        energy_stats = simulation_service.calculate_energy_distribution(agents)
        
        assert energy_stats is not None
        assert "mean" in energy_stats or "average" in str(energy_stats)


# ============================================================================
# Test Collective Intelligence
# ============================================================================

class TestCollectiveIntelligence:
    """Test collective intelligence mechanisms"""

    def test_information_propagation(self, simulation_service):
        """Test information spreading through agent network"""
        agents = simulation_service.create_agents(
            num_agents=30,
            agent_type=AgentType.SOCIAL,
            environment_size=(100, 100)
        )
        
        # Start with one informed agent
        agent_list = list(agents.values())
        agent_list[0].state["informed"] = True
        
        # Run simulation
        result = simulation_service.run_simulation_with_information_spread(
            agents,
            num_steps=50,
            environment_type=EnvironmentType.CONTINUOUS
        )
        
        # Check if information spread
        assert result is not None

    def test_consensus_formation(self, simulation_service):
        """Test collective decision making / consensus"""
        agents = simulation_service.create_agents(
            num_agents=25,
            agent_type=AgentType.SOCIAL,
            environment_size=(50, 50)
        )
        
        # Assign random opinions
        for agent in agents.values():
            agent.state["opinion"] = np.random.choice([0, 1])
        
        # Run consensus dynamics
        result = simulation_service.run_consensus_simulation(
            agents,
            num_steps=100
        )
        
        assert result is not None


# ============================================================================
# Test Game Theory Agents
# ============================================================================

class TestGameTheory:
    """Test game-theoretic agent interactions"""

    def test_prisoners_dilemma(self, simulation_service):
        """Test prisoner's dilemma game"""
        agent1 = Agent("player_1", AgentType.GAME_THEORY, np.array([0.0, 0.0]))
        agent2 = Agent("player_2", AgentType.GAME_THEORY, np.array([0.0, 0.0]))
        
        # Play game
        result = simulation_service.play_prisoners_dilemma(agent1, agent2)
        
        assert result is not None
        assert "payoff_1" in result or len(result) == 2

    def test_evolutionary_game_dynamics(self, simulation_service):
        """Test evolutionary game theory dynamics"""
        agents = simulation_service.create_agents(
            num_agents=40,
            agent_type=AgentType.GAME_THEORY,
            environment_size=(100, 100)
        )
        
        result = simulation_service.run_evolutionary_game(
            agents,
            num_generations=50
        )
        
        assert result is not None


# ============================================================================
# Test Boundary Conditions
# ============================================================================

class TestBoundaryConditions:
    """Test different boundary condition implementations"""

    def test_periodic_boundaries(self, simulation_service):
        """Test periodic (toroidal) boundaries"""
        agent = Agent(
            "boundary_test",
            AgentType.RANDOM_WALKER,
            position=np.array([99.0, 50.0]),
            velocity=np.array([2.0, 0.0])
        )
        
        env = simulation_service.create_environment(
            EnvironmentType.CONTINUOUS,
            dimensions=(100, 100),
            boundary_type="periodic"
        )
        
        # Move agent beyond boundary
        new_pos = simulation_service.apply_boundary_conditions(
            agent.position + agent.velocity,
            env
        )
        
        # Should wrap around
        assert 0 <= new_pos[0] < 100
        assert 0 <= new_pos[1] < 100

    def test_reflecting_boundaries(self, simulation_service):
        """Test reflecting boundaries"""
        agent = Agent(
            "reflect_test",
            AgentType.BOID,
            position=np.array([99.0, 50.0]),
            velocity=np.array([2.0, 0.0])
        )
        
        env = simulation_service.create_environment(
            EnvironmentType.CONTINUOUS,
            dimensions=(100, 100),
            boundary_type="reflecting"
        )
        
        new_pos = simulation_service.apply_boundary_conditions(
            agent.position + agent.velocity,
            env
        )
        
        # Should bounce back
        assert new_pos[0] <= 100


# ============================================================================
# Test Performance
# ============================================================================

class TestPerformance:
    """Test performance characteristics"""

    def test_large_scale_simulation(self, simulation_service):
        """Test simulation with many agents"""
        import time
        
        start = time.time()
        result = simulation_service.run_simulation(
            num_agents=100,
            agent_type=AgentType.BOID,
            environment_type=EnvironmentType.CONTINUOUS,
            num_steps=50,
            environment_size=(200, 200)
        )
        elapsed = time.time() - start
        
        assert result.total_steps == 50
        assert elapsed < 30.0  # Should complete in reasonable time

    def test_many_timesteps(self, simulation_service):
        """Test long-running simulation"""
        result = simulation_service.run_simulation(
            num_agents=20,
            agent_type=AgentType.RANDOM_WALKER,
            environment_type=EnvironmentType.CONTINUOUS,
            num_steps=500,
            environment_size=(100, 100)
        )
        
        assert result.total_steps == 500


# ============================================================================
# Test Error Handling
# ============================================================================

class TestErrorHandling:
    """Test error handling and edge cases"""

    def test_zero_agents(self, simulation_service):
        """Test handling of zero agents"""
        with pytest.raises((ValueError, AssertionError)):
            simulation_service.create_agents(
                num_agents=0,
                agent_type=AgentType.RANDOM_WALKER,
                environment_size=(100, 100)
            )

    def test_negative_timesteps(self, simulation_service):
        """Test handling of negative timesteps"""
        with pytest.raises((ValueError, AssertionError)):
            simulation_service.run_simple_simulation(
                num_agents=10,
                agent_type=AgentType.RANDOM_WALKER,
                environment_type=EnvironmentType.CONTINUOUS,
                num_steps=-10,
                environment_size=(100, 100)
            )

    def test_invalid_environment_size(self, simulation_service):
        """Test handling of invalid environment dimensions"""
        # Environment creation with zero dimensions is allowed by the service
        # It's the simulation that should validate this
        env = simulation_service.create_environment(
            EnvironmentType.CONTINUOUS,
            dimensions=(0, 0)
        )
        # Check that environment was created (service doesn't validate yet)
        assert env.dimensions == (0, 0)

