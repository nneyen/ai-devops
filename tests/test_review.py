import sys
import unittest
from unittest.mock import Mock, patch
from scripts.investigate import review


class ReviewTests(unittest.TestCase):
    def test_first_signal(self):
        result = review(["Error: Cannot find module 'private'", "Error: DATABASE_URL is not set"])
        self.assertIn("module", result["issue"])
        self.assertNotIn("private", str(result))

    def test_unknown(self):
        self.assertIn("unknown", review(["exit code 1"], True)["issue"])

    def test_provider_boundary(self):
        provider = Mock()
        create = provider.OpenAI.return_value.chat.completions.create
        message = Mock()
        create.return_value.choices = [message]
        lines = ["secret", "error: deployment private exceeded its progress deadline"]
        with patch.dict(sys.modules, openai=provider):
            message.message.content = '{"remediation":["a","b","c"]}'
            self.assertEqual(review(lines, True)["remediation"], ["a", "b", "c"])
            self.assertEqual(create.call_args.kwargs["messages"][1]["content"],
                             "Deployment exceeded its rollout deadline.")
            message.message.content = '{}'
            self.assertIn("fallback", review(lines, True)["source"])
            create.side_effect = RuntimeError()
            self.assertIn("fallback", review(lines, True)["source"])
