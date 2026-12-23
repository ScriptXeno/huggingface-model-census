"""sx-hf-census: every public model, dataset and Space on the Hugging Face Hub, from the list API (cursor paging,
1,000 a page, metadata incl. file lists, tags, licence, base models, downloads). Each page is saved once as
data/<kind>/NNNNN.json.gz; state/<kind>.next holds the next URL, so a re-run resumes. data/<kind>/COMPLETE marks a
finished walk. Pace: one request every 2 s (HF allows 500 per 5 min; we use about 150) and we back off on 429."""
import gzip, json, os, re, socket, subprocess, sys, time, urllib.error, urllib.request

# Some DNS answers for huggingface.co timed out, so ask a second resolver first and drop an address after a failure.
HOST, ROUTER = 'huggingface.co', '1.1.1.1'
_ips, _gai = [], socket.getaddrinfo


def _refresh():
    try: out = subprocess.run(['dig', '+short', '+time=3', '@' + ROUTER, HOST, 'A'], capture_output=True, text=True, timeout=15).stdout
    except Exception: out = ''
    ips = [l for l in out.split() if re.fullmatch(r'[0-9.]+', l)]
    try: ips += [a[4][0] for a in _gai(HOST, 443, socket.AF_INET) if a[4][0] not in ips]
    except OSError: pass
    _ips[:] = ips


def _getaddrinfo(host, port, *a, **k):
    if host == HOST:
        if not _ips: _refresh()
        if _ips: return [(socket.AF_INET, socket.SOCK_STREAM, 6, '', (_ips[0], port))]
    return _gai(host, port, *a, **k)


socket.getaddrinfo = _getaddrinfo

UA = 'ScriptXeno-research/1.0 (+https://scriptxeno.github.io/about/)'
GAP = 2.0
EXPAND = {
    'models': 'author downloads downloadsAllTime likes tags siblings gated createdAt lastModified library_name '
              'pipeline_tag cardData safetensors gguf baseModels disabled',
    'datasets': 'author downloads downloadsAllTime likes tags siblings gated createdAt lastModified cardData '
                'mainSize disabled description citation paperswithcode_id',
    'spaces': 'author likes tags siblings createdAt lastModified cardData sdk runtime models datasets disabled',
}


def first_url(kind):
    e = '&'.join('expand[]=' + x for x in EXPAND[kind].split())
    return f'https://huggingface.co/api/{kind}?limit=1000&sort=createdAt&direction=1&{e}'


def fetch(url):
    back = 30
    while True:
        try:
            r = urllib.request.urlopen(urllib.request.Request(
                url, headers={'User-Agent': UA, 'Accept-Encoding': 'gzip'}), timeout=120)
            b = r.read()
            if r.headers.get('Content-Encoding') == 'gzip': b = gzip.decompress(b)
            m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get('Link') or '')
            rl = re.search(r'r=(\d+);t=(\d+)', r.headers.get('RateLimit') or '')
            if rl and int(rl.group(1)) < 50: time.sleep(int(rl.group(2)) + 1)  # near the window cap: wait it out
            return b, (m.group(1) if m else None)
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get('Retry-After') or back) if e.code == 429 else back
            print(time.strftime('%F %H:%M'), 'http', e.code, 'wait', wait, url[-80:], flush=True)
            if e.code in (400, 401, 403, 404) and back > 1000: raise
            time.sleep(wait)
        except Exception as e:
            print(time.strftime('%F %H:%M'), 'err', type(e).__name__, str(e)[:80], _ips[:1], flush=True)
            if _ips: _ips.pop(0)
            back = min(back, 60)  # another address is likely fine: retry soon
            time.sleep(back)
        back = min(back * 2, 1800)


def walk(kind):
    d = f'data/{kind}'; os.makedirs(d, exist_ok=True); os.makedirs('state', exist_ok=True)
    if os.path.exists(f'{d}/COMPLETE'): return
    sf = f'state/{kind}.next'
    page, url = (json.load(open(sf)) if os.path.exists(sf) else (0, first_url(kind)))
    while url:
        b, nxt = fetch(url)
        rows = json.loads(b)
        with open(f'{d}/{page:05d}.json.gz.tmp', 'wb') as f: f.write(gzip.compress(b, 6))
        os.replace(f'{d}/{page:05d}.json.gz.tmp', f'{d}/{page:05d}.json.gz')
        page += 1; url = nxt
        with open(sf + '.tmp', 'w') as f: json.dump([page, url], f)
        os.replace(sf + '.tmp', sf)
        if page % 50 == 0: print(time.strftime('%F %H:%M'), kind, 'page', page, 'rows', len(rows), flush=True)
        time.sleep(GAP)
    open(f'{d}/COMPLETE', 'w').write(time.strftime('%F %H:%M') + f' {page} pages\n')
    print(time.strftime('%F %H:%M'), kind, 'complete,', page, 'pages', flush=True)


if __name__ == '__main__':
    if not os.path.exists('frame.json'):
        json.dump({'started': time.strftime('%F %H:%M %z'), 'source': 'huggingface.co/api list endpoints',
                   'downloads': '30-day count at fetch time'}, open('frame.json', 'w'))
    for k in sys.argv[1:] or ['models', 'datasets', 'spaces']: walk(k)
