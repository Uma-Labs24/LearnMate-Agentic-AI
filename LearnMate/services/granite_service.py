"""
LearnMate IBM Granite Service
Handles all communication with IBM watsonx.ai API using IBM Granite models.
Falls back to DEMO MODE when credentials are unavailable.
"""
from __future__ import annotations

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('IBM_WATSONX_API_KEY', '').strip()
PROJECT_ID = os.getenv('IBM_WATSONX_PROJECT_ID', '').strip()
WATSONX_URL = os.getenv('IBM_WATSONX_URL', 'https://us-south.ml.cloud.ibm.com').strip()
MODEL_ID = 'ibm/granite-13b-instruct-v2'

_iam_token_cache = {'token': None, 'expires': 0}


def _get_iam_token():  # -> Optional[str]
    """Retrieve IBM IAM access token, with simple in-memory cache."""
    import time
    if not API_KEY:
        return None
    now = time.time()
    if _iam_token_cache['token'] and _iam_token_cache['expires'] > now + 60:
        return _iam_token_cache['token']
    try:
        resp = requests.post(
            'https://iam.cloud.ibm.com/identity/token',
            data={'grant_type': 'urn:ibm:params:oauth:grant-type:apikey', 'apikey': API_KEY},
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=15
        )
        resp.raise_for_status()
        data = resp.json()
        _iam_token_cache['token'] = data['access_token']
        _iam_token_cache['expires'] = now + data.get('expires_in', 3600)
        return _iam_token_cache['token']
    except Exception as e:
        print(f"[GraniteService] IAM token error: {e}")
        return None


def is_connected() -> bool:
    """Check if IBM Granite is properly configured and reachable."""
    return bool(API_KEY and PROJECT_ID)


def call_granite(prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> dict:
    """
    Send a prompt to IBM Granite via watsonx.ai.
    Returns {'success': bool, 'text': str, 'mode': 'live' | 'demo'}.
    """
    if not is_connected():
        return {'success': False, 'text': '', 'mode': 'demo',
                'error': 'IBM credentials not configured'}

    token = _get_iam_token()
    if not token:
        return {'success': False, 'text': '', 'mode': 'demo',
                'error': 'Could not obtain IAM token'}

    url = f"{WATSONX_URL}/ml/v1/text/generation?version=2023-05-29"
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    payload = {
        'model_id': MODEL_ID,
        'project_id': PROJECT_ID,
        'input': prompt,
        'parameters': {
            'decoding_method': 'greedy',
            'max_new_tokens': max_tokens,
            'temperature': temperature,
            'stop_sequences': ['<|endoftext|>']
        }
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        text = data.get('results', [{}])[0].get('generated_text', '').strip()
        return {'success': True, 'text': text, 'mode': 'live'}
    except requests.exceptions.HTTPError as e:
        return {'success': False, 'text': '', 'mode': 'demo',
                'error': f'HTTP {e.response.status_code}: {e.response.text[:200]}'}
    except Exception as e:
        return {'success': False, 'text': '', 'mode': 'demo', 'error': str(e)}


def call_granite_json(prompt: str, max_tokens: int = 1500) -> dict:
    """
    Call Granite and attempt to parse the response as JSON.
    Returns {'success': bool, 'data': dict|list, 'mode': str, 'raw': str}.
    """
    result = call_granite(prompt, max_tokens=max_tokens, temperature=0.4)
    if not result['success']:
        return {**result, 'data': None}

    text = result['text']
    # Try to extract JSON from the response
    try:
        # Find first { or [
        start = min(
            (text.find('{') if '{' in text else len(text)),
            (text.find('[') if '[' in text else len(text))
        )
        end_brace = text.rfind('}')
        end_bracket = text.rfind(']')
        end = max(end_brace, end_bracket)
        if start < end:
            json_str = text[start:end + 1]
            data = json.loads(json_str)
            return {'success': True, 'data': data, 'mode': result['mode'], 'raw': text}
    except json.JSONDecodeError:
        pass

    return {'success': True, 'data': None, 'mode': result['mode'], 'raw': text,
            'parse_error': 'Could not parse JSON from response'}
