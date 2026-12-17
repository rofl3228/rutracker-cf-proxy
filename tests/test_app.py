from aiohttp.test_utils import TestClient, TestServer

from rutracker_proxy.app import create_app
from rutracker_proxy.config import Settings


async def test_health_without_byparr_is_degraded_but_200():
    settings = Settings(byparr_url="http://127.0.0.1:1/v1", byparr_timeout=2)
    async with TestClient(TestServer(create_app(settings))) as client:
        resp = await client.get("/health")
        assert resp.status == 200
        data = await resp.json()
        assert data["status"] == "degraded"
        assert data["clearance"]["present"] is False


async def test_passthrough_without_byparr_is_502():
    settings = Settings(byparr_url="http://127.0.0.1:1/v1", byparr_timeout=2)
    async with TestClient(TestServer(create_app(settings))) as client:
        resp = await client.get("/forum/index.php")
        assert resp.status == 502
        assert "no clearance" in await resp.text()


async def test_path_prefix_hides_everything_else():
    settings = Settings(byparr_url="http://127.0.0.1:1/v1", byparr_timeout=2, path_prefix="/s3cret")
    async with TestClient(TestServer(create_app(settings))) as client:
        for path in ("/health", "/forum/index.php", "/s3cretx/forum/index.php", "/other/s3cret/health"):
            assert (await client.get(path)).status == 404, path
        assert (await client.get("/s3cret/health")).status == 200
        resp = await client.get("/s3cret/forum/index.php")
        assert resp.status == 502
        assert "no clearance" in await resp.text()
