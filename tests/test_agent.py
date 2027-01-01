import sys
import unittest
from types import ModuleType
from unittest.mock import Mock, call, patch

from agent import invoke


def request(text, turn="turn-1"):
    return {"session_id": "meeting-1", "turn_id": turn, "input": {"text": text}}


class HarnessTest(unittest.TestCase):
    def setUp(self):
        sdk = ModuleType("agentbox_sdk")
        sdk.llm = Mock()
        self.chat = sdk.llm.chat
        self.enterContext(patch.dict(sys.modules, {"agentbox_sdk": sdk}))

    def test_structured_turns_send_only_current_text(self):
        self.chat.side_effect = ["四", "  蓝色。  "]
        first = request("二加二是多少？")
        self.assertEqual(invoke(first), {"output": {"text": "四"}})
        self.assertEqual(first, request("二加二是多少？"))
        self.assertEqual(invoke(request("  天空是什么颜色？🌤️  ", "turn-2")),
                         {"output": {"text": "  蓝色。  "}})
        self.assertEqual(self.chat.call_args_list, [
            call("二加二是多少？"), call("  天空是什么颜色？🌤️  ")
        ])

    def test_rejects_invalid_requests_before_call(self):
        sample = request("你好")
        cases = [None, [], {}, "旧版字符串", request(None), request("  "), request(123),
                 {**sample, "turn_id": " "}, {**sample, "session_id": 1},
                 {**sample, "input": "hello"}, {**sample, "other": "unknown"},
                 {**sample, "input": {"text": "hello", "audio": None}},
                 {**sample, "input": {"text": "hello", "video": ""}}]
        for key in sample:
            cases.append({k: v for k, v in sample.items() if k != key})
        for item in cases:
            with self.subTest(item=item), self.assertRaises(ValueError):
                invoke(item)
        self.chat.assert_not_called()

    def test_no_retry_on_failure(self):
        self.chat.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            invoke(request("hello"))
        self.chat.assert_called_once_with("hello")

    def test_invalid_model_text(self):
        for value in [None, {}, " ", "\udfff"]:
            self.chat.reset_mock()
            self.chat.return_value = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                invoke(request("question"))
            self.chat.assert_called_once_with("question")
