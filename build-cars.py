"""Builds cars/<slug>.html, one in-depth page per car, from CARS below and the home page's shared parts
(head links, nav, footer, booking dialog). Run after changing either: python build-cars.py
Every price, figure and history line is a stand-in for the mock (data-assumed on the page)."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
INSPECTION = ['Brakes: discs and pads measured', 'Tyres: tread and age checked', 'Suspension and steering',
              'Engine bay and fluids', 'Diagnostics scan, no fault codes', 'Bodywork and paint depth',
              'Interior, electrics and air con', 'Road test: town and motorway']

CARS = [
    dict(slug='bmw-m4-competition', name='BMW M4 Competition', year=2022, price='£58,900', status='available',
         lead='Toronto Red, one owner, 14,200 miles, full BMW service history.',
         alt='A red BMW M4 Competition coupe outside a glass showroom',
         crops=['Its front grille and kidney intakes', 'Its black alloy wheel and side sill', 'Its laser headlight'],
         figures=[('503', 'bhp'), ('3.9s', '0 to 62 mph'), ('14,200', 'miles'), ('1', 'owner')],
         spec=[('Engine', '3.0 litre twin-turbo straight six'), ('Gearbox', '8-speed M Steptronic automatic'), ('Drive', 'Rear-wheel drive'),
               ('Colour', 'Toronto Red metallic'), ('Interior', 'Black Merino leather'), ('MOT', 'First MOT due in 2025, passed'),
               ('Service history', 'Full BMW, two services')],
         history=[('2022', 'First registered, supplied new by a BMW dealer'), ('2023', 'First service at BMW, 7,800 miles'),
                  ('2024', 'Second service at BMW, 12,900 miles'), ('2026', 'Part-exchanged at SupaMotors, inspected and road-tested')],
         notes='Front tyres replaced with Michelin Pilot Sport 4S during preparation.'),
    dict(slug='porsche-911-964', name='Porsche 911 Carrera (964)', year=1992, price='£84,500', status='available',
         lead='Black over black leather, manual G50 gearbox, 61,000 miles, four owners.',
         alt='A black Porsche 911 of the 964 generation under a carport',
         crops=['Its round headlights and front bumper', 'Its Cup-style alloy wheel', 'Its cabin and side window'],
         figures=[('247', 'bhp'), ('5.7s', '0 to 62 mph'), ('61,000', 'miles'), ('4', 'owners')],
         spec=[('Engine', '3.6 litre air-cooled flat six'), ('Gearbox', '5-speed G50 manual'), ('Drive', 'Rear-wheel drive'),
               ('Colour', 'Black'), ('Interior', 'Black leather sports seats'), ('MOT', 'Twelve months from sale'),
               ('Service history', 'Stamped book and invoices since 1992')],
         history=[('1992', 'First registered in the UK'), ('2009', 'Engine top-end rebuild by a Porsche specialist, 48,000 miles'),
                  ('2019', 'Clutch and dual-mass flywheel replaced'), ('2026', 'Bought by SupaMotors, inspected and road-tested')],
         notes='Oil leaks checked on the ramp: a dry engine, rare for a 964.'),
    dict(slug='bmw-m4-coupe', name='BMW M4 Coupe', year=2020, price='Sold in November', status='sold',
         lead='Sapphire Black, DCT gearbox, 22,800 miles. Sold in November.',
         alt='A black BMW M4 coupe driving past autumn trees',
         crops=['Its headlights and front intakes', 'Its black alloy wheel', 'Its side profile on the move'],
         figures=[('425', 'bhp'), ('4.1s', '0 to 62 mph'), ('22,800', 'miles'), ('2', 'owners')],
         spec=[('Engine', '3.0 litre twin-turbo straight six'), ('Gearbox', '7-speed M DCT'), ('Drive', 'Rear-wheel drive'),
               ('Colour', 'Sapphire Black metallic'), ('Interior', 'Black and silverstone leather'), ('MOT', 'Twelve months from sale'),
               ('Service history', 'Full BMW, three services')],
         history=[('2020', 'First registered'), ('2023', 'Second owner'), ('2026', 'Sold by SupaMotors in November')],
         notes='Sold within nine days of listing.'),
    dict(slug='audi-s7-sportback', name='Audi S7 Sportback', year=2021, price='Sold in November', status='sold',
         lead='Mythos Black, quattro, 19,500 miles. Sold in November.',
         alt='A black Audi S7 Sportback parked in front of autumn trees',
         crops=['Its side window line and mirror', 'Its alloy wheel and red brake caliper', 'Its matrix LED headlight'],
         figures=[('339', 'bhp'), ('5.1s', '0 to 62 mph'), ('19,500', 'miles'), ('1', 'owner')],
         spec=[('Engine', '3.0 litre V6 TDI with electric compressor'), ('Gearbox', '8-speed tiptronic'), ('Drive', 'quattro all-wheel drive'),
               ('Colour', 'Mythos Black metallic'), ('Interior', 'Black Valcona leather'), ('MOT', 'Twelve months from sale'),
               ('Service history', 'Full Audi')],
         history=[('2021', 'First registered'), ('2024', 'Audi service, 14,000 miles'), ('2026', 'Sold by SupaMotors in November')],
         notes='Sold to a returning buyer.'),
    dict(slug='audi-rs6-avant', name='Audi RS 6 Avant', year=2021, price='Sold in October', status='sold',
         lead='Black, Vorsprung spec, 28,400 miles. Sold in October.',
         alt='The rear of a black Audi RS 6 Avant estate',
         crops=['Its rear light bar', 'Its oval exhaust tailpipe', 'Its black Audi rings'],
         figures=[('592', 'bhp'), ('3.6s', '0 to 62 mph'), ('28,400', 'miles'), ('1', 'owner')],
         spec=[('Engine', '4.0 litre twin-turbo V8'), ('Gearbox', '8-speed tiptronic'), ('Drive', 'quattro all-wheel drive'),
               ('Colour', 'Mythos Black metallic'), ('Interior', 'Black Valcona leather, RS honeycomb'), ('MOT', 'Twelve months from sale'),
               ('Service history', 'Full Audi')],
         history=[('2021', 'First registered'), ('2023', 'Audi service, 18,200 miles'), ('2026', 'Sold by SupaMotors in October')],
         notes='New rear tyres fitted before sale.'),
    dict(slug='bmw-435i-m-sport', name='BMW 435i M Sport', year=2016, price='Sold in October', status='sold',
         lead='Black, automatic, 52,300 miles. Sold in October.',
         alt='A black BMW 4 Series coupe on an empty car park',
         crops=['Its angel-eye headlights', 'Its headlight and bonnet line', 'Its wheel and front wing'],
         figures=[('302', 'bhp'), ('5.1s', '0 to 62 mph'), ('52,300', 'miles'), ('3', 'owners')],
         spec=[('Engine', '3.0 litre turbo straight six'), ('Gearbox', '8-speed Steptronic automatic'), ('Drive', 'Rear-wheel drive'),
               ('Colour', 'Black Sapphire metallic'), ('Interior', 'Black Dakota leather'), ('MOT', 'Twelve months from sale'),
               ('Service history', 'BMW and specialist')],
         history=[('2016', 'First registered'), ('2020', 'Third owner'), ('2026', 'Sold by SupaMotors in October')],
         notes='Sold with a fresh service and two new tyres.'),
]

def car(slug, name, year, price, miles, box, lead, alt, crops, bhp, sprint, owners, spec, history, notes):
    return dict(slug=slug, name=name, year=year, price=price, status='available', lead=lead, alt=alt, crops=crops,
                facts=f'{year}, {miles} miles, {box}',
                figures=[(bhp, 'bhp'), (sprint, '0 to 62 mph'), (miles, 'miles'), (owners, 'owner' if owners == '1' else 'owners')],
                spec=spec, history=history, notes=notes)


# the ten cars that came into stock after the featured pair; every figure is a stand-in for the mock
STOCK = [
    car('nissan-gt-r', 'Nissan GT-R', 2017, '£64,950', '31,400', 'dual-clutch',
        'Jet Black, two owners, 31,400 miles, full Nissan service history.', 'The rear of a black Nissan GT-R on a city road',
        ['Its round tail lights and Nissan badge', 'Its black alloy wheel and rear arch', 'Its titanium quad exhaust'], '557', '2.8s', '2',
        [('Engine', '3.8 litre twin-turbo V6'), ('Gearbox', '6-speed dual-clutch'), ('Drive', 'ATTESA all-wheel drive'),
         ('Colour', 'Jet Black pearl'), ('Interior', 'Black leather and Alcantara'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Full Nissan High Performance Centre')],
        [('2017', 'First registered'), ('2021', 'Second owner, 18,000 miles'), ('2024', 'Gearbox service, 27,500 miles'),
         ('2026', 'Bought by SupaMotors, inspected and road-tested')], 'Gearbox oil and filters changed during preparation.'),
    car('mercedes-amg-gt-r', 'Mercedes-AMG GT R', 2019, '£109,950', '12,800', 'dual-clutch',
        'Selenite Grey Magno, one owner, 12,800 miles, carbon ceramic brakes.', 'A matte grey Mercedes-AMG GT R facing the camera before tall silos',
        ['Its Panamericana grille and three-pointed star', 'Its LED headlight and front grille', 'Its bonnet vent and wing mirror'], '577', '3.6s', '1',
        [('Engine', '4.0 litre twin-turbo V8'), ('Gearbox', '7-speed AMG Speedshift dual-clutch'), ('Drive', 'Rear-wheel drive, rear-wheel steering'),
         ('Colour', 'Selenite Grey Magno'), ('Interior', 'Black Nappa leather, AMG bucket seats'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Full Mercedes-Benz')],
        [('2019', 'First registered, supplied new by Mercedes-Benz'), ('2022', 'Service B at Mercedes-Benz, 8,100 miles'),
         ('2026', 'Bought by SupaMotors, inspected and road-tested')], 'Matte paint inspected panel by panel: no polishing marks.'),
    car('bmw-m3-competition', 'BMW M3 Competition', 2018, '£39,950', '28,600', 'dual-clutch',
        'Grey with gold calipers, two owners, 28,600 miles, full BMW history.', 'A grey BMW M3 saloon on a forest road covered in autumn leaves',
        ['Its angel-eye headlight and kidney grille', 'Its black alloy wheel and gold caliper', 'Its side windows and roof line'], '444', '4.0s', '2',
        [('Engine', '3.0 litre twin-turbo straight six'), ('Gearbox', '7-speed M DCT'), ('Drive', 'Rear-wheel drive'),
         ('Colour', 'Grey metallic'), ('Interior', 'Black Merino leather'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Full BMW, four services')],
        [('2018', 'First registered'), ('2022', 'Second owner, 16,000 miles'), ('2026', 'Bought by SupaMotors, inspected and road-tested')],
        'Rear brake pads replaced during preparation.'),
    car('toyota-gr-supra', 'Toyota GR Supra 3.0', 2021, '£44,500', '11,900', 'automatic',
        'White, one owner, 11,900 miles, Toyota warranty to 2031 with servicing.', 'A white Toyota GR Supra in a car park below green hills',
        ['Its LED headlight and front intakes', 'Its black alloy wheel and red caliper', 'Its rear wheel arch and side sill'], '335', '4.3s', '1',
        [('Engine', '3.0 litre turbo straight six'), ('Gearbox', '8-speed automatic'), ('Drive', 'Rear-wheel drive'),
         ('Colour', 'Fuji White'), ('Interior', 'Black Alcantara and leather'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Full Toyota')],
        [('2021', 'First registered'), ('2024', 'Toyota service, 8,000 miles'), ('2026', 'Bought by SupaMotors, inspected and road-tested')],
        'Paint protection film on the front end, fitted from new.'),
    car('porsche-911-gt3', 'Porsche 911 GT3 (991.2)', 2018, '£139,900', '9,700', 'PDK',
        'GT Silver, one owner, 9,700 miles, Porsche Approved history.', 'The rear of a silver Porsche 911 GT3 on a country road',
        ['Its swan-neck rear wing', 'Its LED tail light', 'Its rear tyre and bumper'], '493', '3.4s', '1',
        [('Engine', '4.0 litre naturally aspirated flat six'), ('Gearbox', '7-speed PDK'), ('Drive', 'Rear-wheel drive, rear-axle steering'),
         ('Colour', 'GT Silver metallic'), ('Interior', 'Black leather, Race-Tex trim'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Full Porsche Centre')],
        [('2018', 'First registered, supplied new by a Porsche Centre'), ('2023', 'Major service at Porsche, 7,200 miles'),
         ('2026', 'Bought by SupaMotors, inspected and road-tested')], 'Never tracked, by its owner and by the Porsche Centre record.'),
    car('lamborghini-huracan-evo-spyder', 'Lamborghini Huracán EVO Spyder', 2020, '£214,950', '6,400', 'dual-clutch',
        'Arancio Borealis, one owner, 6,400 miles, nose lift.', 'An orange Lamborghini Huracán EVO Spyder in an underground car park',
        ['Its Y-shaped headlight', 'Its forged wheel and caliper', 'Its front air intakes'], '631', '3.1s', '1',
        [('Engine', '5.2 litre naturally aspirated V10'), ('Gearbox', '7-speed dual-clutch'), ('Drive', 'All-wheel drive'),
         ('Colour', 'Arancio Borealis'), ('Interior', 'Nero Ade leather with orange stitching'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Full Lamborghini')],
        [('2020', 'First registered'), ('2023', 'Lamborghini service, 4,900 miles'), ('2026', 'Bought by SupaMotors, inspected and road-tested')],
        'Front tyres replaced and the roof mechanism checked open and shut ten times.'),
    car('honda-nsx', 'Honda NSX (NA1)', 1991, '£79,950', '68,000', 'manual',
        'Formula Red, five owners, 68,000 miles, timing belt done in 2024.', 'A red Honda NSX of the first generation at a car meeting',
        ['Its front bumper and indicator', 'Its silver multi-spoke wheel', 'Its bonnet and pop-up headlight covers'], '270', '5.7s', '5',
        [('Engine', '3.0 litre VTEC V6, mid-mounted'), ('Gearbox', '5-speed manual'), ('Drive', 'Rear-wheel drive'),
         ('Colour', 'Formula Red'), ('Interior', 'Black leather'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Stamped book and specialist invoices')],
        [('1991', 'First registered in Japan'), ('2004', 'Imported to the UK'), ('2024', 'Timing belt and water pump, 66,500 miles'),
         ('2026', 'Bought by SupaMotors, inspected and road-tested')], 'Its original wheels come with the car.'),
    car('volkswagen-golf-gti', 'Volkswagen Golf GTI (Mk5)', 2008, '£8,995', '84,000', 'DSG',
        'Grey, lowered on coilovers, 84,000 miles, three owners.', 'A lowered grey Volkswagen Golf GTI in front of curved hangars',
        ['Its headlight and honeycomb grille', 'Its front wheel and yellow caliper', 'Its rear wheel and side skirt'], '197', '6.9s', '3',
        [('Engine', '2.0 litre turbo four'), ('Gearbox', '6-speed DSG'), ('Drive', 'Front-wheel drive'),
         ('Colour', 'Grey'), ('Interior', 'Interlagos tartan cloth'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Volkswagen and specialist, DSG serviced')],
        [('2008', 'First registered'), ('2019', 'Coilovers, wheels and front splitter fitted'), ('2026', 'Bought by SupaMotors, inspected and road-tested')],
        'The modifications are listed on the invoice; insurers need to know.'),
    car('porsche-taycan-turbo', 'Porsche Taycan Turbo', 2021, '£74,950', '21,300', 'automatic',
        'Volcano Grey, one owner, 21,300 miles, battery health 94 percent.', 'A grey Porsche Taycan Turbo parked on brick paving under trees',
        ['Its four-point LED headlight', 'Its black wheel and red caliper', 'Its bonnet and Porsche crest'], '671', '3.2s', '1',
        [('Motors', 'Two electric motors, 93 kWh battery'), ('Gearbox', '2-speed on the rear axle'), ('Drive', 'All-wheel drive'),
         ('Colour', 'Volcano Grey metallic'), ('Interior', 'Black leather-free trim'), ('MOT', 'Twelve months from sale'),
         ('Service history', 'Full Porsche Centre')],
        [('2021', 'First registered'), ('2024', 'Porsche service and battery check, 15,000 miles'), ('2026', 'Bought by SupaMotors, inspected and road-tested')],
        'Battery health tested at 94 percent; the report comes with the car.'),
    car('ford-mustang-1967', 'Ford Mustang (1967)', 1967, '£46,500', '4,100', 'manual',
        'Wimbledon White with black stripes, 289 V8, 4,100 miles since a full rebuild.', 'A white 1967 Ford Mustang outside industrial garage doors',
        ['Its running-horse grille and round headlight', 'Its chrome-lip wheel', 'Its rear wheel arch and roof line'], '225', '8.1s', '6',
        [('Engine', '4.7 litre (289) V8'), ('Gearbox', '4-speed manual'), ('Drive', 'Rear-wheel drive'),
         ('Colour', 'Wimbledon White, black stripes'), ('Interior', 'Black vinyl'), ('MOT', 'Exempt, tested anyway'),
         ('Service history', 'Rebuild invoices and photographs')],
        [('1967', 'Built in Dearborn, Michigan'), ('1990', 'Imported to the UK'), ('2021', 'Body-off restoration and engine rebuild'),
         ('2026', 'Bought by SupaMotors, inspected and road-tested')], 'Front disc brake conversion fitted during the restoration.'),
]

CARS[2:2] = STOCK  # in stock after the featured pair, before the sold cars
CARS[0]['facts'] = '2022, 14,200 miles, automatic'
CARS[1]['facts'] = '1992, 61,000 miles, manual'

# degrees to turn a model so its nose faces the Front view (each downloaded file faces its own way)
MODEL_YAW = {}

home = (ROOT / 'index.html').read_text(encoding='utf-8')


def cut(start, end):
    a = home.index(start)
    return home[a:home.index(end, a) + len(end)]


def up(html):
    """Point the home page's own links and files at it from one folder down."""
    html = re.sub(r'(href|src|srcset)="(?!https?:|mailto:|#top|data:|\.\./)([^"]*)"',
                  lambda m: f'{m[1]}="../{m[2]}"', html)
    html = re.sub(r'(?<=, )(img/)', r'../\1', html)  # srcset's later entries
    return html.replace('href="../#', 'href="../index.html#')


