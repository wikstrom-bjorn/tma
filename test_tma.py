import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tma


class Checks(unittest.TestCase):
    def test_strip_fence(self):
        self.assertEqual(tma.strip_fence('```json\n{"a": 1}\n```'), '{"a": 1}')
        self.assertEqual(tma.strip_fence('{"a": 1}'), '{"a": 1}')

    def test_dialog_records_verdict_and_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            mapa = Path(tmp) / "learning-map.md"
            mapa.write_text("# Map\n", encoding="utf-8")
            answers = [
                [{"anchor": "A1", "checkpoint": "Question?", "gap": "Foundation."}],
                {"verdict": "wrong", "feedback": "No.", "next": "down"},
            ]
            with mock.patch.object(tma, "json_ask", side_effect=answers), \
                 mock.patch("builtins.input", return_value="My answer"):
                self.assertEqual(tma.dialog(mapa, "m", "ollama"), 0)
            record = json.loads((Path(tmp) / "answers.jsonl").read_text().strip())
            self.assertEqual(record["verdict"], "wrong")
            self.assertTrue(record["gap_opened"])
            self.assertEqual(record["answer"], "My answer")

    def test_dialog_stops_without_checkpoints(self):
        with tempfile.TemporaryDirectory() as tmp:
            mapa = Path(tmp) / "map.md"
            mapa.write_text("# Map\n", encoding="utf-8")
            with mock.patch.object(tma, "json_ask", return_value=[]):
                self.assertEqual(tma.dialog(mapa, "m", "ollama"), 1)

    def test_extract_items_caches(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "map.anchors.json"
            with mock.patch.object(tma, "json_ask", return_value=[{"anchor": "A1"}]) as m:
                first = tma.extract_items("text", "m", "ollama", cache=cache)
                second = tma.extract_items("text", "m", "ollama", cache=cache)
            self.assertEqual(first, [{"anchor": "A1"}])
            self.assertEqual(second, [{"anchor": "A1"}])
            self.assertEqual(m.call_count, 1)


if __name__ == "__main__":
    unittest.main()
