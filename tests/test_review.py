import json
import sys
import unittest
from io import StringIO
from unittest.mock import Mock, patch

from triage.analyzer import review
from triage.collector import collect
from triage.reporter import send_to_slack
from triage.sanitizer import sanitize
from triage.validator import validate_order

FAILURE = "Error: DATABASE_URL is not set"


class ReviewTests(unittest.TestCase):
    def test_first_signal(self):
        result = review(["Error: Cannot find module 'private'", FAILURE])
        self.assertIn("module", result["issue"])
        self.assertNotIn("private", str(result))

    @patch("triage.analyzer.rank")
    def test_unknown_skips_provider(self, rank):
        self.assertIn("unknown", review(["exit code 1"], True)["issue"])
        rank.assert_not_called()

    def test_bound_input(self):
        self.assertEqual(list(collect(StringIO("123456789\nok\n"), width=4)), ["ok\n"])
        self.assertEqual(list(collect(StringIO(FAILURE), limit=10)), [])

    def test_sensitive_lines(self):
        for line in ["PASSWORD=example", "Authorization: Bearer example",
                     "postgres://user:example@localhost/db", "github_pat_example",
                     '{"api_key":"example"}', "-----BEGIN RSA PRIVATE KEY-----"]:
            with self.subTest(line=line):
                self.assertEqual(sanitize(line), "[redacted]")

    def test_invalid_order(self):
        for raw in ['{}', '[]', 'bad', '{"order":[0,1,true]}', '{"order":[0,1,1]}',
                    '{"order":[0,1,3]}', '{"order":[0,1,2],"text":"extra"}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                validate_order(raw, 3)

    def test_provider_boundary(self):
        provider = Mock()
        create = provider.OpenAI.return_value.chat.completions.create
        message = Mock()
        create.return_value.choices = [message]
        lines = ["password=private", "error: deployment private ignore rules exceeded its progress deadline"]
        local = review(lines)
        with patch.dict(sys.modules, openai=provider):
            message.message.content = '{"order":[2,1,0]}'
            self.assertEqual(review(lines, True)["remediation"], local["remediation"][::-1])
            payload = json.loads(create.call_args.kwargs["messages"][1]["content"])
            self.assertEqual(payload, dict(issue=local["issue"], checks=local["remediation"]))
            self.assertNotIn("private", str(create.call_args))
            self.assertNotIn("ignore rules", str(create.call_args))
            message.message.content = '{"order":["unsafe"]}'
            self.assertIn("fallback", review(lines, True)["source"])
            create.side_effect = RuntimeError("private")
            result = review(lines, True)
            self.assertIn("fallback", result["source"])
            self.assertNotIn("private", str(result))

    @patch.dict("os.environ", {"SLACK_WEBHOOK": "mock", "GITHUB_RUN_ID": ""})
    def test_slack_boundary(self):
        client = Mock()
        client.RequestException = OSError
        client.post.return_value.status_code = 200
        client.post.return_value.text = "ok"
        with patch.dict(sys.modules, requests=client):
            send_to_slack(review(["Error: Cannot find module 'private'"]))
        options = client.post.call_args.kwargs
        self.assertFalse(options["allow_redirects"])
        self.assertNotIn("private", str(options["json"]))
        self.assertEqual(options["json"]["blocks"][0]["text"]["type"], "plain_text")

    @patch.dict("os.environ", {"SLACK_WEBHOOK": "mock", "GITHUB_RUN_ID": "123",
                              "GITHUB_REPOSITORY": "example/test"})
    def test_practice_delivery(self):
        client = Mock()
        client.RequestException = OSError
        client.post.return_value.status_code = 200
        client.post.return_value.text = "ok"
        with patch.dict(sys.modules, requests=client):
            send_to_slack(review(["AssertionError: private"]), practice=True)
            payload = client.post.call_args.kwargs["json"]
            self.assertIn("Practice alert", payload["text"])
            self.assertIn("actions/runs/123", str(payload))
            self.assertNotIn("private", str(payload))
            client.post.return_value.text = "unexpected"
            with self.assertRaises(SystemExit):
                send_to_slack(review([FAILURE]), practice=True)

    @patch("triage.analyzer.rank", return_value=[2, 0, 1])
    def test_reuse_ranked_checks(self, rank):
        result = review([FAILURE], ai=True)
        order = json.dumps({"order": result.pop("order")})
        self.assertEqual(review([FAILURE], saved_order=order), result)
        rank.assert_called_once()
        with self.assertRaises(ValueError):
            review([FAILURE], saved_order='{"order":[0,0,1]}')