head_links = up(home[home.index('<link rel="icon"'):home.index('</head>')])
nav = up(cut('<header class="nav', '</header>'))
footer = up(cut('<footer class="footer', '</footer>'))
dialog = cut('<dialog class="bk"', '</dialog>')
actionbar = cut('<nav class="actionbar"', '</nav>')
scripts = up(home[home.index('<script>\n  // the red glide'):home.index('</body>')])


def page(c):
    sold = c['status'] == 'sold'
    title = f"{c['year']} {c['name']}"
    hero_img = f"../img/cars/{c['slug']}-hero"
    if sold:
        buttons = ('<a class="btn btn--primary" href="../inventory.html">See cars in stock</a>'
                   f'<a class="btn btn--secondary" href="mailto:sales@supamotors.example?subject={c["name"].replace(" ", "%20")}">Ask us to find one</a>')
    else:
        buttons = (f'<a class="btn btn--primary" href="mailto:sales@supamotors.example?subject=Reserve%20{c["name"].replace(" ", "%20")}" data-book data-intent="buy" data-car="{c["name"]}">Reserve this car<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg></a>'
                   f'<a class="btn btn--secondary" href="mailto:sales@supamotors.example?subject={c["name"].replace(" ", "%20")}">Ask about this car</a>')
    tag = '<span class="sold-tag sold-tag--hero">Sold</span>' if sold else ''
    gallery = ''.join(
        f'<figure class="pl-photo span-4" style="--pl-r: 1"><button type="button" class="gal-open m-zoom" data-photo="../img/cars/{c["slug"]}-{i}.webp" aria-label="Open photo {i} full size"><img src="../img/cars/{c["slug"]}-{i}.webp" srcset="../img/cars/{c["slug"]}-{i}-sm.webp 480w, ../img/cars/{c["slug"]}-{i}.webp 900w" sizes="(min-width: 1024px) 384px, 100vw" width="900" height="675" alt="{alt}" loading="lazy"></button></figure>'
        for i, alt in enumerate(c['crops'], 1))
    figures = ''.join(f'<div class="car-fig"><dt>{l}</dt><dd>{v}</dd></div>' for v, l in c['figures'])
    spec = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in c['spec'])
    history = ''.join(f'<li><span class="car-tl__year">{y}</span><span>{t}</span></li>' for y, t in c['history'])
    checks = ''.join(f'<li>{x}</li>' for x in INSPECTION)
    model = ROOT / 'models' / f"{c['slug']}.glb"
    showroom = f'''  <section class="section showroom" id="showroom" aria-labelledby="showroom-h">
    <div class="wrap">
      <div class="section-head"><h2 id="showroom-h">The {c['name']} in 3D</h2><p>Drag the car to walk round it, or pick a view.</p></div>
      <div class="showroom__stage" data-showroom data-model="../models/{c['slug']}.glb" data-yaw="{MODEL_YAW.get(c['slug'], 0)}">
        <img class="showroom__poster" src="{hero_img}.webp" width="2000" height="1125" alt="" loading="lazy">
        <canvas role="img" aria-label="A 3D model of the {c['name']}. Drag to turn it."></canvas>
        <p class="showroom__status" aria-live="polite" hidden></p>
      </div>
      <div class="showroom__controls" role="group" aria-label="Views of the car">
        <button type="button" class="bk-chip" data-view="front">Front</button><button type="button" class="bk-chip" data-view="side">Side</button><button type="button" class="bk-chip" data-view="rear">Rear</button><button type="button" class="bk-chip" data-view="top">Above</button>
        <button type="button" class="bk-chip showroom__spin" data-spin aria-pressed="true">Stop the turntable</button>
      </div>
    </div>
  </section>
''' if model.exists() else ''
    page_actionbar = '' if sold else actionbar.replace('href="#book"', f'href="../index.html#book" data-book data-car="{c["name"]}"')
    return f'''<!doctype html>
<html lang="en" data-type="place" data-radius="soft" data-buttons="pill" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}: {c['price'] if not sold else 'sold'} at SupaMotors</title>
<meta name="description" content="{title}. {c['lead']} Inspected and road-tested by SupaMotors in Riverside.">
<meta property="og:type" content="website">
<meta property="og:title" content="{title} at SupaMotors">
<meta property="og:description" content="{c['lead']}">
<meta property="og:image" content="../img/cars/{c['slug']}-hero.jpg">
<meta name="twitter:card" content="summary_large_image">
{head_links}</head>
<body>
<!-- built by build-cars.py from index.html's shared parts: edit there, then rebuild -->
{nav}

<main id="top">
  <section class="hero hero--place" data-enter aria-labelledby="hero-h">
    <img class="hero__bg" data-phone-fill src="{hero_img}.webp" srcset="{hero_img}-sm.webp 800w, {hero_img}.webp 2000w" sizes="100vw" width="2000" height="1125" alt="{c['alt']}" fetchpriority="high">
    <div class="wrap"><div class="hero-text">
      <div class="hero__text">
        {tag}<h1 id="hero-h">Used {title}</h1>
        <p class="hero__lead" data-assumed>{c['lead']}{'' if sold else ' ' + c['price'] + '.'}</p>
        <div class="btn-row">{buttons}</div>
      </div>
    </div></div>
  </section>

  <section class="section" id="gallery" aria-labelledby="gallery-h">
    <div class="wrap">
      <div class="section-head"><h2 id="gallery-h">The {c['name']} up close</h2><p>Photographed on our forecourt before it was listed.</p></div>
      <div class="grid">{gallery}</div>
      <dialog class="viewer" data-viewer aria-label="Photographs of the {c['name']}">
        <img src="" alt="" width="900" height="675">
        <div class="viewer__bar"><button type="button" class="bk-chip" data-prev>Previous</button><span data-step-count></span><button type="button" class="bk-chip" data-next>Next</button><button type="button" class="bk-chip" data-close>Close</button></div>
      </dialog>
    </div>
  </section>

{showroom}
  <section class="section" id="specs" aria-labelledby="specs-h">
    <div class="wrap">
      <div class="section-head"><h2 id="specs-h">Specification</h2><p>{c['year']} {c['name']}, as it {'left' if sold else 'stands in'} the showroom.</p></div>
      <div class="grid grid--top">
        <div class="span-6">
          <dl class="car-figs" data-assumed>{figures}</dl>
          <dl class="car-spec" data-assumed>{spec}</dl>
        </div>
        <figure class="pl-photo span-6 start-7" style="--pl-r: 1.25"><img src="{hero_img}-sm.webp" width="800" height="900" alt="{c['alt']}" loading="lazy"></figure>
      </div>
    </div>
  </section>

  <section class="section" id="inspection" aria-labelledby="inspection-h">
    <div class="wrap">
      <div class="grid grid--top">
        <div class="span-6">
          <div class="section-head"><h2 id="inspection-h">Inspection report and history</h2><p>Every point checked on our ramp before {'sale' if sold else 'the price went on'}. {c['notes']}</p></div>
          <ul class="checks car-checks">{checks}</ul>
          <ol class="car-tl" data-assumed>{history}</ol>
        </div>
        <figure class="pl-photo span-6 start-7" style="--pl-r: 1" data-moment="picture-develops"><img src="../img/ch-inspected.jpg" srcset="../img/ch-inspected-sm.jpg 760w, ../img/ch-inspected.jpg 2000w" sizes="(min-width: 1024px) 50vw, 100vw" width="2000" height="1200" alt="An open bonnet over a red engine on the workshop ramp" loading="lazy"></figure>
      </div>
    </div>
  </section>
</main>

{footer}

{dialog}

{page_actionbar}

{scripts}{'<script type="module" src="../showroom.js"></script>' + chr(10) if showroom else ''}</body>
</html>
'''


