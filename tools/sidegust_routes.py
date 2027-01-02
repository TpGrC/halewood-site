# Builds SEO route pages for Sidegust: /sidegust/routes/<slug>/ + index. Run: python3 tools/sidegust_routes.py
import json, os, html
R = [
 ("brenner", "Brenner Pass", "Munich", 48.1374, 11.5755, "Verona", 45.4384, 10.9916, "The Brenner (A13/A22) is the main truck route between Germany and Italy and crosses the Alps at about 1,370 m. Föhn winds in the Wipp valley, snow and ice in winter and fog in the Po plain are the usual risks. Austria and Italy have weekend truck bans."),
 ("gotthard", "Gotthard", "Basel", 47.5596, 7.5886, "Milan", 45.4642, 9.19, "The Gotthard road tunnel is the main north–south truck route through Switzerland. Switzerland bans trucks over 3.5 t at night (22:00–05:00) and on Sundays, and snow and wind hit the approaches in winter."),
 ("mont-blanc-frejus", "Mont Blanc and Fréjus", "Lyon", 45.764, 4.8357, "Turin", 45.0703, 7.6869, "Trucks between France and Italy cross the Alps through the Mont Blanc or Fréjus tunnel. Mountain valleys bring snow, ice and strong gusts, and both countries have weekend truck bans."),
 ("tauern", "Tauern motorway", "Salzburg", 47.8095, 13.055, "Villach", 46.6111, 13.8558, "The Tauern motorway (A10) crosses the Austrian Alps with long climbs and tunnels. Snow, black ice and crosswind on bridges are common in winter, and Austria has a weekend truck ban."),
 ("a7-germany", "A7 through Kassel", "Hamburg", 53.5511, 9.9937, "Würzburg", 49.7913, 9.9534, "The A7 is Germany's longest motorway and a key truck corridor. The hills around Kassel and the Rhön get snow, fog and strong gusts, and Germany bans trucks on Sundays."),
 ("berlin-warsaw", "A2 Berlin–Warsaw", "Berlin", 52.52, 13.405, "Warsaw", 52.2297, 21.0122, "The A2 is the main truck corridor between Germany and Poland. Open plains bring strong side winds, and winter brings snow, freezing fog and black ice."),
 ("la-jonquera", "La Jonquera crossing", "Barcelona", 41.3874, 2.1686, "Montpellier", 43.6108, 3.8767, "The AP-7/A9 crossing at La Jonquera is the busiest truck route between Spain and France. The Tramontane wind gusts strongly across the motorway, and France has a weekend truck ban."),
 ("madrid-bordeaux", "Madrid–Bordeaux", "Madrid", 40.4168, -3.7038, "Bordeaux", 44.8378, -0.5792, "This route crosses the plateau of Castile and the western Pyrenees. Snow on the high plateau, fog and Atlantic storms with strong gusts are the main risks."),
 ("athens-thessaloniki", "Athens–Thessaloniki", "Athens", 37.9838, 23.7275, "Thessaloniki", 40.6401, 22.9444, "The A1 is the main truck motorway in Greece. Strong north winds, snow on the high sections in winter and fog in the plains can make it dangerous."),
 ("thessaloniki-sofia", "Thessaloniki–Sofia", "Thessaloniki", 40.6401, 22.9444, "Sofia", 42.6977, 23.3219, "The route through the Struma valley links Greece and Bulgaria. Winter brings snow and ice on the higher parts and fog in the valley."),
 ("bucharest-brasov", "Bucharest–Brașov (Prahova valley)", "Bucharest", 44.4268, 26.1025, "Brașov", 45.6427, 25.5887, "The Prahova valley route crosses the Carpathians. Heavy snow, ice and fog are common in winter, and traffic is often slow on the mountain part."),
 ("oslo-stockholm", "Oslo–Stockholm (E18)", "Oslo", 59.9139, 10.7522, "Stockholm", 59.3293, 18.0686, "The E18 links Norway and Sweden through long forest sections. Snow, black ice and freezing rain are frequent in winter."),
 ("dover-manchester", "Dover–Manchester", "Dover", 51.1279, 1.3134, "Manchester", 53.4808, -2.2426, "The M20, M25 and M6 carry most UK freight from Dover. Atlantic storms bring strong gusts, heavy rain and fog."),
 ("i80-wyoming", "I-80 across Wyoming", "Salt Lake City", 40.7608, -111.891, "Cheyenne", 41.14, -104.8202, "I-80 across southern Wyoming is known for extreme wind. Sections are often closed to light high-profile vehicles, and winter brings blowing snow and black ice."),
 ("i70-colorado", "I-70 through the Rockies", "Denver", 39.7392, -104.9903, "Grand Junction", 39.0639, -108.5506, "I-70 climbs over the Rockies through the Eisenhower Tunnel and Vail Pass, above 3,000 m. Snow, ice and steep grades make it one of the hardest truck routes in the US."),
 ("trans-canada-rogers", "Trans-Canada through Rogers Pass", "Calgary", 51.0447, -114.0719, "Kamloops", 50.6745, -120.3273, "The Trans-Canada Highway crosses the Rockies and Rogers Pass. Heavy snow, avalanche closures and black ice are common in winter."),
 ("br116-brazil", "BR-116 São Paulo–Curitiba", "São Paulo", -23.5505, -46.6333, "Curitiba", -25.4284, -49.2733, "The Régis Bittencourt highway (BR-116) is one of Brazil's busiest truck routes, with the steep Serra do Cafezal. Heavy tropical rain, fog and slippery roads cause frequent accidents."),
 ("hume-australia", "Hume Highway Sydney–Melbourne", "Sydney", -33.8688, 151.2093, "Melbourne", -37.8136, 144.9631, "The Hume Highway is Australia's main truck corridor. Strong crosswinds, heavy rain, fog in the ranges and summer bushfire smoke can make it dangerous."),
 ("n3-south-africa", "N3 Johannesburg–Durban", "Johannesburg", -26.2041, 28.0473, "Durban", -29.8587, 31.0218, "The N3 is South Africa's main freight route to the port of Durban. Van Reenen's Pass brings thick fog, storms and sometimes snow."),
 ("mumbai-pune", "Mumbai–Pune Expressway", "Mumbai", 19.076, 72.8777, "Pune", 18.5204, 73.8567, "The expressway climbs the Western Ghats. Monsoon rain, landslides and dense fog on the ghat section are the main risks for trucks."),
 ("mexico-queretaro", "México–Querétaro (57D)", "Mexico City", 19.4326, -99.1332, "Querétaro", 20.5888, -100.3899, "Federal Highway 57D carries much of Mexico's north–south freight. Storms in the rainy season, fog and strong winds on the high plateau are common."),
 ("istanbul-ankara", "Istanbul–Ankara (O-4)", "Istanbul", 41.0082, 28.9784, "Ankara", 39.9334, 32.8597, "The O-4 motorway and the Bolu mountain section are key truck routes in Turkey. Winter brings snow, ice and fog in the Bolu mountains."),
 ("los-libertadores", "Paso Los Libertadores", "Santiago", -33.4489, -70.6693, "Mendoza", -32.8895, -68.8458, "The Cristo Redentor crossing links Chile and Argentina over the Andes at more than 3,000 m. Snowstorms often close the pass to trucks in winter."),
]
OUT = 'sidegust/routes'
os.makedirs(OUT, exist_ok=True)
css = open('sidegust/index.html').read().split('<style>')[1].split('</style>')[0]
def page(slug, name, a, alat, alon, b, blat, blon, txt):
    link = f"/sidegust/app/?demo={slug}"
    t = f"{name} truck weather: crosswind, ice and snow — {a} to {b} | Sidegust"
    d = f"Live truck weather for {name}, {a} to {b}: crosswind gusts, black ice, snow and fog at the hour you pass, the safest time to leave, truck bans and official warnings."
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(t)}</title><meta name="description" content="{html.escape(d)}"><link rel="canonical" href="https://sidegust.com/routes/{slug}/">
<meta property="og:title" content="{html.escape(t)}"><meta property="og:image" content="https://halewoodsystems.com/img/sidegust/app.jpg"><link rel="icon" href="/sidegust/icon.svg" type="image/svg+xml"><meta name="theme-color" content="#0a0d12">
<style>{css}</style></head><body>
<header class="top"><div class="w"><a class="logo" href="/sidegust/"><img src="/sidegust/icon.svg" width="34" height="34" alt=""><span>Sidegust<small>by Halewood Systems</small></span></a>
<nav><a href="/sidegust/#features">Features</a><a href="/sidegust/#pricing">Pricing</a><a href="/sidegust/routes/">Truck routes</a></nav><div class="sp"><a class="b p" href="/sidegust/app/">Start free trial</a></div></div></header>
<section class="hero"><div class="grid-bg"></div><div class="w" style="grid-template-columns:1fr">
<div><span class="pill"><i></i>Live truck weather</span><h1><span>{html.escape(name)}</span></h1>
<p class="lead">{html.escape(a)} → {html.escape(b)}. {html.escape(txt)}</p>
<p><a class="b p" href="{link}" style="font-size:17px;padding:15px 24px">See the weather on this route now →</a> <a class="b" href="/sidegust/app/">Check your own route</a></p>
<p class="note">Live forecast for every part of the route at the hour you pass, with crosswind for empty and loaded trucks, black ice, snow, fog, the safest time to leave, EU breaks, truck bans and official warnings.</p></div></div></section>
<section class="alt"><div class="w"><h2>What Sidegust checks on {html.escape(name)}</h2><div class="grid">
<div class="card"><div class="ic"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h11a3 3 0 1 0-3-3M3 12h16a3 3 0 1 1-3 3M3 16h7a2.5 2.5 0 1 1-2.5 2.5"/></svg></div><h3>Crosswind</h3><p>Side gusts against the direction of the road, with lower limits for empty and high-sided trucks.</p></div>
<div class="card"><div class="ic"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20M3.3 7l17.4 10M20.7 7 3.3 17M12 6l-2.5-2M12 6l2.5-2M12 18l-2.5 2M12 18l2.5 2M6.8 9 3.9 10M6.8 9 6.2 6M17.2 15l2.9-1M17.2 15l.6 3M17.2 9l2.9 1M17.2 9l.6-3M6.8 15l-2.9-1M6.8 15l-.6 3"/></svg></div><h3>Ice, snow, fog</h3><p>Black ice on wet roads near 0 °C, freezing rain, heavy snow and thick fog, hour by hour.</p></div>
<div class="card"><div class="ic"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg></div><h3>When to leave</h3><p>The departure times for the next 24 hours, from clear to dangerous, and where to wait if your time is fixed.</p></div>
</div></div></section>
<section><div class="w"><h2>Other truck routes</h2><p class="sub">{" · ".join(f'<a href="/sidegust/routes/{r[0]}/" style="color:var(--ac)">{html.escape(r[1])}</a>' for r in R if r[0]!=slug)}</p></div></section>
<footer><div class="w"><div><b style="color:#fff">Sidegust</b> · a product of <a href="https://halewoodsystems.com/" style="color:var(--ac)">Halewood Systems</a></div><div style="width:100%;font-size:12.5px">Planning aid only. Official road and weather warnings come first.</div></div><div class="hwx"><div class="w"><a class="hwb" href="https://halewoodsystems.com/"><svg viewBox="4 2 92 96" width="26" height="27" fill="none" aria-hidden="true"><path stroke="#fff" stroke-width="22" d="M85 2V32A18 18 0 0 1 67 50H33A18 18 0 0 0 15 68V98"/><path fill="#2563FF" d="M4 2H26V34.7A34 34 0 0 0 4 50.3ZM96 98H74V65.3A34 34 0 0 0 96 49.7Z"/></svg><span>Part of<b>Halewood Systems</b></span></a><nav class="hwn" aria-label="Halewood Systems brands"><a href="https://windrova.com/">Windrova</a><a href="/sidegust/" aria-current="true">Sidegust</a><a href="https://lessencedenina.com/">L'Essence de Nina</a><a href="https://halewoodsystems.com/about/">About the company</a></nav></div></div></footer>
</body></html>'''
for r in R:
    os.makedirs(f'{OUT}/{r[0]}', exist_ok=True)
    open(f'{OUT}/{r[0]}/index.html', 'w').write(page(*r))
idx = page('', 'Truck route weather', 'Europe', 0, 0, 'North America', 0, 0, 'Live crosswind, ice, snow and fog for the main truck corridors and mountain passes of the world.').replace('<a class="b p" href="/sidegust/app/?demo="','<a class="b p" href="/sidegust/app/?demo=1"')
open(f'{OUT}/index.html', 'w').write(idx)
json.dump({r[0]: {"f": {"lat": r[3], "lon": r[4], "name": r[2]}, "t": {"lat": r[6], "lon": r[7], "name": r[5]}, "n": r[1]} for r in R}, open('sidegust/routes/demos.json', 'w'))
sm = open('sitemap.xml').read()
add = ''.join(f'<url><loc>https://sidegust.com/routes/{r[0]}/</loc><lastmod>2026-12-27</lastmod></url>\n' for r in R if f'/sidegust/routes/{r[0]}/' not in sm)
if '/sidegust/routes/</loc>' not in sm: add += '<url><loc>https://sidegust.com/routes/</loc><lastmod>2026-12-27</lastmod></url>\n'
open('sitemap.xml', 'w').write(sm.replace('</urlset>', add + '</urlset>'))
print(len(R), 'pages')
