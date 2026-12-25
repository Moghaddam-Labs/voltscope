"""Reading a bill, from the file to the parsed result, with a stand-in for Anthropic.

The other tests replace the whole reading step, so none of them noticed when
Anthropic began refusing a setting VoltScope sent. Here the real ``anthropic``
library sends a real request to a small local server that refuses the same
settings Anthropic does.
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import anthropic
import pytest

from voltscope.config import DEFAULT_MODEL, Settings
from voltscope.extractor import extract_document, extract_one, extract_pages

BILL = {"supplier": "Test Energy", "total_gbp": 120.5}
REFUSED = {"temperature", "top_p", "top_k"}
SETTINGS = Settings(
    model=DEFAULT_MODEL,
    bills_dir=Path("bills"),
    out_dir=Path("out"),
    api_key="test-key",
    log_level="INFO",
    db_path=Path("test.db"),
)


class StandIn(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(body)
        refused = sorted(REFUSED & body.keys())
        if refused:
            message = f"{refused[0]} is not supported"
            error = {"type": "invalid_request_error", "message": message}
            self._reply(400, {"type": "error", "error": error})
            return
        self._reply(
            200,
            {
                "id": "msg_test",
                "type": "message",
                "role": "assistant",
                "model": body["model"],
                "content": [{"type": "text", "text": json.dumps(BILL)}],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1},
            },
        )

    def _reply(self, status: int, body: dict) -> None:
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args) -> None:
        """Keep the test output quiet."""


@pytest.fixture
def server(monkeypatch):
    for name in ("HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.delenv(name, raising=False)
    server = HTTPServer(("127.0.0.1", 0), StandIn)
    server.requests = []
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


@pytest.fixture
def client(server):
    url = f"http://127.0.0.1:{server.server_port}"
    return anthropic.Anthropic(api_key="test-key", base_url=url, max_retries=0)


def test_reads_an_uploaded_bill(client, server):
    result = extract_document(client, SETTINGS, data=b"%PDF-1.4", filename="bill.pdf")
    assert result == (BILL, None)
    assert len(server.requests) == 1
    assert server.requests[0]["model"] == DEFAULT_MODEL


def test_reads_several_pages_as_one_bill(client, server):
    pages = [(b"\x89PNG-a", "1.png"), (b"\x89PNG-b", "2.png")]
    assert extract_pages(client, SETTINGS, pages=pages, label="bill") == (BILL, None)
    assert len(server.requests) == 1


def test_reads_a_bill_from_a_folder(client, tmp_path):
    path = tmp_path / "bill.pdf"
    path.write_bytes(b"%PDF-1.4")
    assert extract_one(client, SETTINGS, path) == (BILL, None)
