"""Entwicklungsoption für Mobile-Zugriff: Hostprüfung bleibt eng begrenzt."""

import unittest

from aiohttp.test_utils import TestClient, TestServer

from voice.server import create_app, netz_warnung


class MobileAccessTest(unittest.IsolatedAsyncioTestCase):
    async def start(self, **kwargs):
        app = create_app(**kwargs)
        client = TestClient(TestServer(app))
        await client.start_server()
        self.addAsyncCleanup(client.close)
        return client

    async def test_default_rejects_foreign_host(self):
        client = await self.start()
        response = await client.get("/voice/health", headers={"Host": "192.0.2.10:8765"})
        self.assertEqual(response.status, 403)

    async def test_allowed_host_passes(self):
        client = await self.start(allowed_hosts=["10.0.2.2"])
        response = await client.get("/voice/health", headers={"Host": "10.0.2.2:8765"})
        self.assertEqual(response.status, 200)

    async def test_unlisted_host_still_rejected_when_option_set(self):
        client = await self.start(allowed_hosts=["10.0.2.2"])
        response = await client.get("/voice/health", headers={"Host": "192.0.2.10:8765"})
        self.assertEqual(response.status, 403)

    async def test_browser_origin_still_checked(self):
        client = await self.start(allowed_hosts=["10.0.2.2"])
        response = await client.get(
            "/voice/health",
            headers={"Host": "10.0.2.2:8765", "Origin": "https://evil.example"},
        )
        self.assertEqual(response.status, 403)

    async def test_matching_origin_allowed(self):
        client = await self.start(allowed_hosts=["10.0.2.2"])
        response = await client.get(
            "/voice/health",
            headers={"Host": "10.0.2.2:8765", "Origin": "http://10.0.2.2:8765"},
        )
        self.assertEqual(response.status, 200)

    async def test_loopback_still_allowed_with_option(self):
        client = await self.start(allowed_hosts=["10.0.2.2"])
        response = await client.get("/voice/health")
        self.assertEqual(response.status, 200)


class NetzWarnungTest(unittest.TestCase):
    def test_loopback_without_warning(self):
        for host in ("127.0.0.1", "localhost", "::1"):
            self.assertIsNone(netz_warnung(host))

    def test_all_interfaces_warns(self):
        warnung = netz_warnung("0.0.0.0")
        self.assertIn("WARNUNG", warnung)
        self.assertIn("/voice/ws", warnung)
        self.assertIn("keine Zugriffskontrolle", warnung)

    def test_lan_ip_warns(self):
        self.assertIsNotNone(netz_warnung("192.168.1.20"))


if __name__ == "__main__":
    unittest.main()