out = ROOT / 'cars'
out.mkdir(exist_ok=True)
for c in CARS:
    (out / f"{c['slug']}.html").write_text(page(c), encoding='utf-8')
stock = [c for c in CARS if c['status'] == 'available']
assert len(list(out.glob('*.html'))) >= len(CARS), 'every car has a page'

# the booking flow's step-one list (booking.js imports it), so a new car needs no second edit
(ROOT / 'stock.js').write_text('// written by build-cars.py: the cars in stock, for the booking flow\nexport default ' + json.dumps(
    [{'title': c['name'], 'desc': f"{c['price']} · {c['facts']}"} for c in stock], ensure_ascii=False, indent=1) + ';\n', encoding='utf-8')

# a 4:3 tile for the inventory grid, cut from each car's hero
for c in stock:
    tile = ROOT / f"img/cars/{c['slug']}-tile.jpg"
    if not tile.exists():
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ROOT / f"img/cars/{c['slug']}-hero.jpg"),
                        '-vf', 'crop=1500:1125:250:0,scale=800:600', '-q:v', '4', str(tile)], check=True)


# a WebP beside every car JPEG (the JPEGs stay for share previews): about a third of the bytes
for jpg in (ROOT / 'img/cars').glob('*.jpg'):
    webp = jpg.with_suffix('.webp')
    if not webp.exists():
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(jpg), '-c:v', 'libwebp', '-quality', '78', str(webp)], check=True)


