import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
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
                {"verdict": "right", "feedback": "Now understood.", "next": "up"},
            ]
            with mock.patch.object(tma, "json_ask", side_effect=answers), \
                 mock.patch("builtins.input", return_value="My answer"):
                self.assertEqual(tma.dialog(mapa, "m", "ollama"), 0)
            record = json.loads((Path(tmp) / "answers.jsonl").read_text().splitlines()[0])
            self.assertEqual(record["verdict"], "wrong")
            self.assertTrue(record["gap_opened"])
            self.assertEqual(record["answer"], "My answer")
            session = tma.load_session(mapa)
            self.assertEqual(session["completed"], ["A1"])
            self.assertEqual(len(session["records"]), 2)

    def test_dialog_stops_without_checkpoints(self):
        with tempfile.TemporaryDirectory() as tmp:
            mapa = Path(tmp) / "map.md"
            mapa.write_text("# Map\n", encoding="utf-8")
            with mock.patch.object(tma, "json_ask", return_value=[]):
                self.assertEqual(tma.dialog(mapa, "m", "ollama"), 1)

    def test_dialog_questions_persist_conversation(self):
        with tempfile.TemporaryDirectory() as tmp:
            mapa = Path(tmp) / "learning-map.md"
            mapa.write_text(
                "### Anchor A\n- **Checkpoint:** Explain it.\n- **Gap:** Review the basis.\n",
                encoding="utf-8",
            )
            with mock.patch("builtins.input", side_effect=["? Why does this matter?", "My answer"]), \
                 mock.patch.object(tma, "ask", return_value="A grounded explanation."), \
                 mock.patch.object(
                     tma, "json_ask",
                     return_value={"verdict": "right", "feedback": "Good.", "next": "up"},
                 ):
                self.assertEqual(tma.dialog(mapa, "m", "ollama"), 0)
            session = tma.load_session(mapa)
            self.assertEqual(session["conversation"][0]["content"], "Why does this matter?")
            self.assertEqual(session["conversation"][1]["content"], "A grounded explanation.")
            self.assertEqual(len((Path(tmp) / "answers.jsonl").read_text().splitlines()), 2)

    def test_extract_items_caches(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "map.anchors.json"
            with mock.patch.object(
                tma, "json_ask",
                side_effect=[
                    [{"anchor": "A1", "checkpoint": "Q1", "gap": ""}],
                    [{"anchor": "A2", "checkpoint": "Q2", "gap": ""}],
                ],
            ) as m:
                first = tma.extract_items("text", "m", "ollama", cache=cache)
                second = tma.extract_items("text", "m", "ollama", cache=cache)
                changed = tma.extract_items("changed text", "m", "ollama", cache=cache)
            self.assertEqual(first, [{"anchor": "A1", "checkpoint": "Q1", "gap": ""}])
            self.assertEqual(second, [{"anchor": "A1", "checkpoint": "Q1", "gap": ""}])
            self.assertEqual(changed, [{"anchor": "A2", "checkpoint": "Q2", "gap": ""}])
            self.assertEqual(m.call_count, 2)

    def test_parse_learning_map_uses_map_structure(self):
        text = """# Map

### Ankare 1: Microtubules
- **Checkpoint:** Explain the role.
- **Gap:** Start with the cell.

### Ankare 2: Quantum mechanics
- **Checkpoint:** Distinguish model and evidence.
- **Gap:** Review measurement.
"""
        items = tma.parse_learning_map(text)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["anchor"], "Microtubules")
        self.assertEqual(items[0]["checkpoint"], "Explain the role.")
        self.assertEqual(items[0]["gap"], "Start with the cell.")

    def test_assess_rejects_invalid_verdict(self):
        with mock.patch.object(
            tma, "json_ask",
            return_value={"verdict": "maybe", "feedback": "No.", "next": "up"},
        ):
            with self.assertRaises(SystemExit):
                tma.assess("A", "Q?", "Answer", "m", "ollama")

    def test_html_import_omits_scripts_and_extracts_title(self):
        title, text = tma._html_to_text(
            "<html><title>Study</title><script>secret()</script>"
            "<h1>Frontier</h1><p>Useful idea.</p></html>"
        )
        self.assertEqual(title, "Study")
        self.assertIn("Useful idea.", text)
        self.assertNotIn("secret", text)

    def test_transcript_import_keeps_timestamps(self):
        transcript = "WEBVTT\n\n00:00:02.000 --> 00:00:04.000\nA useful idea.\n"
        self.assertEqual(tma._clean_transcript(transcript), "[00:00:02.000]\nA useful idea.")

    def test_epub_import_follows_spine_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "book.epub"
            with zipfile.ZipFile(path, "w") as book:
                book.writestr(
                    "META-INF/container.xml",
                    '<container><rootfiles><rootfile full-path="OEBPS/book.opf"/></rootfiles></container>',
                )
                book.writestr(
                    "OEBPS/book.opf",
                    '<package><manifest><item id="second" href="second.xhtml" media-type="application/xhtml+xml"/>'
                    '<item id="first" href="first.xhtml" media-type="application/xhtml+xml"/></manifest>'
                    '<spine><itemref idref="first"/><itemref idref="second"/></spine></package>',
                )
                book.writestr("OEBPS/first.xhtml", "<title>First</title><p>Chapter one.</p>")
                book.writestr("OEBPS/second.xhtml", "<title>Second</title><p>Chapter two.</p>")
            _, text = tma.read_source_file(path)
            self.assertLess(text.index("Chapter one"), text.index("Chapter two"))

    def test_public_url_validation_rejects_local_hosts(self):
        with self.assertRaises(SystemExit):
            tma._validate_public_url("http://127.0.0.1:8765/")

    def test_discussion_includes_context_and_history(self):
        with mock.patch.object(tma, "ask", return_value="A grounded reply.") as ask:
            answer = tma.continue_discussion(
                "Why?", "Source map", [{"role": "user", "content": "Earlier question"}], "m", "ollama",
            )
        self.assertEqual(answer, "A grounded reply.")
        prompt = ask.call_args.args[0]
        self.assertIn("Source map", prompt)
        self.assertIn("Earlier question", prompt)
        self.assertIn("Why?", prompt)
        self.assertEqual(ask.call_args.kwargs["system"], tma.DISCUSS_SYSTEM)

    def test_source_prompt_adds_stable_passage_markers(self):
        prompt = tma.source_prompt("Book", "book.epub", "First paragraph.\n\nSecond paragraph.", 2)
        self.assertIn("[P0001] First paragraph.", prompt)
        self.assertIn("[P0002] Second paragraph.", prompt)
        self.assertIn("book.epub", prompt)

    def test_web_form_parses_text_and_source_upload(self):
        body = (
            b"--boundary\r\n"
            b"Content-Disposition: form-data; name=\"topic\"\r\n\r\n"
            b"Quantum gravity\r\n"
            b"--boundary\r\n"
            b"Content-Disposition: form-data; name=\"source_file\"; filename=\"notes.txt\"\r\n"
            b"Content-Type: text/plain\r\n\r\n"
            b"Source passage\r\n"
            b"--boundary--\r\n"
        )
        fields, uploads = tma.parse_web_form(body, "multipart/form-data; boundary=boundary")
        self.assertEqual(fields["topic"], "Quantum gravity")
        self.assertEqual(uploads["source_file"], ("notes.txt", b"Source passage"))

    def test_create_learning_map_saves_source_and_avoids_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(tma, "ask", return_value="# Map"):
            library = Path(tmp)
            first = tma.create_learning_map(
                library, "Quantum Gravity", "prompt", "m", "ollama",
                "https://example.org", "A source passage.",
            )
            second = tma.create_learning_map(library, "Quantum Gravity", "prompt", "m", "ollama")
            self.assertNotEqual(first, second)
            self.assertIn("A source passage.", first.with_name(first.stem + ".source.md").read_text())

    def test_model_router_selects_task_specific_provider_and_model(self):
        router = tma.ModelRouter(
            "ollama", "local-default",
            {"map": tma.TaskRoute("codex", "frontier-model")},
            {},
        )
        with mock.patch.object(tma, "ask", return_value="map text") as ask:
            self.assertEqual(router.run("map", "prompt"), "map text")
        ask.assert_called_once_with("prompt", "frontier-model", "codex", tma.SYSTEM)
        self.assertEqual(router.route("assess"), tma.TaskRoute("ollama", "local-default"))

    def test_model_router_loads_copilot_command_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.toml"
            config.write_text(
                '[defaults]\nprovider = "ollama"\nmodel = "local"\n'
                '[providers.copilot]\ncommand = ["copilot", "-p"]\n'
                'prompt_mode = "argument"\n'
                f'cwd = "{tmp}"\n'
                '[tasks.discuss]\nprovider = "copilot"\nmodel = "copilot-model"\n',
                encoding="utf-8",
            )
            router = tma.load_model_router(config, None, None)
            result = mock.Mock(returncode=0, stdout="reply", stderr="")
            with mock.patch.object(tma.subprocess, "run", return_value=result) as run:
                self.assertEqual(router.run("discuss", "question"), "reply")
            self.assertEqual(run.call_args.args[0][:2], ["copilot", "-p"])
            self.assertIn("question", run.call_args.args[0][-1])
            self.assertIsNone(run.call_args.kwargs["input"])

    def test_openai_compatible_provider_sends_selected_model(self):
        response = mock.MagicMock()
        response.read.return_value = json.dumps({
            "choices": [{"message": {"content": "answer"}, "finish_reason": "stop"}],
        }).encode()
        with mock.patch.object(tma.urllib.request, "urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value = response
            router = tma.ModelRouter(
                "openai-compatible", "reasoning-model", {}, {},
            )
            self.assertEqual(router.run("map", "prompt"), "answer")
        request = urlopen.call_args.args[0]
        self.assertIn("reasoning-model", json.loads(request.data)["model"])

    def test_openai_compatible_provider_rejects_plaintext_credentials(self):
        router = tma.ModelRouter(
            "openai-compatible", "model", {}, {
                "openai-compatible": {"base_url": "http://api.example.org/v1"},
            },
        )
        with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "secret"}), \
             self.assertRaises(SystemExit):
            router.run("map", "prompt")

    def test_ollama_http_errors_include_server_detail(self):
        error = tma.urllib.error.HTTPError(
            "http://127.0.0.1:11434/api/chat", 400, "Bad Request", {},
            BytesIO(b'{"error":"invalid request payload"}'),
        )
        opener = mock.Mock()
        opener.open.side_effect = error
        with mock.patch.object(tma.urllib.request, "build_opener", return_value=opener), \
             self.assertRaisesRegex(SystemExit, "Ollama rejected.*invalid request payload"):
            tma.ask("prompt", "qwen3.5", "ollama")

    def test_corrupt_session_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            mapa = Path(tmp) / "map.md"
            session_path, _ = tma.session_paths(mapa)
            session_path.write_text("{", encoding="utf-8")
            with self.assertRaises(SystemExit):
                tma.load_session(mapa)

    def test_url_import_extracts_webpage_text_without_network(self):
        response = mock.MagicMock()
        response.read.return_value = b"<title>Page title</title><p>Source passage.</p>"
        response.headers.get_content_type.return_value = "text/html"
        opener = mock.MagicMock()
        opener.open.return_value.__enter__.return_value = response
        with mock.patch.object(tma, "_validate_public_url"), \
             mock.patch.object(tma.urllib.request, "build_opener", return_value=opener):
            title, text = tma.read_source_url("https://example.org/page")
        self.assertEqual(title, "Page title")
        self.assertIn("Source passage.", text)

    def test_main_saves_source_and_grounded_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "notes.md"
            source.write_text("A specific source fact.\n", encoding="utf-8")
            output = Path(tmp) / "study" / "map.md"
            with mock.patch("sys.argv", ["tma", "--from", str(source), "--out", str(output)]), \
                 mock.patch.object(tma, "ask", return_value="# Study map") as ask, \
                 redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                self.assertEqual(tma.main(), 0)
            source_copy = output.with_name("map.source.md")
            self.assertIn("A specific source fact.", source_copy.read_text(encoding="utf-8"))
            self.assertIn("[P0001]", ask.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
