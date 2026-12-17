import sys, traceback, importlib.util, time
from datetime import date
spec = importlib.util.spec_from_file_location("b", "scripts/buscar.py"); b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
from fast_flights import FlightQuery, Passengers, create_query
from fast_flights.fetcher import fetch_flights_html
for o, d, dia in [("AGP","BCN",date(2026,12,18)),("BCN","AGP",date(2026,12,20)),("AGP","BCN",date(2027,1,8))]:
    for intento in range(3):
        try:
            q = create_query(flights=[FlightQuery(date=dia.isoformat(), from_airport=o, to_airport=d)], seat="economy", trip="one-way", passengers=Passengers(adults=1), language="es", currency="EUR")
            html = fetch_flights_html(q)
            print(o, d, dia, "len", len(html), "title", html[html.find("<title>"):html.find("</title>")][:60])
            import re, json
            for m in re.finditer(r'<script[^>]*class="(ds:\d)"[^>]*>(.*?)</script>', html, re.S):
                js = m.group(2); body = js.split("data:", 1)[1] if "data:" in js else js
                print("  SCRIPT", m.group(1), "len", len(js), "head", js[:160].replace("\n"," "), "TAIL", js[-120:].replace("\n"," "))
            r = b.leer_google(html, o, d, dia); print("OK", r[:3]); break
        except Exception:
            traceback.print_exc(); time.sleep(8)
