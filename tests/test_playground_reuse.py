"""An existing Playground must never be replaced by a demo rerun."""
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import Mock

spec = importlib.util.spec_from_file_location('playground', Path(__file__).resolve().parents[1] / 'generatif/preparer.py')
playground = importlib.util.module_from_spec(spec)
spec.loader.exec_module(playground)


class PlaygroundReuseTests(unittest.TestCase):
    def test_existing_playground_with_other_model_is_preserved(self):
        request = Mock(side_effect=[{'phase': 'Ready'}, {'phase': 'Ready'}, [{'id': 'provider/another-model'}]])
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(RuntimeError, 'autres modèles'):
            playground.prepare(request, 'my-project', 'llama', pause=lambda _: None)
        self.assertTrue(all(len(call.args) == 2 for call in request.call_args_list))

    def test_second_run_never_installs_again(self):
        state = {'installed': False, 'posts': 0}

        def request(path, namespace, body=None):
            if body is not None:
                self.assertEqual(path, 'lsd/install')
                state.update(installed=True, posts=state['posts'] + 1)
                return {'name': 'lsd-genai-playground'}
            if path == 'lsd/status':
                return {'phase': 'Ready'} if state['installed'] else None
            return [{'id': 'vllm-inference-1/llama'}]

        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(playground.prepare(request, 'my-project', 'llama'))
            self.assertFalse(playground.prepare(request, 'my-project', 'llama'))
        self.assertEqual(state['posts'], 1)