def at_root(html):
    """The home page's own section links, from a page beside it."""
    return re.sub(r'href="#(?!top")', 'href="index.html#', html)


tiles = ''.join(
    f'<a class="tile span-4" href="cars/{c["slug"]}.html" data-price="{re.sub(r"\D", "", c["price"])}" data-year="{c["year"]}" data-miles="{re.sub(r"\D", "", c["facts"].split(", ")[1])}" style="view-transition-name: t-{c["slug"]}"><div class="tile__media"><img src="img/cars/{c["slug"]}-tile.webp" width="800" height="600" alt="{c["alt"]}" loading="lazy"></div>'
    f'<div class="tile__head"><h3>{c["name"]}</h3><span class="tile__price" data-assumed>{c["price"]}</span></div><p class="tile__facts" data-assumed>{c["facts"]}</p></a>'
    for c in stock)
inv_head = home[:home.index('</head>')]
inv_head = re.sub(r'<title>.*?</title>', f'<title>Used performance cars in stock: {len(stock)} at SupaMotors</title>', inv_head)
inv_head = re.sub(r'(<meta name="description" content=")[^"]*', rf'\g<1>{len(stock)} used performance cars in stock in Riverside, each inspected and road-tested, each with its own page. Reserve one or book a test drive.', inv_head)
inventory = f'''{inv_head}</head>
<body>
<!-- built by build-cars.py from index.html's shared parts: edit there, then rebuild -->
{at_root(cut('<header class="nav', '</header>'))}

<main id="top">
  <section class="hero hero--place" data-enter aria-labelledby="hero-h">
    <img class="hero__bg" data-phone-fill src="img/cars/porsche-911-gt3-hero.webp" srcset="img/cars/porsche-911-gt3-hero-sm.webp 800w, img/cars/porsche-911-gt3-hero.webp 2000w" sizes="100vw" width="2000" height="1125" alt="The rear of a silver Porsche 911 GT3 on a country road" fetchpriority="high">
    <div class="wrap"><div class="hero-text">
      <div class="hero__text">
        <h1 id="hero-h">Used performance cars in stock</h1>
        <p class="hero__lead" data-assumed>{len(stock)} cars on our Riverside forecourt, from £8,995 to £214,950.</p>
        <div class="btn-row"><a class="btn btn--primary" href="#stock">See the cars</a><a class="btn btn--secondary" href="index.html#visit">Find the showroom</a></div>
      </div>
    </div></div>
  </section>

  <section class="section" id="stock" style="--h: 2" data-stock aria-labelledby="stock-h">
    <div class="wrap">
      <div class="section-head"><h2 id="stock-h">Used cars for sale in Riverside</h2><p>Open a car for its photographs, specification and inspection report, then reserve it or book a drive.</p></div>
      <div class="stock-bar">
        <div class="bk-chips" role="group" aria-label="Price"><button type="button" class="bk-chip is-selected" data-band="all" aria-pressed="true">Any price</button><button type="button" class="bk-chip" data-band="0-50000" aria-pressed="false">Under £50,000</button><button type="button" class="bk-chip" data-band="50000-100000" aria-pressed="false">£50,000 to £100,000</button><button type="button" class="bk-chip" data-band="100000-1000000" aria-pressed="false">Over £100,000</button></div>
        <label class="stock-sort">Sort by <select data-sort><option value="">Featured</option><option value="price-up">Price, lowest first</option><option value="price-down">Price, highest first</option><option value="miles">Fewest miles</option><option value="year">Newest</option></select></label>
        <p class="stock-count" data-count aria-live="polite">Showing {len(stock)} of {len(stock)} cars</p>
      </div>
      <div class="grid">{tiles}</div>
    </div>
  </section>

  <section class="section" id="inspection" aria-labelledby="inspection-h">
    <div class="wrap">
      <div class="grid grid--top">
        <div class="span-6">
          <div class="section-head"><h2 id="inspection-h">The inspection every car gets</h2><p>Each car on this page went over our ramp before its price went on. The full report is on its own page.</p></div>
          <ul class="checks car-checks">{''.join(f'<li>{x}</li>' for x in INSPECTION)}</ul>
        </div>
        <figure class="pl-photo span-6 start-7" style="--pl-r: 1" data-moment="picture-develops"><img src="img/ch-inspected.jpg" srcset="img/ch-inspected-sm.jpg 760w, img/ch-inspected.jpg 2000w" sizes="(min-width: 1024px) 50vw, 100vw" width="2000" height="1200" alt="An open bonnet over a red engine on the workshop ramp" loading="lazy"></figure>
      </div>
    </div>
  </section>
</main>

{at_root(footer.replace('href="../', 'href="'))}

{dialog}

{at_root(actionbar)}

{home[home.index('<script>\n  // the red glide'):home.index('</body>')]}</body>
</html>
'''
(ROOT / 'inventory.html').write_text(inventory, encoding='utf-8')
assert inventory.count('class="tile span-4"') == len(stock), 'every car in stock is on the inventory'
print(f'built {len(CARS)} car pages, inventory.html with {len(stock)} cars, stock.js')
