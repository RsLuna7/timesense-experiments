"""Run timelab.py or scenes.py unchanged, sending requests to a chat-completions gateway.
usage: python gw.py timelab|scenes <their options> --model deepseek-v4.1-flash
"""
import ctypes, json, os, sys, threading, time, urllib.error, urllib.request
import timelab as tl

URL = os.environ.get('GW_URL', 'http://127.0.0.1:8000/v1/chat/completions')  # OpenAI-compatible endpoint
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
lock = threading.Lock()
stats = dict(requests=0, retries={}, prompt=0, cached=0, completion=0, reasoning=0, models={})


def send(cfg, messages, think, size):
    body = dict(model=cfg.model, messages=messages, temperature=0, stream=False, max_tokens=size,
                reasoning_effort='high' if think else 'none')
    for k in range(12):
        try:
            req = urllib.request.Request(URL, json.dumps(body).encode(), {'Content-Type': 'application/json'})
            r = json.load(opener.open(req, timeout=240))
            m, u = r['choices'][0]['message'], r['usage']
            rt = (u.get('completion_tokens_details') or {}).get('reasoning_tokens') or 0
            with lock:
                stats['requests'] += 1
                stats['prompt'] += u['prompt_tokens']
                stats['cached'] += (u.get('prompt_tokens_details') or {}).get('cached_tokens') or 0
                stats['completion'] += u['completion_tokens']
                stats['reasoning'] += rt
                stats['models'][r.get('model')] = stats['models'].get(r.get('model'), 0)+1
            return m.get('content') or '', u['completion_tokens'], rt
        except (OSError, ValueError, KeyError, TypeError, IndexError) as e:
            name = str(getattr(e, 'code', type(e).__name__))
            with lock:
                stats['retries'][name] = stats['retries'].get(name, 0)+1
            if name in ('400', '404') or k == 11:
                raise
            time.sleep(min(60, 1.5**k))


def ask(cfg, messages, cap=0, size=12):
    """Same contract as timelab.ask: answer, tokens, thinking tokens, interrupted."""
    if cfg.think == 'off' or not cap:
        text, n, rt = send(cfg, messages, False, size)
        return text, n, rt, False
    text, n, rt = send(cfg, messages, True, cap+size)
    if text.strip():
        return text, n, rt, False
    # Hit the cap before answering: answer directly, as the local version does.
    text, m, _ = send(cfg, messages, False, size)
    return text, n+m, rt, True


if __name__ == '__main__':
    which = sys.argv.pop(1)
    tl.ask = ask
    if which == 'scenes':
        import scenes as mod
    else:
        mod = tl
    # Keep this computer awake only while this process lives.
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    cfg = mod.config()
    code = mod.run(cfg)
    with cfg.out.with_suffix('.usage.jsonl').open('a', encoding='utf8') as f:
        print(json.dumps(stats, ensure_ascii=False), file=f)
    print(json.dumps(stats, ensure_ascii=False))
    raise SystemExit(code)
