import json
import threading
import unittest
from http.client import HTTPConnection

from coderelay.preview import create_preview


class PublicPreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_preview('127.0.0.1', 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def request(self, method, path, data=None, headers=None):
        connection = HTTPConnection(*self.server.server_address, timeout=3)
        try:
            connection.request(method, path, body=data, headers=headers or {})
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

    def estimate(self, body):
        return self.request('POST', '/api/try-route', json.dumps(body), {'Content-Type': 'application/json'})

    def test_preview_identifies_itself_and_does_not_link_checkout(self):
        status, home = self.request('GET', '/')
        self.assertEqual(status, 200)
        self.assertIn(b'No live model calls or checkout', home)
        self.assertNotIn(b'creem.io', home)
        status, response = self.request('GET', '/healthz')
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(response)['mode'], 'estimate_only')

    def test_estimate_is_deterministic_and_reports_assumptions(self):
        profile = {'monthly_requests': 1000, 'avg_input_tokens': 16000,
                   'avg_output_tokens': 800, 'current_cache_hit_rate': 0.2}
        status, body = self.estimate(profile)
        self.assertEqual(status, 200)
        result = json.loads(body)
        self.assertEqual(body, self.estimate(profile)[1])
        self.assertEqual(result['mode'], 'estimate_only')
        self.assertGreater(result['baseline_usd'], result['cache_scenario_usd'])
        self.assertEqual(result['scenario_cache_hit_rate'], 0.8)
        self.assertEqual(result['current_cache_hit_rate'], 0.2)

    def test_preview_rejects_raw_logs_invalid_numbers_and_large_requests(self):
        for input_data in ({'jsonl_logs': 'private'}, {'monthly_requests': -1},
                           {'current_cache_hit_rate': float('nan')}, {'monthly_requests': True},
                           {'avg_input_tokens': None}):
            with self.subTest(input_data=input_data):
                self.assertEqual(self.estimate(input_data)[0], 400)
        self.assertEqual(self.estimate({'ignored': 'a' * 5000})[0], 413)

    def test_paid_upstream_and_unreviewed_routes_are_not_exposed(self):
        for method, path in (('GET', '/v1/topup/starter_5'), ('GET', '/api/metrics'),
                             ('POST', '/v1/billing/webhook/creem'), ('POST', '/v1/keys/trial'),
                             ('POST', '/v1/chat/completions'), ('POST', '/v1/messages'),
                             ('POST', '/v1/responses'), ('POST', '/mcp'), ('POST', '/v1/treg/audit')):
            with self.subTest(path=path):
                self.assertEqual(self.request(method, path, b'' if method == 'POST' else None)[0], 404)
