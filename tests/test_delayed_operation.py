"""Check that the delay selector publishes a cancellation immediately."""

import unittest
from unittest.mock import Mock, patch

from custom_components.home_connect_alt.select import DelayedOperationSelect


class DelayedOperationTests(unittest.IsolatedAsyncioTestCase):
    async def test_publish_cleared_delay(self):
        for option in ("StartInRelative", "FinishInRelative"):
            with self.subTest(option=option):
                key = f"BSH.Common.Option.{option}"
                appliance = Mock(haId="dishwasher")
                selector = DelayedOperationSelect(appliance, key, Mock())
                published = []

                def record_state():
                    published.append(selector.current_option)

                with patch.object(selector, "async_write_ha_state", record_state):
                    await selector.async_select_option("1:30")
                    await selector.async_select_option("0:00")

                appliance.set_startonly_option.assert_called_once_with(key, 5400)
                appliance.clear_startonly_option.assert_called_once_with(key)
                self.assertEqual(published, ["1:30", "0:00"])
