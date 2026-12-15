from __future__ import annotations

import socket
import unittest
from typing import ClassVar
from unittest.mock import AsyncMock

from astrbot_plugin_meme_forge.core.collector import (
    InputCollectionError,
    ParamsCollector,
    _PublicImageResolver,
    _require_public_address,
)


class PublicAddressTests(unittest.TestCase):
    def test_private_and_special_use_addresses_are_rejected(self) -> None:
        for address in (
            "127.0.0.1",
            "10.0.0.8",
            "172.16.0.8",
            "192.168.0.8",
            "169.254.169.254",
            "::1",
            "fe80::1",
            "::ffff:10.0.0.8",
            "0.0.0.0",
        ):
            with self.subTest(address=address), self.assertRaises(
                InputCollectionError
            ):
                _require_public_address(address)

    def test_public_address_is_allowed(self) -> None:
        _require_public_address("8.8.8.8")


class ImageUrlValidationTests(unittest.IsolatedAsyncioTestCase):
    async def test_public_dns_address_is_allowed(self) -> None:
        collector = ParamsCollector({})
        resolver = _PublicImageResolver()
        resolver.resolve = AsyncMock(  # type: ignore[method-assign]
            return_value=[{"host": "93.184.216.34"}]
        )
        collector._resolvers[False] = resolver

        try:
            result = await collector._validate_download_url(
                "https://images.example/photo.png"
            )
        finally:
            await collector.close()

        self.assertEqual(result, "https://images.example/photo.png")
        resolver.resolve.assert_awaited_once_with(
            "images.example", 443, socket.AF_UNSPEC
        )

    async def test_dns_result_with_private_address_is_rejected(self) -> None:
        collector = ParamsCollector({})
        resolver = _PublicImageResolver()
        resolver.resolve = AsyncMock(  # type: ignore[method-assign]
            side_effect=InputCollectionError("private address")
        )
        collector._resolvers[False] = resolver

        try:
            with self.assertRaises(InputCollectionError):
                await collector._validate_download_url(
                    "https://attacker.example/photo.png"
                )
        finally:
            await collector.close()

    async def test_private_literal_is_rejected_before_a_request(self) -> None:
        collector = ParamsCollector({})
        try:
            with self.assertRaises(InputCollectionError):
                await collector._validate_download_url("http://127.0.0.1:8000/image")
        finally:
            await collector.close()

    async def test_private_adapter_url_can_be_explicitly_allowed(self) -> None:
        collector = ParamsCollector({})
        try:
            result = await collector._validate_download_url(
                "http://127.0.0.1:5700/image",
                allow_private=True,
            )
        finally:
            await collector.close()

        self.assertEqual(result, "http://127.0.0.1:5700/image")

    async def test_redirect_to_private_address_is_blocked_before_request(self) -> None:
        collector = ParamsCollector({})
        resolver = _PublicImageResolver()
        resolver.resolve = AsyncMock(  # type: ignore[method-assign]
            return_value=[{"host": "93.184.216.34"}]
        )
        collector._resolvers[False] = resolver
        requests: list[tuple[str, bool]] = []

        class Response:
            status = 302
            headers: ClassVar[dict[str, str]] = {
                "Location": "http://127.0.0.1:8000/admin"
            }

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

        class Session:
            def get(self, url: str, *, allow_redirects: bool):
                requests.append((url, allow_redirects))
                return Response()

        collector._get_session = AsyncMock(return_value=Session())  # type: ignore[method-assign]
        try:
            with self.assertRaises(InputCollectionError):
                await collector._download_image_response(
                    "https://images.example/start.png",
                    1024,
                    False,
                )
        finally:
            await collector.close()

        self.assertEqual(
            requests,
            [("https://images.example/start.png", False)],
        )


if __name__ == "__main__":
    unittest.main()
