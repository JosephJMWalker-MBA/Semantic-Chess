"""An invalid optional catalog must not disable the core game."""
import io
import json
import unittest
from unittest.mock import Mock,patch
import serve

class AcademyIsolationTests(unittest.TestCase):
    def handler(self,path):
        h=serve.Handler.__new__(serve.Handler)
        h.path=path;h.reply=Mock();h.server=Mock(server_port=8766)
        return h

    def test_failed_import_does_not_disable_state(self):
        study=self.handler("/api/academy")
        core=self.handler("/api/state")
        with patch("serve.import_module",side_effect=RuntimeError("invalid authored FEN")),patch("serve.logging.exception") as log,patch("serve.session") as session:
            session.state.return_value={"revision":"test"}
            study.get_resource()
            study.reply.assert_called_once_with(503,{"error":"Academy unavailable: curriculum validation failed."})
            log.assert_called_once()
            core.get_resource()
            core.reply.assert_called_once_with(200,{"revision":"test"})
    def test_attempt_failure_does_not_touch_session(self):
        h=self.handler("/api/academy/attempt")
        raw=json.dumps({"id":"fork-white","move":"d4e6"}).encode()
        h.headers={"Content-Length":str(len(raw))};h.rfile=io.BytesIO(raw)
        with patch("serve.import_module",side_effect=ValueError("bad FEN")),patch("serve.logging.exception"),patch("serve.session") as session:
            h.do_POST()
            h.reply.assert_called_once_with(503,{"error":"Academy unavailable: curriculum validation failed."})
            session.refresh_clock.assert_not_called()
