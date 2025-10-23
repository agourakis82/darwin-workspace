import pytest

from app.auth.manager import AuthManager

pytestmark = pytest.mark.unit


@pytest.mark.asyncio
async def test_auth_manager_lifecycle():
    manager = AuthManager()

    initial_status = await manager.health_check()
    assert initial_status == {"healthy": False, "status": "offline"}

    await manager.initialize()
    assert manager.enabled is True

    running_status = await manager.health_check()
    assert running_status == {"healthy": True, "status": "operational"}

    await manager.shutdown()
    assert manager.enabled is False

    final_status = await manager.health_check()
    assert final_status == {"healthy": False, "status": "offline"}
