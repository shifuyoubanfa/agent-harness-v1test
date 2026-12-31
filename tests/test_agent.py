import sys
import unittest
from types import ModuleType
from unittest.mock import Mock, call, patch

from agent import invoke


class HarnessTest(unittest.TestCase):
    def setUp(self):
        # The platform supplies this module at deployment time.
        sdk = ModuleType("agentbox")
        sdk.llm = Mock()
        self.chat = sdk.llm.chat
        modules = patch.dict(sys.modules, {"agentbox": sdk})
        modules.start()
        self.addCleanup(modules.stop)

    def test_independent_calls(self):
        self.chat.side_effect = ["四", "蓝色"]
        self.assertEqual(invoke("二加二是多少？"), "四")
        self.assertEqual(invoke("晴天的天空是什么颜色？"), "蓝色")
        self.assertEqual(self.chat.call_args_list, [
            call("二加二是多少？"), call("晴天的天空是什么颜色？")
        ])

    def test_invalid_input_never_calls_model(self):
        for value in (None, [], "", "   "):
            with self.assertRaises(ValueError):
                invoke(value)
        self.chat.assert_not_called()

    def test_no_retry_on_failure(self):
        self.chat.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            invoke("hello")
        self.chat.assert_called_once_with("hello")
