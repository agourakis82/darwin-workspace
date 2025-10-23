"""Agent-Based Simulation Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict
router = APIRouter()
agent_simulator = None

def set_services(simulator):
    global agent_simulator
    agent_simulator = simulator

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "agent_simulations"}

@router.post("/run")
async def run_simulation(config: Dict = Body(...)):
    if not agent_simulator:
        raise HTTPException(503, "Service not initialized")
    return await agent_simulator.run_simulation(config)
