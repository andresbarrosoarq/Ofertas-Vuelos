import re, json, traceback
from fast_flights import FlightQuery, Passengers, create_query, get_flights
from fast_flights.fetcher import fetch_flights_html
from fast_flights.parser import parse
from selectolax.lexbor import LexborHTMLParser

for fr, to, d in [("AGP", "BCN", "2026-12-18"), ("BCN", "AGP", "2026-12-20"), ("AGP", "BCN", "2027-01-08")]:
    q = create_query(flights=[FlightQuery(date=d, from_airport=fr, to_airport=to)], seat="economy", trip="one-way",
                     passengers=Passengers(adults=1), language="es", currency="EUR")
    try:
        html = fetch_flights_html(q)
    except Exception as e:
        print("FETCH ERR", e); continue
    p = LexborHTMLParser(html)
    t = p.css_first("title")
    print(f"\n=== {fr}-{to} {d} len={len(html)} title={t.text() if t else None!r}")
    scripts = [s.attributes.get("class") for s in p.css("script") if s.attributes.get("class")]
    print("script classes:", scripts[:20])
    if "consent" in html[:5000].lower() or "unusual traffic" in html.lower():
        print("CONSENT/CAPTCHA page:", html[:600])
    s = p.css_first(r"script.ds\:1")
    if s:
        js = s.text()
        data = js.split("data:", 1)[1].rsplit(",", 1)[0]
        print("data head:", data[:300])
        try:
            payload = json.loads(data)
            print("payload len", len(payload), [type(x).__name__ + (f"[{len(x)}]" if isinstance(x, list) else "") for x in payload])
            for i in (2, 3, 7):
                if i < len(payload) and isinstance(payload[i], list):
                    print(f"payload[{i}] preview:", json.dumps(payload[i], ensure_ascii=False)[:1500])
        except Exception as e:
            print("JSON ERR", e)
    try:
        r = parse(html); print("PARSE OK", len(r), [(f.airlines, f.price) for f in r][:8])
    except Exception:
        traceback.print_exc()
