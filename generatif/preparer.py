"""Prepare a Playground for an existing model, preserving any existing configuration."""
import argparse
from contextlib import contextmanager
import json
import socket
import ssl
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def oc(*args):
    return subprocess.check_output(['oc', *args], text=True).strip()


@contextmanager
def dashboard_api():
    # Only the loopback connection skips hostname verification. The tunnel itself
    # authenticates to Kubernetes using the user's existing oc configuration.
    token = oc('whoami', '-t')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(
        ['oc', 'port-forward', '--address=127.0.0.1', '-n', 'redhat-ods-applications',
         'deployment/gen-ai-ui', f'{port}:8143'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    context = ssl._create_unverified_context()

    def request(path, namespace, body=None):
        url = f'https://127.0.0.1:{port}/gen-ai/api/v1/{path}?{urlencode({"namespace": namespace})}'
        req = Request(url, data=None if body is None else json.dumps(body).encode(),
                      headers={'x-forwarded-access-token': token, 'Content-Type': 'application/json'})
        try:
            with urlopen(req, context=context, timeout=120) as response:
                return json.load(response).get('data')
        except HTTPError as error:
            raise RuntimeError(f'API Playground : HTTP {error.code} pour {path}.') from None

    try:
        for _ in range(30):
            if process.poll() is not None:
                raise RuntimeError('Le tunnel du dashboard ne peut pas démarrer.')
            try:
                with socket.create_connection(('127.0.0.1', port), timeout=1):
                    break
            except OSError:
                time.sleep(1)
        else:
            raise RuntimeError('Le tunnel du dashboard ne répond pas.')
        yield request
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def prepare(request, namespace, model, timeout=600, pause=time.sleep):
    state = request('lsd/status', namespace)
    created = state is None
    if created:
        request('lsd/install', namespace, {'models': [
            {'model_name': model, 'model_source_type': 'namespace'}
        ]})
        print('Playground créé ; attente du démarrage.', flush=True)
    else:
        print('Playground existant : configuration conservée.', flush=True)
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        state = request('lsd/status', namespace)
        if state and state.get('phase') == 'Ready':
            models = request('lsd/models', namespace) or []
            if not any(item['id'] == model or item['id'].endswith('/' + model) for item in models):
                raise RuntimeError('Le Playground utilise d’autres modèles. Modifier sa sélection dans la console ; aucune configuration n’a été remplacée.')
            print(f'Playground prêt : projet {namespace}, modèle {model}.', flush=True)
            return created
        pause(5)
    raise RuntimeError('Le Playground n’est pas prêt après le délai prévu. Vérifier ses pods, puis relancer.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', default='my-first-model')
    parser.add_argument('--model', default='llama-32-3b-instruct')
    args = parser.parse_args()
    print('Cluster sélectionné :', oc('whoami', '--show-server'), flush=True)
    model = json.loads(oc('get', 'inferenceservice', args.model, '-n', args.project, '-o', 'json'))
    if not any(c['type'] == 'Ready' and c['status'] == 'True' for c in model.get('status', {}).get('conditions', [])):
        raise RuntimeError('Le modèle existant doit être Ready avant de préparer le Playground.')
    oc('wait', '--for=condition=Ready', 'ogx/default-ogx', '--timeout=120s')
    with dashboard_api() as request:
        prepare(request, args.project, args.model)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, URLError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from None
