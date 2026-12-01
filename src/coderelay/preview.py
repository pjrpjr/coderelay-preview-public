"""Deployable calculator only; intentionally does not mount the gateway."""

from __future__ import annotations

import json
import math
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .models_catalog import MICROS_PER_USD, calculate_token_cost_micros

MODEL = 'claude-sonnet-4-5'
MAX_BODY = 4096
ASSETS = Path(__file__).with_name('preview_assets')


def estimate(profile):
    limits = {
        'monthly_requests': (4000, 1, 10_000_000),
        'avg_input_tokens': (18000, 1, 1_000_000),
        'avg_output_tokens': (1200, 1, 128_000),
        'current_cache_hit_rate': (0.15, 0.0, 1.0),
    }
    if not isinstance(profile, dict) or profile.keys() - limits.keys():
        raise ValueError('Send only the four numeric usage fields; do not send logs or code.')
    values = {}
    for field, (default, low, high) in limits.items():
        value = profile.get(field, default)
        types = (int,) if type(default) is int else (int, float)
        if type(value) not in types or not low <= value <= high or not math.isfinite(value):
            raise ValueError(f'{field} must be between {low} and {high}.')
        values[field] = value

    requests = values['monthly_requests']
    inputs = values['avg_input_tokens']
    outputs = values['avg_output_tokens']
    current_rate = values['current_cache_hit_rate']
    target_rate = max(current_rate, 0.8)
    baseline = calculate_token_cost_micros(MODEL, inputs, outputs, int(inputs * current_rate)) * requests
    scenario = calculate_token_cost_micros(MODEL, inputs, outputs, int(inputs * target_rate)) * requests
    return {
        'mode': 'estimate_only', 'model': MODEL, **values,
        'scenario_cache_hit_rate': target_rate,
        'baseline_usd': round(baseline / MICROS_PER_USD, 2),
        'cache_scenario_usd': round(scenario / MICROS_PER_USD, 2),
        'estimated_savings_usd': round((baseline - scenario) / MICROS_PER_USD, 2),
    }


class PreviewHandler(BaseHTTPRequestHandler):
    timeout = 8

    def log_message(self, format, *args):
        # Do not log request targets or user inputs.
        pass

    def send(self, status, body, content_type='application/json'):
        if not isinstance(body, bytes):
            body = json.dumps(body, allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'self'; connect-src 'self'; style-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/healthz':
            self.send(200, {'ok': True, 'service': 'coderelay', 'mode': 'estimate_only'})
        elif path in ('/', '/preview.js', '/preview.css'):
            name, mime = {
                '/': ('index.html', 'text/html; charset=utf-8'),
                '/preview.js': ('preview.js', 'text/javascript; charset=utf-8'),
                '/preview.css': ('preview.css', 'text/css; charset=utf-8'),
            }[path]
            self.send(200, (ASSETS / name).read_bytes(), mime)
        else:
            self.send(404, {'error': 'not_found'})

    do_HEAD = do_GET

    def do_POST(self):
        if urlsplit(self.path).path != '/api/try-route':
            return self.send(404, {'error': 'not_found'})
        if self.headers.get_content_type() != 'application/json':
            return self.send(415, {'error': 'application/json required'})
        lengths = self.headers.get_all('Content-Length') or []
        if len(lengths) != 1 or self.headers.get('Transfer-Encoding'):
            return self.send(400, {'error': 'A single Content-Length is required.'})
        length = lengths[0]
        if not length.isascii() or not length.isdecimal():
            return self.send(400, {'error': 'Invalid Content-Length.'})
        if len(length.lstrip('0')) > 4 or int(length) > MAX_BODY:
            return self.send(413, {'error': 'Request too large.'})
        try:
            profile = json.loads(self.rfile.read(int(length)))
            result = estimate(profile)
        except (ValueError, UnicodeError, RecursionError):
            return self.send(400, {'error': 'Send valid JSON with only the four bounded numeric usage fields.'})
        except TimeoutError:
            return self.send(408, {'error': 'Request timed out.'})
        self.send(200, result)


def create_preview(host, port):
    return ThreadingHTTPServer((host, port), PreviewHandler)


if __name__ == '__main__':
    with create_preview('0.0.0.0', int(os.environ.get('PORT', '10000'))) as server:
        server.serve_forever()
