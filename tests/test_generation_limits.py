from __future__ import annotations

import asyncio
import threading
import unittest
from types import SimpleNamespace

from astrbot_plugin_meme_forge.main import GenerationBusyError, MemeForgePlugin


class GenerationTimeoutSlotTests(unittest.IsolatedAsyncioTestCase):
    async def test_timed_out_thread_keeps_its_slot_until_work_finishes(self) -> None:
        plugin = MemeForgePlugin.__new__(MemeForgePlugin)
        plugin.config = {
            "generation_timeout": 0.03,
            "compress_output": False,
        }
        plugin._generation_slots = asyncio.Semaphore(1)
        plugin.collector = SimpleNamespace(
            collect=self._collect,
        )
        thread_started = threading.Event()
        release_thread = threading.Event()
        render_calls = 0

        def render() -> bytes:
            nonlocal render_calls
            render_calls += 1
            thread_started.set()
            release_thread.wait(timeout=2)
            return b"rendered"

        async def generate(meme, inputs) -> bytes:
            return await asyncio.to_thread(render)

        plugin.engine = SimpleNamespace(
            get_params=lambda meme: object(),
            generate=generate,
        )

        async def delivery(image: bytes) -> bytes:
            return image

        plugin._delivery_bytes = delivery
        meme = SimpleNamespace(key="test")

        try:
            with self.assertRaises(asyncio.TimeoutError):
                await plugin._generate_meme(None, meme, "")

            await self._wait_until(thread_started.is_set)
            self.assertTrue(plugin._generation_slots.locked())

            with self.assertRaises(GenerationBusyError):
                await plugin._generate_meme(None, meme, "")
            self.assertEqual(render_calls, 1)
        finally:
            release_thread.set()

        await self._wait_until(lambda: not plugin._generation_slots.locked())
        image, options = await plugin._generate_meme(None, meme, "")
        self.assertEqual(image, b"rendered")
        self.assertEqual(options, {})
        self.assertEqual(render_calls, 2)

    @staticmethod
    async def _collect(event, params, argument_text):
        return SimpleNamespace(options={})

    @staticmethod
    async def _wait_until(predicate) -> None:
        async def poll() -> None:
            while not predicate():
                await asyncio.sleep(0.005)

        await asyncio.wait_for(poll(), timeout=1)


if __name__ == "__main__":
    unittest.main()
