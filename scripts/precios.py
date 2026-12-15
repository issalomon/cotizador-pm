"""Guarda el precio promedio diario de oro, plata, cobre y el dólar en precios-historicos.json.

Promedio del día = (máximo + mínimo) / 2.
Fuente: Yahoo Finance (futuros COMEX GC=F, SI=F, HG=F y MXN=X).
"""
import json, os, sys, time, urllib.request, datetime as dt

OUT = os.path.join(os.path.dirname(__file__), '..', 'precios-historicos.json')
SYM = {'au': 'GC=F', 'ag': 'SI=F', 'cu': 'HG=F', 'fx': 'MXN=X'}
UA = {'User-Agent': 'Mozilla/5.0 (compatible; cotizador-precios/1.0)'}


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except Exception as e:
            print('reintento', url, e, file=sys.stderr)
            time.sleep(3 * (i + 1))
    raise SystemExit('No se pudo leer ' + url)


def serie(sym, rng):
    d = get(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d')
    r = d['chart']['result'][0]
    q = r['indicators']['quote'][0]
    tz = r['meta'].get('gmtoffset', 0)
    out = {}
    for t, h, l in zip(r['timestamp'], q['high'], q['low']):
        if h is None or l is None:
            continue
        day = dt.datetime.utcfromtimestamp(t + tz).strftime('%Y-%m-%d')
        out[day] = round((h + l) / 2, 4)
    return out


def main():
    rng = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else '1mo'
    data = {}
    if os.path.exists(OUT):
        data = json.load(open(OUT)).get('dias', {})
    for k, s in SYM.items():
        for day, v in serie(s, rng).items():
            if k == 'cu':
                v = round(v * 2204.62, 0)  # US$/lb a US$/t
            data.setdefault(day, {})[k] = v
    dias = {d: data[d] for d in sorted(data) if 'au' in data[d]}
    json.dump({'actualizado': dt.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC'),
               'nota': 'Promedio del día (máximo + mínimo) / 2. Oro y plata US$/oz troy, cobre US$/t, fx pesos por dólar. Futuros COMEX vía Yahoo Finance.',
               'dias': dias}, open(OUT, 'w'), separators=(',', ':'))
    print(len(dias), 'días')


main()
