"""Catalog metadata only: which series exist and their first and last date. No values are read."""
import json, urllib.request, urllib.error
def get(u):
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script/1.0'}), timeout=60))
    except urllib.error.HTTPError as e:
        return {'error': e.code, 'body': e.read()[:300].decode('utf8', 'replace')}
WANT = {'SplyCur', 'FlowInExNtv', 'FlowOutExNtv', 'PriceUSD'}
for asset in ('btc', 'eth', 'usdt', 'usdc', 'usdt_eth', 'usdt_trx', 'usdt_omni', 'usdc_eth'):
    j = get(f'https://community-api.coinmetrics.io/v4/catalog-all/assets?assets={asset}')
    if 'error' in j:
        print(asset, j); continue
    for a in j['data']:
        for m in a.get('metrics', []):
            if m['metric'] in WANT:
                for f in m.get('frequencies', []):
                    if f.get('frequency') == '1d':
                        print(a['asset'], m['metric'], f.get('min_time', '')[:10], f.get('max_time', '')[:10], 'community' if f.get('community') else 'not-community')
