import os, math, html, json

OUT = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(str(s), quote=True)


def inr(n, sym=True):
    s = str(int(round(n)))
    if len(s) > 3:
        last, rest, parts = s[-3:], s[:-3], []
        while len(rest) > 2:
            parts.insert(0, rest[-2:]); rest = rest[:-2]
        if rest: parts.insert(0, rest)
        s = ','.join(parts) + ',' + last
    return ('₹' if sym else '') + s


def emi(price, rate=9.5, months=60, down=.2):
    P = price * (1 - down); r = rate / 1200
    return P * r * (1 + r) ** months / ((1 + r) ** months - 1)


def hx(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def mix(a, b, t):
    A, B = hx(a), hx(b)
    return '#%02x%02x%02x' % tuple(round(A[i] + (B[i] - A[i]) * t) for i in range(3))

# ------------------------------------------------------------------ car drawings
SHAPES = {
    'sedan': dict(
        body="M30,126 C28,112 38,106 54,105 L118,100 C134,80 150,68 172,65 L236,64 C258,66 276,80 298,98 L358,104 C372,106 378,114 377,126 L376,134 C375,138 372,140 368,140 L334,140 A32,32 0 0 0 270,140 L130,140 A32,32 0 0 0 66,140 L36,140 C31,140 30,135 30,126 Z",
        glass="M128,100 C142,84 154,73 174,71 L234,70 C252,72 268,84 286,98 Z",
        pillars=[(198, 6)], wheels=[98, 302], wy=140, r=26, belt=112,
        head="M352,107 L371,110 C374,112 374,116 370,117 L350,115 Z", tail="M31,110 L46,108 L46,116 L32,117 Z"),
    'hatchback': dict(
        body="M30,128 L30,104 C30,92 36,76 50,70 C60,64 74,61 92,60 L196,60 C220,62 240,76 262,94 L330,102 C344,104 350,112 350,124 L350,132 C350,138 346,140 340,140 L322,140 A32,32 0 0 0 258,140 L122,140 A32,32 0 0 0 58,140 L36,140 C32,140 30,136 30,128 Z",
        glass="M44,96 C46,84 52,74 62,70 C72,66 82,66 94,66 L194,66 C214,68 230,80 248,94 L248,96 Z",
        pillars=[(88, 12), (168, 6)], wheels=[90, 290], wy=140, r=26, belt=110,
        head="M326,106 L344,109 C347,111 346,115 342,115 L324,112 Z", tail="M31,100 L40,100 L40,112 L31,112 Z"),
    'suv': dict(
        body="M26,128 L26,92 C26,74 32,58 44,52 C52,48 62,46 76,46 L232,46 C254,48 272,62 292,82 L356,90 C370,92 376,100 376,112 L376,130 C376,136 372,138 366,138 L336,138 A34,34 0 0 0 268,138 L132,138 A34,34 0 0 0 64,138 L32,138 C28,138 26,134 26,128 Z",
        glass="M40,84 C40,70 46,60 56,56 C64,53 72,52 82,52 L230,52 C248,54 262,66 278,82 L278,84 Z",
        pillars=[(88, 14), (172, 6)], wheels=[98, 302], wy=137, r=29, belt=98, rails=True,
        head="M350,94 L370,98 C373,100 372,105 368,105 L348,102 Z", tail="M27,86 L36,86 L36,102 L27,102 Z"),
    'muv': dict(
        body="M24,128 L24,96 C24,78 30,64 42,58 C50,54 60,52 74,52 L246,52 C266,54 282,66 300,84 L356,92 C370,94 376,102 376,114 L376,130 C376,136 372,138 366,138 L336,138 A34,34 0 0 0 268,138 L132,138 A34,34 0 0 0 64,138 L30,138 C26,138 24,134 24,128 Z",
        glass="M38,88 C38,74 44,66 52,62 C60,58 68,58 78,58 L244,58 C260,60 274,72 288,86 L288,88 Z",
        pillars=[(82, 10), (148, 6), (212, 6)], wheels=[98, 302], wy=137, r=28, belt=100, rails=True,
        head="M350,96 L370,100 C373,102 372,107 368,107 L348,104 Z", tail="M25,90 L34,90 L34,106 L25,106 Z"),
}


def car_side(c, kind, uid, label=''):
    s = SHAPES[kind]
    lt, dk = mix(c, '#ffffff', .35), mix(c, '#000000', .38)
    out = [f'<svg viewBox="0 0 400 172" role="img" aria-label="{E(label)}"><defs>'
           f'<linearGradient id="b{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{lt}"/><stop offset=".5" stop-color="{c}"/><stop offset="1" stop-color="{dk}"/></linearGradient>'
           f'<linearGradient id="g{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d6e6f2"/><stop offset=".55" stop-color="#7f97ab"/><stop offset="1" stop-color="#3c4b58"/></linearGradient>'
           f'<radialGradient id="r{uid}"><stop offset="0" stop-color="#f3f4f6"/><stop offset="1" stop-color="#8b9199"/></radialGradient>'
           f'<clipPath id="cl{uid}"><path d="{s["glass"]}"/></clipPath></defs>'
           f'<ellipse cx="200" cy="{s["wy"] + s["r"] - 2}" rx="182" ry="8" fill="#000" opacity=".2"/>']
    if s.get('rails'):
        out.append('<path d="M78,44 L228,44" stroke="#2a2d31" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<path d="{s["body"]}" fill="url(#b{uid})"/>')
    out.append(f'<path d="{s["glass"]}" fill="url(#g{uid})"/>')
    for x, w in s['pillars']:
        out.append(f'<rect x="{x}" y="40" width="{w}" height="{s["belt"] - 40}" fill="{c}" clip-path="url(#cl{uid})"/>')
    # re-cover body above glass edge so pillars don't overflow the roofline
    out.append(f'<path d="{s["glass"]}" fill="none" stroke="{dk}" stroke-width="1.5" opacity=".6"/>')
    w1, w2 = s['wheels']
    b = s['belt']
    door = s['pillars'][-1][0] + 2
    out.append(f'<path d="M{w1 - 40},{b} L{w2 + 50},{b}" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>')
    out.append(f'<path d="M{door},{b - 4} L{door},{s["wy"] - 6}" stroke="{dk}" stroke-width="1.5" opacity=".7"/>')
    out.append(f'<rect x="{door - 34}" y="{b + 6}" width="14" height="4" rx="2" fill="{dk}"/><rect x="{door + 40}" y="{b + 6}" width="14" height="4" rx="2" fill="{dk}"/>')
    out.append(f'<path d="M{w1 + 36},{s["wy"] - 4} L{w2 - 36},{s["wy"] - 4}" stroke="#000" stroke-opacity=".28" stroke-width="5"/>')
    out.append(f'<path d="{s["head"]}" fill="#fff6d8" stroke="{dk}" stroke-width="1"/><path d="{s["tail"]}" fill="#c4271b"/>')
    for x in s['wheels']:
        r = s['r']
        sp = ''.join(f'<path d="M0,0 L{(r - 11) * math.cos(math.radians(a)):.1f},{(r - 11) * math.sin(math.radians(a)):.1f}" stroke="#6f767f" stroke-width="3.5" stroke-linecap="round"/>' for a in range(-90, 270, 72))
        out.append(f'<g transform="translate({x},{s["wy"]})"><circle r="{r}" fill="#16181b"/><circle r="{r - 3}" fill="none" stroke="#2c3036" stroke-width="2"/><circle r="{r - 10}" fill="url(#r{uid})"/>{sp}<circle r="4.5" fill="#2a2e33"/></g>')
    out.append('</svg>')
    return ''.join(out)


def car_front(c, kind, uid, label=''):
    tall = kind in ('suv', 'muv')
    roof, belt = (40, 90) if tall else (54, 98)
    lt, dk = mix(c, '#ffffff', .35), mix(c, '#000000', .38)
    def m(d): return d  # helper for readability
    hl = f"M86,{belt + 8} L142,{belt + 10} L140,{belt + 20} L92,{belt + 18} Z"
    hr = f"M314,{belt + 8} L258,{belt + 10} L260,{belt + 20} L308,{belt + 18} Z"
    slats = ''.join(f'<path d="M158,{belt + 12 + i * 5} L242,{belt + 12 + i * 5}" stroke="#3a3f46" stroke-width="1.5"/>' for i in range(3))
    return (f'<svg viewBox="0 0 400 172" role="img" aria-label="{E(label)}"><defs>'
            f'<linearGradient id="fb{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{lt}"/><stop offset=".55" stop-color="{c}"/><stop offset="1" stop-color="{dk}"/></linearGradient>'
            f'<linearGradient id="fg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d6e6f2"/><stop offset="1" stop-color="#4a5d6d"/></linearGradient></defs>'
            f'<ellipse cx="200" cy="162" rx="150" ry="8" fill="#000" opacity=".2"/>'
            f'<rect x="84" y="134" width="34" height="28" rx="7" fill="#16181b"/><rect x="282" y="134" width="34" height="28" rx="7" fill="#16181b"/>'
            f'<path d="M108,{belt - 8} L132,{roof} C134,{roof - 4} 138,{roof - 6} 144,{roof - 6} L256,{roof - 6} C262,{roof - 6} 266,{roof - 4} 268,{roof} L292,{belt - 8} Z" fill="url(#fb{uid})"/>'
            f'<path d="M118,{belt - 10} L139,{roof + 2} L261,{roof + 2} L282,{belt - 10} Z" fill="url(#fg{uid})"/>'
            f'<path d="M76,{belt + 2} C78,{belt - 6} 90,{belt - 10} 104,{belt - 10} L296,{belt - 10} C310,{belt - 10} 322,{belt - 6} 324,{belt + 2} L328,134 C328,142 322,146 314,146 L86,146 C78,146 72,142 72,134 Z" fill="url(#fb{uid})"/>'
            f'<ellipse cx="96" cy="{belt - 14}" rx="13" ry="8" fill="{dk}"/><ellipse cx="304" cy="{belt - 14}" rx="13" ry="8" fill="{dk}"/>'
            f'<path d="{hl}" fill="#fff6d8" stroke="{dk}"/><path d="{hr}" fill="#fff6d8" stroke="{dk}"/>'
            f'<rect x="152" y="{belt + 6}" width="96" height="22" rx="7" fill="#1d2024"/>{slats}<circle cx="200" cy="{belt + 17}" r="5" fill="#c9cdd2"/>'
            f'<rect x="176" y="{belt + 32}" width="48" height="11" rx="2" fill="#f4f4f0" stroke="#333" stroke-width=".8"/>'
            f'<rect x="120" y="132" width="160" height="7" rx="3.5" fill="#1d2024" opacity=".85"/></svg>')


def cabin(c, uid, label=''):
    return (f'<svg viewBox="0 0 400 220" role="img" aria-label="{E(label)}"><defs>'
            f'<linearGradient id="sk{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fc4e0"/><stop offset="1" stop-color="#f4ead7"/></linearGradient></defs>'
            f'<rect width="400" height="220" fill="url(#sk{uid})"/>'
            f'<path d="M150,120 L190,62 L210,62 L250,120 Z" fill="#8a8f96"/><path d="M199,70 L201,70 L203,84 L197,84 Z M198,92 L202,92 L204,110 L196,110 Z" fill="#f2f2f2"/>'
            f'<path d="M0,40 L0,0 L400,0 L400,40 C330,22 70,22 0,40 Z" fill="#202327"/>'
            f'<path d="M0,118 C90,96 310,96 400,118 L400,220 L0,220 Z" fill="#26292e"/>'
            f'<path d="M0,124 C90,102 310,102 400,124" stroke="{c}" stroke-width="2" stroke-dasharray="5 4" fill="none"/>'
            f'<rect x="92" y="112" width="84" height="30" rx="9" fill="#0e1013"/>'
            f'<path d="M106,134 A14,14 0 0 1 134,134" stroke="{c}" stroke-width="3" fill="none"/><path d="M140,134 A14,14 0 0 1 168,134" stroke="#5fd0c0" stroke-width="3" fill="none"/>'
            f'<rect x="210" y="108" width="96" height="54" rx="7" fill="#0d1520"/><path d="M220,150 L246,128 L268,140 L296,118" stroke="#5fd0c0" stroke-width="2.5" fill="none"/><circle cx="268" cy="140" r="4" fill="{c}"/>'
            f'<rect x="222" y="172" width="22" height="10" rx="3" fill="#15171a"/><rect x="272" y="172" width="22" height="10" rx="3" fill="#15171a"/>'
            f'<circle cx="134" cy="182" r="48" fill="none" stroke="#121417" stroke-width="12"/><path d="M90,186 L178,186 M134,186 L134,226" stroke="#121417" stroke-width="10"/><circle cx="134" cy="186" r="15" fill="#1a1c20" stroke="{c}" stroke-width="2"/></svg>')

# ------------------------------------------------------------------ event illustrations
def illus(cat, bg, fg, ac, uid, label=''):
    o = [f'<svg viewBox="0 0 400 240" role="img" aria-label="{E(label)}" preserveAspectRatio="xMidYMid slice"><rect width="400" height="240" fill="{bg}"/>']
    if cat == 'catering':
        o.append(f'<defs><linearGradient id="d{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbfbfc"/><stop offset="1" stop-color="#8e959e"/></linearGradient></defs>')
        o.append(f'<rect y="196" width="400" height="44" fill="{fg}" opacity=".18"/>')
        for i, x in enumerate((60, 340)):
            o.append(f'<circle cx="{x}" cy="182" r="16" fill="{ac}"/><circle cx="{x + (14 if i else -14)}" cy="188" r="10" fill="{fg}" opacity=".7"/>')
        o.append(f'<ellipse cx="200" cy="196" rx="132" ry="13" fill="#d5d9de"/><path d="M96,192 A104,96 0 0 1 304,192 Z" fill="url(#d{uid})"/>')
        o.append('<path d="M124,170 A80,74 0 0 1 176,112" stroke="#fff" stroke-width="8" stroke-linecap="round" fill="none" opacity=".75"/>')
        o.append('<rect x="193" y="92" width="14" height="10" fill="#9da3ab"/><circle cx="200" cy="88" r="11" fill="#b8bdc4"/>')
        for x in (168, 200, 232):
            o.append(f'<path d="M{x},66 c-12,-12 10,-20 0,-34" stroke="{fg}" stroke-width="5" stroke-linecap="round" fill="none" opacity=".45"/>')
    elif cat == 'decoration':
        o.append(f'<rect y="200" width="400" height="40" fill="{fg}" opacity=".15"/><rect x="80" y="186" width="240" height="18" rx="4" fill="{fg}" opacity=".35"/>')
        for i, a in enumerate(range(180, -1, -10)):
            x = 200 + 132 * math.cos(math.radians(a)); y = 208 - 150 * math.sin(math.radians(a))
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{13 if i % 2 else 11}" fill="{ac if i % 2 else fg}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#fff" opacity=".6"/>')
        for x in (150, 175, 200, 225, 250):
            top = 208 - 150 * math.sin(math.acos((x - 200) / 132))
            n = 5
            o.append(f'<path d="M{x},{top:.0f} L{x},{top + 16 * n:.0f}" stroke="{fg}" stroke-width="1.5" opacity=".5"/>')
            o += [f'<circle cx="{x}" cy="{top + 14 + 15 * k:.0f}" r="5" fill="{ac if k % 2 else "#fff"}"/>' for k in range(n)]
        for x, y, col in ((40, 70, ac), (360, 60, fg), (372, 98, ac)):
            o.append(f'<path d="M{x},{y + 26} q-6,30 4,60" stroke="{fg}" stroke-width="1.5" fill="none" opacity=".6"/><ellipse cx="{x}" cy="{y}" rx="20" ry="25" fill="{col}"/><ellipse cx="{x - 7}" cy="{y - 9}" rx="5" ry="8" fill="#fff" opacity=".45"/>')
    elif cat == 'food':
        o.append(f'<rect y="204" width="400" height="36" fill="{fg}" opacity=".15"/>')
        o.append(f'<rect x="186" y="196" width="28" height="12" fill="#c9ccd1"/><ellipse cx="200" cy="208" rx="60" ry="7" fill="#b8bcc2"/><ellipse cx="200" cy="194" rx="104" ry="9" fill="#e3e5e8"/>')
        for x, y, w, h in ((110, 140, 180, 52), (136, 96, 128, 46), (162, 60, 76, 38)):
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fff8ee"/>')
            drips = ''.join(f'Q{x + 8 + 16 * k},{y + 22} {x + 16 + 16 * k},{y + 10} ' for k in range(int(w / 16)))
            o.append(f'<path d="M{x},{y + 6} Q{x},{y} {x + 6},{y} L{x + w - 6},{y} Q{x + w},{y} {x + w},{y + 6} L{x + w},{y + 10} L{x},{y + 10} Z" fill="{ac}"/>')
            o.append(f'<path d="M{x},{y + 10} {drips}L{x + w},{y + 10} Z" fill="{ac}"/>')
            o.append(f'<rect x="{x}" y="{y + h - 6}" width="{w}" height="4" fill="{fg}" opacity=".35"/>')
        o.append(f'<circle cx="188" cy="54" r="9" fill="{fg}"/><circle cx="206" cy="50" r="11" fill="{ac}" stroke="{fg}" stroke-width="2"/><circle cx="220" cy="56" r="7" fill="{fg}"/>')
        for x in (60, 340):
            o.append(f'<path d="M{x - 18},150 L{x + 18},150 L{x + 13},180 L{x - 13},180 Z" fill="{fg}" opacity=".8"/><path d="M{x - 20},150 C{x - 20},126 {x + 20},126 {x + 20},150 Z" fill="{ac}"/>')
    elif cat == 'photography':
        for x, y, r in ((50, 50, 28), (350, 40, 20), (330, 190, 34), (70, 190, 18), (370, 120, 12)):
            o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ac}" opacity=".22"/>')
        o.append(f'<defs><radialGradient id="l{uid}" cx=".35" cy=".35"><stop offset="0" stop-color="{ac}"/><stop offset="1" stop-color="#101216"/></radialGradient></defs>')
        o.append('<rect x="150" y="62" width="100" height="34" rx="8" fill="#2c3036"/><rect x="92" y="84" width="216" height="128" rx="18" fill="#24272c"/><rect x="92" y="108" width="216" height="74" fill="#1a1c20"/>')
        o.append(f'<rect x="262" y="72" width="26" height="12" rx="3" fill="{ac}"/><rect x="110" y="94" width="30" height="10" rx="3" fill="#3a3f46"/>')
        o.append(f'<circle cx="200" cy="148" r="56" fill="#3a3f46"/><circle cx="200" cy="148" r="46" fill="#121417"/><circle cx="200" cy="148" r="34" fill="url(#l{uid})"/><circle cx="200" cy="148" r="14" fill="#08090b"/><circle cx="188" cy="136" r="7" fill="#fff" opacity=".7"/>')
    else:  # music
        o.append(f'<rect y="210" width="400" height="30" fill="{fg}" opacity=".15"/>')
        o.append(f'<path d="M110,0 L60,210 L160,210 Z M290,0 L240,210 L340,210 Z" fill="{ac}" opacity=".14"/>')
        o.append('<rect x="56" y="70" width="104" height="146" rx="10" fill="#24272c"/>')
        o.append(f'<circle cx="108" cy="104" r="20" fill="#111"/><circle cx="108" cy="104" r="8" fill="{ac}"/><circle cx="108" cy="168" r="34" fill="#111"/><circle cx="108" cy="168" r="14" fill="{ac}"/>')
        o.append(f'<rect x="196" y="150" width="160" height="66" rx="10" fill="#2b2f35"/><circle cx="252" cy="178" r="26" fill="#0f1012"/><circle cx="252" cy="178" r="8" fill="{ac}"/><path d="M318,160 L296,182" stroke="#c9ccd1" stroke-width="4" stroke-linecap="round"/><circle cx="330" cy="200" r="6" fill="{ac}"/>')
        o.append(f'<g fill="{fg}"><circle cx="236" cy="92" r="11"/><rect x="245" y="40" width="4" height="54"/><path d="M245,40 L285,30 L285,44 L249,54 Z"/><circle cx="276" cy="82" r="11"/><rect x="285" y="30" width="4" height="54"/><circle cx="196" cy="60" r="8"/><rect x="202" y="20" width="3.5" height="42"/></g>')
    o.append('</svg>')
    return ''.join(o)

# ------------------------------------------------------------------ data: cars
CARS = [
    dict(slug='maruti-swift-zxi-2020', make='Maruti Suzuki', model='Swift', variant='ZXi', year=2020, km=38200, fuel='Petrol', gear='Manual', owner='1st', city='Chennai', price=585000, type='hatchback', colour='#c8102e', cname='Solid Fire Red', status='available',
         engine='1197 cc, 4-cylinder', power='89 bhp @ 6000 rpm', torque='113 Nm @ 4200 rpm', mileage='23.2 km/l (ARAI)', seats=5, boot='268 litres', reg='TN-09', ins='Comprehensive, valid till Mar 2027',
         feats=['Touchscreen infotainment with Android Auto & Apple CarPlay', 'Steering-mounted audio controls', 'Rear parking sensors & camera', 'Dual front airbags, ABS with EBD', 'Keyless entry & push-button start', 'Automatic climate control', 'Electrically folding mirrors', 'Alloy wheels (15 inch)'],
         desc='A single-owner city car that has done mostly office runs in Chennai. Serviced at the authorised workshop on schedule, with a fresh set of front tyres fitted at 35,000 km. Light clutch, tight steering and an easy 23 km/l make it a sensible first car.',
         scores=[96, 94, 88, 92, 84, 95], service=[('Oct 2025', '35,100 km — periodic service, front tyres replaced'), ('Nov 2024', '26,800 km — periodic service, brake pads'), ('Dec 2023', '18,200 km — periodic service'), ('Jan 2023', '9,400 km — free service')]),
    dict(slug='hyundai-creta-sx-2021', make='Hyundai', model='Creta', variant='SX 1.5 CRDi AT', year=2021, km=41500, fuel='Diesel', gear='Automatic', owner='1st', city='Bengaluru', price=1425000, type='suv', colour='#e8eaec', cname='Polar White', status='available',
         engine='1493 cc, 4-cylinder turbo diesel', power='113 bhp @ 4000 rpm', torque='250 Nm @ 1500 rpm', mileage='18.5 km/l (ARAI)', seats=5, boot='433 litres', reg='KA-03', ins='Comprehensive with zero-dep, valid till Aug 2026',
         feats=['Panoramic sunroof', '10.25-inch touchscreen with connected-car features', 'Ventilated front seats', 'Bose premium sound system', '6 airbags, ESC & hill-start assist', 'Wireless phone charger', 'LED headlamps and tail lamps', 'Cruise control'],
         desc='Top-spec diesel automatic with the panoramic sunroof and ventilated seats. Used by a family for weekend highway trips; the service book is fully stamped. Paint is original apart from a professionally repaired rear bumper scuff.',
         scores=[95, 93, 86, 90, 88, 96], service=[('Sep 2025', '40,200 km — periodic service, wheel alignment'), ('Sep 2024', '30,100 km — periodic service, battery replaced'), ('Oct 2023', '20,400 km — periodic service'), ('Nov 2022', '10,100 km — periodic service')]),
    dict(slug='honda-city-vx-2019', make='Honda', model='City', variant='VX CVT', year=2019, km=52800, fuel='Petrol', gear='Automatic (CVT)', owner='2nd', city='Hyderabad', price=940000, type='sedan', colour='#6b7079', cname='Modern Steel Metallic', status='available',
         engine='1497 cc i-VTEC, 4-cylinder', power='118 bhp @ 6600 rpm', torque='145 Nm @ 4600 rpm', mileage='18.0 km/l (ARAI)', seats=5, boot='510 litres', reg='TS-08', ins='Comprehensive, valid till Jan 2027',
         feats=['Electric sunroof', 'Paddle shifters', 'Leather upholstery', 'Rear AC vents', 'Cruise control', 'Touchscreen with navigation', 'Rear parking camera', 'Dual front airbags, ABS with EBD'],
         desc='Smooth CVT automatic with the roomy back seat and big boot the City is known for. Second owner since 2022. New battery and fresh coolant at the last service; the cabin is clean with no tears on the leather.',
         scores=[90, 92, 84, 88, 80, 90], service=[('Aug 2025', '51,900 km — periodic service, battery replaced'), ('Jul 2024', '43,000 km — periodic service, CVT fluid change'), ('Jun 2023', '34,800 km — periodic service'), ('May 2022', '26,100 km — ownership transfer & service')]),
    dict(slug='toyota-innova-crysta-gx-2018', make='Toyota', model='Innova Crysta', variant='2.4 GX 7-seater', year=2018, km=88000, fuel='Diesel', gear='Manual', owner='2nd', city='Chennai', price=1590000, type='muv', colour='#b9bec5', cname='Silver Metallic', status='reserved',
         engine='2393 cc, 4-cylinder turbo diesel', power='148 bhp @ 3400 rpm', torque='343 Nm @ 1400 rpm', mileage='13.7 km/l (ARAI)', seats=7, boot='300 litres (all rows up)', reg='TN-01', ins='Comprehensive, valid till Jun 2026',
         feats=['Captain seats in the second row', 'Rear AC with roof vents', 'Touchscreen audio with Bluetooth', '3 airbags, ABS with EBD', 'Rear parking sensors', 'Eco and Power drive modes', 'Tilt and telescopic steering', 'Auto-folding mirrors'],
         desc='Proven family workhorse with captain seats. Timing-related service, clutch and suspension bushes were all done at 80,000 km, so the big bills are behind it. A buyer has paid a holding deposit; you can join the waitlist in case the sale does not go through.',
         scores=[92, 86, 82, 85, 86, 91], service=[('Jul 2025', '80,400 km — major service, clutch & bushes'), ('Aug 2024', '70,300 km — periodic service'), ('Sep 2023', '60,100 km — periodic service, tyres replaced'), ('Oct 2022', '50,200 km — ownership transfer & service')]),
    dict(slug='tata-nexon-xz-plus-2022', make='Tata', model='Nexon', variant='XZ+ Revotron', year=2022, km=19700, fuel='Petrol', gear='Manual', owner='1st', city='Coimbatore', price=875000, type='suv', colour='#1f5fbf', cname='Daytona Blue', status='available',
         engine='1199 cc turbo petrol, 3-cylinder', power='118 bhp @ 5500 rpm', torque='170 Nm @ 1750 rpm', mileage='17.4 km/l (ARAI)', seats=5, boot='350 litres', reg='TN-37', ins='Comprehensive with zero-dep, valid till Feb 2027',
         feats=['Electric sunroof', '7-inch touchscreen with Harman audio', '5-star Global NCAP safety rating', 'Auto headlamps & rain-sensing wipers', 'Rear AC vents', 'Multi drive modes', 'Cruise control', 'Projector headlamps with DRLs'],
         desc='Low-mileage, under-four-year-old Nexon with the sunroof. The balance of the manufacturer warranty transfers to you. Tyres have more than 70% tread left and the car has never been in an accident.',
         scores=[98, 96, 95, 96, 94, 97], service=[('Nov 2025', '19,200 km — periodic service'), ('Nov 2024', '12,600 km — periodic service'), ('Dec 2023', '6,800 km — free service'), ('Jun 2023', '1,200 km — first free service')]),
    dict(slug='kia-seltos-htx-2020', make='Kia', model='Seltos', variant='HTX IVT', year=2020, km=34900, fuel='Petrol', gear='Automatic (IVT)', owner='1st', city='Pune', price=1260000, type='suv', colour='#3d434b', cname='Gravity Grey', status='available',
         engine='1497 cc Smartstream, 4-cylinder', power='113 bhp @ 6300 rpm', torque='144 Nm @ 4500 rpm', mileage='16.8 km/l (ARAI)', seats=5, boot='433 litres', reg='MH-12', ins='Comprehensive, valid till Oct 2026',
         feats=['Electric sunroof', '8-inch touchscreen with UVO connect', 'Push-button start with smart key', 'LED fog lamps and DRLs', 'Rear AC vents and USB charging', 'Hill-start assist & ESC', 'Leatherette seats', 'Paddle-free smooth IVT automatic'],
         desc='Easy, quiet automatic for city traffic. Ceramic coated in 2023 so the grey paint still has a deep shine. Both keys, owner’s manual and the complete service file come with the car.',
         scores=[94, 93, 92, 91, 87, 94], service=[('Jun 2025', '33,800 km — periodic service'), ('Jun 2024', '24,500 km — periodic service, brake fluid'), ('Jul 2023', '15,900 km — periodic service, ceramic coating'), ('Jul 2022', '7,800 km — periodic service')]),
    dict(slug='hyundai-i20-asta-2021', make='Hyundai', model='i20', variant='Asta (O)', year=2021, km=27300, fuel='Petrol', gear='Manual', owner='1st', city='Madurai', price=745000, type='hatchback', colour='#d9541e', cname='Fiery Red', status='sold',
         engine='1197 cc Kappa, 4-cylinder', power='82 bhp @ 6000 rpm', torque='115 Nm @ 4200 rpm', mileage='20.3 km/l (ARAI)', seats=5, boot='311 litres', reg='TN-59', ins='Comprehensive, valid till Apr 2026',
         feats=['10.25-inch touchscreen with navigation', 'Bose 7-speaker sound', 'Electric sunroof', '6 airbags', 'Wireless charger', 'Digital instrument cluster', 'Automatic climate control', 'Rear camera with guidelines'],
         desc='Top-spec i20 with the Bose system and sunroof. This car has been sold — see similar hatchbacks below, or ask us to tell you when the next i20 comes in.',
         scores=[95, 94, 90, 93, 89, 95], service=[('May 2025', '26,900 km — periodic service'), ('May 2024', '18,100 km — periodic service'), ('Jun 2023', '9,700 km — periodic service')]),
    dict(slug='maruti-ertiga-zxi-2019', make='Maruti Suzuki', model='Ertiga', variant='ZXi 7-seater', year=2019, km=61000, fuel='Petrol', gear='Manual', owner='1st', city='Chennai', price=820000, type='muv', colour='#7a3b2e', cname='Auburn Red', status='available',
         engine='1462 cc K15 smart hybrid', power='103 bhp @ 6000 rpm', torque='138 Nm @ 4400 rpm', mileage='19.3 km/l (ARAI)', seats=7, boot='209 litres (all rows up)', reg='TN-10', ins='Comprehensive, valid till Dec 2026',
         feats=['Seven seats with 50:50 split third row', 'Roof-mounted rear AC vents', 'Touchscreen with Android Auto & Apple CarPlay', 'Dual front airbags, ABS with EBD', 'Rear parking sensors', 'Cooled cup holders', 'Steering-mounted controls', 'Mild-hybrid with idle start-stop'],
         desc='A practical seven-seater kept by one family. Highway kilometres make up most of the reading, so the clutch and brakes have light wear. New tyres all round in 2025.',
         scores=[90, 89, 85, 86, 95, 90], service=[('Jul 2025', '60,200 km — periodic service, 4 new tyres'), ('Jul 2024', '49,800 km — periodic service'), ('Aug 2023', '38,900 km — periodic service, clutch plate'), ('Aug 2022', '28,000 km — periodic service')]),
    dict(slug='honda-amaze-vx-2020', make='Honda', model='Amaze', variant='VX i-DTEC', year=2020, km=45600, fuel='Diesel', gear='Manual', owner='1st', city='Tiruchirappalli', price=690000, type='sedan', colour='#4a5462', cname='Meteoroid Grey', status='available',
         engine='1498 cc i-DTEC, 4-cylinder diesel', power='99 bhp @ 3600 rpm', torque='200 Nm @ 1750 rpm', mileage='24.7 km/l (ARAI)', seats=5, boot='420 litres', reg='TN-45', ins='Comprehensive, valid till Sep 2026',
         feats=['Touchscreen with Android Auto & Apple CarPlay', 'Cruise control', 'Automatic climate control', 'Dual front airbags, ABS with EBD', 'Rear parking camera', 'Push-button start', 'LED DRLs', 'Diamond-cut alloy wheels'],
         desc='Frugal diesel compact sedan that returns well over 20 km/l on the highway. One owner, no accident history, and a clean interior. A good pick if you drive long distances.',
         scores=[93, 91, 87, 89, 83, 92], service=[('Oct 2025', '44,900 km — periodic service'), ('Oct 2024', '34,700 km — periodic service, fuel filter'), ('Nov 2023', '24,600 km — periodic service'), ('Nov 2022', '14,300 km — periodic service')]),
    dict(slug='mahindra-xuv700-ax7-2022', make='Mahindra', model='XUV700', variant='AX7 Diesel AT', year=2022, km=29800, fuel='Diesel', gear='Automatic', owner='1st', city='Bengaluru', price=2150000, type='suv', colour='#9b1c1c', cname='Red Rage', status='reserved',
         engine='2198 cc mHawk, 4-cylinder diesel', power='182 bhp @ 3500 rpm', torque='450 Nm @ 1750 rpm', mileage='16.0 km/l (claimed)', seats=7, boot='240 litres (all rows up)', reg='KA-51', ins='Comprehensive with zero-dep, valid till Nov 2026',
         feats=['Skyroof (panoramic)', 'ADAS with adaptive cruise and lane-keep assist', 'Twin 10.25-inch screens', 'Sony 3D sound with 12 speakers', '7 airbags', '360-degree camera', 'Powered driver seat with memory', 'Alexa built-in'],
         desc='Fully loaded seven-seat automatic with ADAS. A buyer has placed a refundable hold; join the waitlist and we will call you first if it opens up again.',
         scores=[97, 96, 93, 95, 92, 96], service=[('Sep 2025', '28,900 km — periodic service'), ('Sep 2024', '19,500 km — periodic service, software update'), ('Oct 2023', '10,100 km — periodic service')]),
]
ORDER = {'available': 0, 'reserved': 1, 'sold': 2}
CARS.sort(key=lambda c: ORDER[c['status']])
TYPES = [('hatchback', 'Hatchback'), ('sedan', 'Sedan'), ('suv', 'SUV'), ('muv', 'MUV / 7-seater')]
TNAME = dict(TYPES)
SNAME = {'available': 'Available', 'reserved': 'Reserved', 'sold': 'Sold'}
INSPECT = ['Engine', 'Transmission', 'Body & paint', 'Interior', 'Tyres & brakes', 'Electricals']


def title(c): return f"{c['year']} {c['make']} {c['model']}"

# ------------------------------------------------------------------ data: events
CATS = [
    ('catering', 'Catering', 'Full meals for weddings, functions and office events — vegetarian or non-vegetarian, buffet or banana-leaf service.'),
    ('decoration', 'Decoration', 'Stages, mandaps, entrances and themed party setups, with fresh flowers, balloons and lighting.'),
    ('food', 'Cakes, desserts & live counters', 'Celebration cakes, dessert tables and live food counters that guests queue up for.'),
    ('photography', 'Photography & video', 'Candid photography, wedding films and photobooths, with edited galleries delivered online.'),
    ('music', 'Music & entertainment', 'DJs, sound and lighting, and live traditional musicians for ceremonies and receptions.'),
]
CNAME = {k: n for k, n, _ in CATS}

V = []
def vendor(**k): V.append(k)

vendor(slug='annapoorna-caterers', cat='catering', name='Annapoorna Caterers', tag='Traditional South Indian vegetarian feasts, served on banana leaf.', bg='#fbefd2', fg='#2f6b2f', ac='#e0a100',
       start=350, unit='per plate', guests='50 – 2,000 guests', areas='Chennai, Kanchipuram, Chengalpattu', lead='10 days',
       about='A family-run kitchen that cooks the full wedding sappadu on site, with a cooking team and uniformed servers. Menus follow the traditional order of service, and the team can adjust for no-onion, no-garlic requests.',
       pk=[('Classic Sappadu', 350, 'per plate', ['Welcome drink', '2 sweets and 3 poriyal / kootu', 'Sambar, rasam and more kuzhambu', 'Rice, curd, appalam and pickle', 'Paal payasam', 'Served on banana leaf']),
           ('Kalyana Virundhu', 550, 'per plate', ['Everything in Classic', '4 sweets, including badam halwa', 'Vadai and one variety rice', 'Two payasams', 'Beeda and seasonal fruit', 'Uniformed serving team']),
           ('Grand Feast', 850, 'per plate', ['Everything in Kalyana Virundhu', 'Live dosa and appam counter', 'Breakfast spread for the muhurtham morning', 'Filter coffee counter', 'Silver-finish plates for the family table'])],
       listh='Sample menu', items=['Badam halwa', 'Jangiri', 'Vadai', 'Avial', 'Beans paruppu usili', 'Cabbage poriyal', 'Vatha kuzhambu', 'Mysore rasam', 'Lemon rice', 'Curd rice', 'Paal payasam', 'Beeda'],
       addons=[('Filter coffee counter', '₹45 per guest'), ('Extra server', '₹1,200 per person'), ('Clean-up crew after the event', '₹6,000')])
vendor(slug='spice-route-banquets', cat='catering', name='Spice Route Banquets', tag='Multi-cuisine buffets: North Indian, Chettinad, Indo-Chinese and continental.', bg='#f8e1d6', fg='#7a2414', ac='#e4572e',
       start=480, unit='per plate', guests='100 – 1,500 guests', areas='Chennai, Bengaluru', lead='14 days',
       about='Buffet caterers for receptions, corporate dinners and parties, with vegetarian and non-vegetarian kitchens kept separate. Every package includes chafing-dish setup, crockery and service staff.',
       pk=[('Silver Buffet', 480, 'per plate', ['2 starters', '2 vegetarian mains and 1 non-vegetarian main', 'Dal, rice and Indian breads', '1 dessert', 'Salad bar']),
           ('Gold Buffet', 720, 'per plate', ['4 starters', 'Biryani station', '3 vegetarian and 2 non-vegetarian mains', '2 desserts', 'Mocktail bar']),
           ('Platinum Buffet', 1150, 'per plate', ['Live tandoor counter', 'Pasta and noodle live station', 'Seafood main course', 'Dessert table with 5 items', 'Butler-served starters'])],
       listh='Sample menu', items=['Paneer tikka', 'Chicken 65', 'Veg manchurian', 'Chettinad chicken curry', 'Paneer butter masala', 'Dal makhani', 'Mutton biryani', 'Butter naan', 'Jeera rice', 'Gulab jamun', 'Ice cream with hot fudge'],
       addons=[('Live chaat counter', '₹90 per guest'), ('Seafood live grill', '₹220 per guest'), ('Extra dessert', '₹40 per guest')])
vendor(slug='green-leaf-kitchen', cat='catering', name='Green Leaf Kitchen', tag='Lighter, home-style menus for small gatherings and office lunches.', bg='#e5f0e0', fg='#24502f', ac='#8ab64a',
       start=420, unit='per plate', guests='20 – 300 guests', areas='Chennai, Coimbatore', lead='5 days',
       about='Seasonal, low-oil cooking with millet and whole-grain options, plus Jain and vegan menus on request. Suited to housewarmings, naming ceremonies and working lunches.',
       pk=[('Office Lunch Box', 420, 'per guest', ['Packed meal with millet rice', '2 sides and dal', 'Salad and fruit', 'Compostable packaging', 'Delivered by 12:30']),
           ('Garden Brunch', 650, 'per guest', ['Live dosa or millet pancake counter', 'Fresh juices', 'Fruit platter', '3 mains and 2 sides', 'Buffet setup and 2 servers']),
           ('Wellness Feast', 890, 'per guest', ['Everything in Garden Brunch', 'Salad bar with 6 toppings', 'Jaggery-based desserts', 'Herbal drinks counter', 'Printed menu cards'])],
       listh='Sample menu', items=['Ragi dosa', 'Kambu (pearl millet) pongal', 'Sprouts salad', 'Kootu with greens', 'Tomato rasam', 'Thinai (foxtail millet) curd rice', 'Karupatti (palm jaggery) payasam', 'Tender coconut drink'],
       addons=[('Jain or vegan menu', 'No extra charge'), ('Herbal drinks counter', '₹60 per guest'), ('Extra server', '₹1,000 per person')])
vendor(slug='petal-and-pillar-decor', cat='decoration', name='Petal & Pillar Décor', tag='Fresh-flower mandaps, stage backdrops and wedding entrances.', bg='#fbe3ea', fg='#8c1d40', ac='#f2a541',
       start=45000, unit='per event', guests='Halls up to 1,500 guests', areas='Chennai, Puducherry, Vellore', lead='3 weeks',
       about='Wedding decorators working with fresh marigold, jasmine, rose and orchids. The team builds and dismantles everything at the venue, and shares a sketch of the stage for approval a week before the event.',
       pk=[('Entrance & Stage', 45000, 'per event', ['Floral entrance arch', '20 ft stage backdrop', 'Sofa set for the couple', 'Petal-lined pathway', 'Set-up and dismantling']),
           ('Mandap Classic', 125000, 'per event', ['Fresh-flower mandap', 'Stage and entrance décor', 'Marigold and jasmine strings', '12 uplights', 'Welcome board with names']),
           ('Royal Wedding', 275000, 'per event', ['Everything in Mandap Classic', 'Ceiling drapes', 'Photo corner', 'Centrepieces for 30 tables', 'Flower decoration for the couple’s car'])],
       listh='What you get', items=['Stage sketch for approval', 'Fresh flowers sourced on the day', 'On-site team of 8–20', 'Lighting and power cabling', 'Dismantling and clean-up'],
       addons=[('Haldi or mehendi setup', 'from ₹30,000'), ('Car decoration', '₹6,500'), ('Rangoli at entrance', '₹4,000')])
vendor(slug='glow-box-events', cat='decoration', name='Glow Box Events', tag='Balloon décor, themed birthdays, baby showers and neon signs.', bg='#e3eefb', fg='#1d3f8c', ac='#ff6f9f',
       start=12000, unit='per event', guests='Homes and halls up to 300 guests', areas='Chennai, Bengaluru, Hyderabad', lead='4 days',
       about='Party stylists for birthdays, baby showers and anniversaries at home or in a hall. Pick a theme or bring your own; setup takes two to three hours.',
       pk=[('Balloon Basic', 12000, 'per event', ['Balloon arch', 'Fabric backdrop', 'Name banner', '50 room balloons', '2-hour setup']),
           ('Theme Party', 28000, 'per event', ['Choice of theme', 'Printed 8 × 8 ft backdrop', 'Styled cake table', 'Character cut-outs', 'Neon sign rental']),
           ('Grand Theme', 55000, 'per event', ['Everything in Theme Party', 'Balloon entry tunnel', 'Ceiling balloons', 'Kids’ play corner', 'Return-gift table'])],
       listh='Popular themes', items=['Jungle safari', 'Space and rockets', 'Princess', 'Superheroes', 'Pastel boho', 'Under the sea', 'Gold and black milestone birthday'],
       addons=[('Custom neon sign (to keep)', 'from ₹6,500'), ('Helium balloon bouquet', '₹1,800'), ('Same-day setup surcharge', '₹2,500')])
vendor(slug='sugar-studio-cakes', cat='food', name='Sugar Studio Cakes', tag='Custom celebration cakes, tiered wedding cakes and dessert tables.', bg='#fdecef', fg='#7c2945', ac='#f4b2c2',
       start=1800, unit='per kg', guests='Cakes from 1 kg to 20 kg', areas='Chennai, Madurai', lead='3 days',
       about='A home bakery turned studio that bakes everything to order with real butter. Eggless versions of every flavour are available, and tiered cakes are delivered and set up by the team.',
       pk=[('Celebration Cake', 1800, 'per kg', ['1 – 3 kg', 'Fresh cream or fondant finish', 'Up to 2 flavours', 'Custom topper', 'Eggless option']),
           ('Tiered Cake', 2400, 'per kg', ['2 – 4 tiers, 5 – 15 kg', 'Internal support structure', 'Cake stand on loan', 'Delivery and setup', 'Fresh-flower accents']),
           ('Dessert Table', 35000, 'per event', ['5 kg feature cake', '60 cupcakes', '50 dessert jars', 'Cookies with names', 'Styled table with props'])],
       listh='Flavours', items=['Belgian chocolate truffle', 'Red velvet', 'Rasmalai', 'Pineapple', 'Mango (in season)', 'Biscoff', 'Pistachio rose', 'Coffee walnut'],
       addons=[('Photo print on cake', '₹350'), ('Sugar flowers', 'from ₹1,200'), ('Delivery beyond 15 km', '₹400')])
vendor(slug='chaat-street-live', cat='food', name='Chaat Street Live Counters', tag='Pani puri, dosa, pav bhaji and jalebi counters cooked in front of guests.', bg='#fff1d1', fg='#8a3b0f', ac='#e8742c',
       start=110, unit='per guest', guests='75 – 1,000 guests', areas='Chennai, Bengaluru', lead='5 days',
       about='Street-food counters with cart-style setups and cooks in aprons and caps. Water for pani puri is filtered and the puris are fried on the day.',
       pk=[('Chaat Counter', 110, 'per guest', ['Pani puri', 'Dahi puri', 'Bhel puri', '1 cart-style counter', '2 cooks for 2 hours']),
           ('Street Food Fair', 220, 'per guest', ['Everything in Chaat Counter', 'Live dosa counter', 'Pav bhaji', 'Jalebi with rabri', '3 cart-style counters']),
           ('Midnight Munchies', 180, 'per guest', ['Masala corn', 'Grilled sandwiches', 'Chai and bun maska', 'Ideal for sangeet after-parties', '10 pm – 1 am service'])],
       listh='On the counters', items=['Pani puri', 'Dahi puri', 'Sev puri', 'Masala dosa', 'Ghee podi dosa', 'Pav bhaji', 'Jalebi with rabri', 'Masala chai'],
       addons=[('Extra hour of service', '₹4,000'), ('Kulfi add-on', '₹60 per guest'), ('Branded cart signage', '₹2,000')])
vendor(slug='kulfi-and-co', cat='food', name='Kulfi & Co.', tag='Kulfi carts, ice-cream rolls and paan counters for the end of the night.', bg='#e2f3f2', fg='#1d5c5c', ac='#f0b429',
       start=90, unit='per guest', guests='50 – 800 guests', areas='Chennai, Coimbatore, Puducherry', lead='4 days',
       about='Slow-cooked matka kulfi in eight flavours, served from a hand-painted cart. Paan is made fresh at the counter, with sweet, plain and no-tobacco options only.',
       pk=[('Kulfi Cart', 90, 'per guest', ['4 kulfi flavours', 'Hand-painted cart', '1 server', '2 hours of service', 'Falooda topping']),
           ('Dessert Bar', 160, 'per guest', ['6 kulfi flavours', 'Ice-cream rolls counter', 'Gulab jamun', '2 counters', '3 hours of service']),
           ('Sweet Finish', 210, 'per guest', ['Everything in Dessert Bar', 'Paan counter', 'Chocolate-dipped paan', 'Mukhwas station', 'Branded menu board'])],
       listh='Kulfi flavours', items=['Malai', 'Kesar pista', 'Mango', 'Paan', 'Chikoo', 'Rose', 'Filter coffee', 'Sitaphal (custard apple)'],
       addons=[('Extra hour', '₹3,000'), ('Extra flavour', '₹15 per guest'), ('Paan counter alone', '₹55 per guest')])
vendor(slug='frame-story-studio', cat='photography', name='Frame Story Studio', tag='Candid wedding photography and cinematic wedding films.', bg='#1f2226', fg='#f2f2f2', ac='#f2a541',
       start=65000, unit='per day', guests='Any size', areas='Tamil Nadu, Bengaluru, Kerala', lead='4 weeks',
       about='A team of candid photographers and filmmakers who cover weddings across South India. Edited photos are delivered in an online gallery within three weeks, and films within eight.',
       pk=[('Candid Day', 65000, 'per day', ['1 candid and 1 traditional photographer', 'Up to 8 hours', '400+ edited photos', 'Online gallery', 'Delivery in 3 weeks']),
           ('Wedding Story', 145000, 'for 2 days', ['2 photographers and 1 videographer', 'Highlight film, 4 – 5 minutes', 'Full ceremony video', '40-page album', 'Online gallery']),
           ('Full Cinema', 260000, 'for 3 days', ['Pre-wedding shoot', 'Drone footage where permitted', '20-minute documentary film', 'Two 40-page albums', 'Same-day edit teaser'])],
       listh='What you get', items=['Shot list agreed in advance', 'Colour-graded photos', 'Online gallery for guests', 'Raw files on request', 'Licensed music for films'],
       addons=[('Extra photographer', '₹18,000 per day'), ('Drone (where permitted)', '₹15,000'), ('Extra album', '₹22,000')])
vendor(slug='pixel-pop-photobooth', cat='photography', name='Pixel Pop Photobooth', tag='Photobooths with instant prints and 360° video booths.', bg='#ffe6db', fg='#b23a1e', ac='#2bb3a3',
       start=18000, unit='per event', guests='Any size', areas='Chennai, Bengaluru, Hyderabad', lead='5 days',
       about='Guests take their own photos and get prints in seconds, with your names and date on every strip. Props, backdrop and an attendant are included.',
       pk=[('Print Booth', 18000, 'for 3 hours', ['Photobooth with ring light', 'Unlimited 4 × 6 prints', 'Custom print template', 'Props basket', '1 attendant']),
           ('360° Video Booth', 26000, 'for 3 hours', ['Rotating 360° camera platform', 'Slow-motion clips', 'Instant QR sharing', 'LED surround', '2 attendants']),
           ('Booth Combo', 40000, 'for 4 hours', ['Print Booth and 360° Booth', 'Custom backdrop', 'Guest-book album', 'Digital copies of every photo', '3 attendants'])],
       listh='What you get', items=['Names and date on every print', 'Digital gallery link', 'Props matched to your theme', 'Guest-book album option', 'Setup in 45 minutes'],
       addons=[('Extra hour', '₹4,500'), ('Custom backdrop', '₹6,000'), ('Magnet prints', '₹2,500 per 100')])
vendor(slug='beat-junction-dj', cat='music', name='Beat Junction DJ', tag='DJs, sound and lighting for sangeets, parties and corporate nights.', bg='#16232b', fg='#e6f5ff', ac='#36c2ff',
       start=25000, unit='per event', guests='Up to 1,200 guests', areas='Chennai, Bengaluru, Coimbatore', lead='7 days',
       about='DJs who play Tamil, Hindi, Punjabi and English sets and read the room. Every package includes sound sized to your venue and a technician who stays through the event.',
       pk=[('Party DJ', 25000, 'for 4 hours', ['DJ with console', 'Sound for up to 200 guests', 'Basic party lighting', 'Wireless microphone', '1 technician']),
           ('Sangeet Night', 55000, 'for 5 hours', ['DJ and MC', 'Sound for up to 500 guests', 'Moving-head lights and haze', 'LED dance floor (16 × 16 ft)', 'Choreography track mixing']),
           ('Grand Stage', 95000, 'for 6 hours', ['Everything in Sangeet Night', 'Line-array sound for 1,200 guests', 'Truss lighting rig', 'Cold-pyro entry effect', 'Live percussionist'])],
       listh='What you get', items=['Playlist call a week before', 'Do-not-play list honoured', 'Backup console and power', 'Sound check before guests arrive', 'Licensed music'],
       addons=[('Live dhol player', '₹12,000'), ('Cold pyro (pair)', '₹8,000'), ('Extra hour', '₹6,000')])
vendor(slug='nadha-ensemble', cat='music', name='Nadha Ensemble', tag='Live nadaswaram and thavil for ceremonies, and instrumental fusion for receptions.', bg='#fff0d8', fg='#6b3a10', ac='#c88b1e',
       start=30000, unit='per event', guests='Any size', areas='Tamil Nadu, Bengaluru', lead='3 weeks',
       about='Traditional musicians who play for the muhurtham in the order of the rituals, and a separate fusion group for receptions that mixes violin, keyboard and percussion with film songs.',
       pk=[('Muhurtham Melam', 30000, 'per ceremony', ['2 nadaswaram and 2 thavil', 'Ritual-by-ritual music', 'Up to 3 hours', 'Traditional attire', 'Own sound']),
           ('Reception Fusion', 48000, 'for 3 hours', ['Violin, keyboard, flute and percussion', 'Film songs and classical pieces', 'Sound for 500 guests', 'Song requests taken', 'Stage setup']),
           ('Full Wedding', 72000, 'for 2 events', ['Muhurtham Melam', 'Reception Fusion', 'Welcome music at entrance', 'Coordination with your priest', 'Travel within 50 km'])],
       listh='Sample repertoire', items=['Mallari', 'Kalyana vaibhogame', 'Thillana', 'Ilaiyaraaja medley', 'A. R. Rahman medley', 'Vande Mataram (instrumental)'],
       addons=[('Extra hour', '₹7,000'), ('Vocalist for reception', '₹15,000'), ('Travel beyond 50 km', '₹25 per km')])

OCCASIONS = [
    ('Wedding & reception', 'The full set, from the muhurtham feast to the reception DJ.', ['Catering', 'Decoration', 'Photography & video', 'Music & entertainment'], 350),
    ('Birthday party', 'Themed setups, a showpiece cake and a photobooth for the kids.', ['Decoration', 'Cakes, desserts & live counters', 'Photography & video'], 80),
    ('Corporate event', 'Buffets, branded décor and sound for town halls and annual nights.', ['Catering', 'Music & entertainment', 'Photography & video'], 200),
    ('Housewarming & pooja', 'Home-style meals, flower décor and live traditional music.', ['Catering', 'Decoration', 'Music & entertainment'], 100),
]

STORIES = [
    ('Karthik S.', 'Bought 2020 Maruti Swift ZXi · Chennai', 'The 140-point inspection sheet matched what my own mechanic found, and RC transfer took less than two weeks without me visiting the RTO.'),
    ('Meera & Arvind', 'Wedding in Mylapore · 450 guests', 'Using the event planner saved us days of phone calls — Annapoorna Caterers and Petal & Pillar worked off one combined schedule.'),
    ('Deepak R.', 'Bought 2021 Hyundai Creta SX · Bengaluru', 'Booked a home test drive on Friday evening and used the EMI calculator to match our bank rate. Transparent pricing with zero surprises.'),
]

FAQS = [
    ('Are the car prices fixed or negotiable?', 'Every car is priced up front after our 140-point inspection. That price already includes RC ownership transfer, cleaning, and our 6-month engine & gearbox warranty — no surprise handling fees.'),
    ('Can I take a test drive at home?', 'Yes. Within Chennai, Bengaluru, Hyderabad, and Coimbatore city limits, we bring available cars to your home or office for a 30-minute test drive.'),
    ('What does the 7-day return window cover?', 'If you drive up to 500 km within 7 days of delivery and feel the car is not right for you, you can return it or swap for another car on our forecourt.'),
    ('How do combined event quotes work?', 'Pick the services you need or use the Event Budget Estimator on our events page. Within 48 hours we confirm availability with each vendor and send one consolidated quote with a 30% booking advance.'),
]

# ------------------------------------------------------------------ page shell
LOGO = ('<svg viewBox="0 0 36 36" aria-hidden="true">'
        '<defs><linearGradient id="rg-logo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f2573f"/><stop offset="1" stop-color="#c92d17"/></linearGradient></defs>'
        '<rect width="36" height="36" rx="10" fill="url(#rg-logo)"/>'
        '<path d="M10.5 26V10h7.8c3.6 0 6 2 6 5.2 0 2.5-1.5 4.2-3.9 4.8L25 26h-4.1l-4.1-5.5h-2.5V26h-3.8zm3.8-8.6h3.6c1.6 0 2.6-.8 2.6-2.1s-1-2.1-2.6-2.1h-3.6v4.2z" fill="#fff"/>'
        '<circle cx="28.5" cy="7.5" r="2.6" fill="#f5a623"/><circle cx="23.5" cy="5.5" r="1.4" fill="#ffe09e"/></svg>')

HEART_ICO = '<svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true"><path d="M10 17.2s-6.5-4.1-7.8-8.2C1.2 6 3.3 3.5 6 3.5c1.7 0 3.1.9 4 2.2.9-1.3 2.3-2.2 4-2.2 2.7 0 4.8 2.5 3.8 5.5-1.3 4.1-7.8 8.2-7.8 8.2z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>'
CMP_ICO = '<svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true"><path d="M4 6h12M13 3l3 3-3 3M16 14H4M7 11l-3 3 3 3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
SEARCH_ICO = '<svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true"><circle cx="9" cy="9" r="5.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M13.5 13.5L17 17" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
SHARE_ICO = '<svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true"><circle cx="15" cy="4.5" r="2" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="5" cy="10" r="2" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="15" cy="15.5" r="2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M6.8 9l6.4-3.5M6.8 11l6.4 3.5" stroke="currentColor" stroke-width="1.6"/></svg>'

DEMO_NOTE = 'This is a demo website, so the form is not connected yet and nothing has been sent. Connect it to your email or booking system to receive enquiries.'


def json_script(el_id, data):
    raw = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return f'<script type="application/json" id="{el_id}">{raw}</script>'


def cars_payload():
    return [
        dict(
            slug=c['slug'], title=title(c), variant=c['variant'], year=c['year'],
            km=c['km'], fuel=c['fuel'], gear=c['gear'], owner=c['owner'], city=c['city'],
            price=c['price'], type=c['type'], typeLabel=TNAME[c['type']],
            colour=c['colour'], cname=c['cname'], status=c['status'], statusLabel=SNAME[c['status']],
            engine=c['engine'], power=c['power'], torque=c['torque'], mileage=c['mileage'],
            seats=c['seats'], boot=c['boot'], feats=c['feats'],
            score=round(sum(c['scores']) / len(c['scores']) / 10, 1),
            order=ORDER[c['status']],
        )
        for c in CARS
    ]


def vendors_payload():
    return [
        dict(
            slug=v['slug'], cat=v['cat'], catName=CNAME[v['cat']], name=v['name'],
            tag=v['tag'], start=v['start'], unit=v['unit'], guests=v['guests'],
            areas=v['areas'], lead=v['lead'], pk=v['pk'], items=v['items'],
            bg=v['bg'], ac=v['ac'],
        )
        for v in V
    ]


def page(name, ttl, body, active='', desc='', extra=''):
    p = '../' if '/' in name else ''
    nav = [('index.html', 'Home', 'home'), ('cars.html', 'Used cars', 'cars'), ('events.html', 'Event services', 'events'), ('index.html#contact', 'Contact', 'contact')]
    links = ''.join(f'<a href="{p}{h}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for h, t, k in nav)
    foot_cars = ''.join(f'<li><a href="{p}cars.html?type={k}">{n}</a></li>' for k, n in TYPES)
    foot_ev = ''.join(f'<li><a href="{p}events.html#{k}">{n}</a></li>' for k, n, _ in CATS)
    theme_boot = '<script>try{var t=localStorage.getItem("af_theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>'
    drawer = '''<div id="drawer-backdrop" class="drawer-backdrop" hidden></div>
<aside id="shortlist-drawer" class="drawer" role="dialog" aria-modal="true" aria-labelledby="shortlist-title" hidden>
<div class="drawer-head"><h2 id="shortlist-title" style="font-size:20px">Your shortlist</h2><button type="button" id="shortlist-close" class="icon-btn" aria-label="Close shortlist">&times;</button></div>
<div id="shortlist-body" class="drawer-body"></div>
<div id="shortlist-foot" class="drawer-foot"></div>
</aside>'''
    doc = f'''<!DOCTYPE html>
<html lang="en" data-root="{p}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(ttl)}</title>
<meta name="description" content="{E(desc or 'Ragavendra: inspected second-hand cars and event services — catering, decoration, cakes, photography and music.')}">
{theme_boot}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&amp;family=Plus+Jakarta+Sans:wght@400;500;600;700&amp;display=swap">
<link rel="stylesheet" href="{p}css/style.css">
</head>
<body>
<header class="top"><div class="wrap nav">
<a class="brand" href="{p}index.html">{LOGO}Ragavendra</a>
<nav class="links" aria-label="Main">{links}</nav>
<div class="nav-tools">
<button type="button" id="theme-btn" class="tool-btn" aria-label="Toggle colour theme">Theme</button>
<button type="button" id="shortlist-btn" class="tool-btn" aria-label="Open saved shortlist">{HEART_ICO}<span>Saved</span><span id="shortlist-count" class="count-pill" hidden>0</span></button>
<a class="btn sm nav-cta" href="{p}cars.html">Browse cars</a>
</div>
</div></header>
<main>
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="foot-grid">
<div><a class="brand" href="{p}index.html">{LOGO}Ragavendra</a><p>Inspected second-hand cars and trusted event services, in one place.</p></div>
<div><h4>Used cars</h4><ul>{foot_cars}</ul></div>
<div><h4>Event services</h4><ul>{foot_ev}</ul></div>
<div><h4>Visit</h4><ul><li>142 Avinashi Road, Peelamedu, Coimbatore 641004</li><li>+91 98400 12345</li><li>hello@ragavendra.example</li><li>Mon – Sat, 9:30 am – 7:30 pm</li></ul></div>
</div>
<p class="legal">© 2026 Ragavendra. Listings, vendors, prices and contact details on this site are sample content for demonstration.</p>
</div></footer>
{drawer}
<button type="button" id="back-top" class="back-top" aria-label="Back to top">↑</button>
{extra}
<script src="{p}js/app.js" defer></script>
</body>
</html>
'''
    path = os.path.join(OUT, name)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(doc)


def car_card(c, p=''):
    e = emi(c['price'])
    overall = round(sum(c['scores']) / len(c['scores']) / 10, 1)
    t_str = title(c)
    return f'''<article class="card" data-slug="{c['slug']}" data-type="{c['type']}" data-status="{c['status']}">
<a class="card-link" href="{p}cars/{c['slug']}.html">
<div class="shot"><span class="tag {c['status']}">{SNAME[c['status']]}</span><span class="score-pill" title="140-point inspection score">★ {overall}/10</span>{car_side(c['colour'], c['type'], 'c' + c['slug'][:12].replace('-', '') + p.replace('.', 'u').replace('/', ''), f"{c['cname']} {c['model']}, side view")}</div>
<div class="info"><h3>{E(t_str)}</h3><p class="variant">{E(c['variant'])} · {c['fuel']} · {E(c['gear'])}</p>
<ul class="facts"><li>{inr(c['km'], False)} km</li><li>{c['owner']} owner</li><li>{E(c['city'])}</li></ul>
<div class="price"><strong>{inr(c['price'])}</strong><span>EMI from {inr(e)}/mo</span></div></div></a>
<div class="card-actions">
<button type="button" class="chip-btn" data-save-kind="car" data-save-slug="{c['slug']}" data-save-title="{E(t_str)}" data-save-sub="{E(c['city'])} · {inr(c['km'], False)} km" data-save-price="{inr(c['price'])}" data-save-href="cars/{c['slug']}.html" data-save-colour="{c['colour']}" aria-pressed="false">{HEART_ICO}<span class="save-label">Save</span></button>
<button type="button" class="chip-btn" data-cmp-slug="{c['slug']}" aria-pressed="false">{CMP_ICO}<span class="cmp-label">Compare</span></button>
<a class="view-go" href="{p}cars/{c['slug']}.html">Details →</a>
</div></article>'''


def vendor_card(v, p=''):
    return f'''<article class="card vcard" data-slug="{v['slug']}" data-cat="{v['cat']}">
<a class="card-link" href="{p}events/{v['slug']}.html">
<div class="art">{illus(v['cat'], v['bg'], v['fg'], v['ac'], 'v' + v['slug'][:10].replace('-', ''), CNAME[v['cat']] + ' illustration')}<span class="pkg-pill">{len(v['pk'])} packages</span></div>
<div class="info"><h3>{E(v['name'])}</h3><p class="variant">{E(v['tag'])}</p>
<ul class="facts"><li>{E(v['guests'])}</li><li>{E(v['areas'].split(',')[0])}</li></ul>
<div class="price"><span class="from">{inr(v['start'])} <small>{v['unit']}</small></span><span class="cta">View packages →</span></div></div></a>
<div class="card-actions">
<button type="button" class="chip-btn" data-save-kind="vendor" data-save-slug="{v['slug']}" data-save-title="{E(v['name'])}" data-save-sub="{E(CNAME[v['cat']])}" data-save-price="{inr(v['start'])} {v['unit']}" data-save-href="events/{v['slug']}.html" data-save-colour="{v['ac']}" data-save-cat="{E(CNAME[v['cat']])}" aria-pressed="false">{HEART_ICO}<span class="save-label">Save</span></button>
<a class="view-go" href="{p}events/{v['slug']}.html#enquire">Check date →</a>
</div></article>'''

# ------------------------------------------------------------------ home
def hero_scene():
    bulbs = []
    for (x0, y0, cx, cy, x1, y1, n) in ((-20, 40, 600, 170, 1220, 30, 30), (-20, 110, 420, 230, 980, 120, 22)):
        for i in range(n + 1):
            t = i / n
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
            bulbs.append(f'<circle cx="{x:.0f}" cy="{y + 9:.0f}" r="13" fill="#ffd27a" opacity=".22"/><circle cx="{x:.0f}" cy="{y + 9:.0f}" r="5.5" fill="#ffe3a3"/>')
    wires = '<path d="M-20,40 Q600,170 1220,30 M-20,110 Q420,230 980,120" stroke="#1a0a1b" stroke-width="2" fill="none"/>'
    stripes = ''.join(f'<path d="M{760 + i * 40},250 L{900},150 L{900 + (i - 3.5) * 2},150 L{800 + i * 40},250 Z" fill="{"#fff6e8" if i % 2 else "#f2a93b"}"/>' for i in range(8))
    scallop = ''.join(f'<path d="M{730 + i * 34},250 a17,17 0 0 0 34,0 Z" fill="{"#f2a93b" if i % 2 else "#fff6e8"}"/>' for i in range(10))
    city = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{420 - y}" fill="#3d1739"/>' for x, y, w in ((0, 330, 70), (80, 300, 50), (140, 350, 90), (240, 320, 60), (310, 360, 120), (440, 310, 40), (1080, 320, 60), (1150, 290, 60)))
    car = car_side('#e0432a', 'suv', 'hero', 'Red SUV parked in front of a decorated event marquee')
    car = car.replace('<svg viewBox="0 0 400 172"', '<svg x="70" y="250" width="700" height="301" viewBox="0 0 400 172"')
    return f'''<svg class="hero-scene" viewBox="0 0 1200 560" role="img" aria-label="A red SUV parked in front of a lit wedding marquee at dusk">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c1030"/><stop offset=".55" stop-color="#6e2647"/><stop offset=".8" stop-color="#d9763e"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".9"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient></defs>
<rect width="1200" height="430" fill="url(#sky)"/>{city}
<ellipse cx="900" cy="350" rx="300" ry="120" fill="url(#glow)"/>
<rect x="740" y="250" width="320" height="180" fill="#ffd690"/><rect x="760" y="270" width="280" height="160" fill="#ffe7b8"/>
<g fill="#7a2b4a" opacity=".55"><circle cx="830" cy="350" r="14"/><rect x="818" y="364" width="24" height="66" rx="10"/><circle cx="880" cy="345" r="14"/><rect x="868" y="359" width="24" height="71" rx="10"/><circle cx="975" cy="352" r="14"/><rect x="963" y="366" width="24" height="64" rx="10"/></g>
<rect x="840" y="388" width="120" height="42" rx="4" fill="#c2185b" opacity=".35"/>
{stripes}{scallop}
<rect x="726" y="250" width="10" height="180" fill="#f7e9d4"/><rect x="1064" y="250" width="10" height="180" fill="#f7e9d4"/>
<g>{''.join(f'<circle cx="{742 + i * 36}" cy="{268 + (i % 2) * 6}" r="7" fill="#f28c28"/><circle cx="{742 + i * 36}" cy="{284 + (i % 2) * 6}" r="6" fill="#ffbf3f"/>' for i in range(10))}</g>
<rect y="430" width="1200" height="130" fill="#1c1f23"/>
<rect y="430" width="1200" height="6" fill="#2a2e33"/>
{''.join(f'<rect x="{40 + i * 150}" y="508" width="80" height="6" rx="3" fill="#3b4047"/>' for i in range(8))}
{wires}{''.join(bulbs)}
{car}
</svg>'''


def build_home():
    avail = [c for c in CARS if c['status'] == 'available']
    tiles = ''.join(f'''<a class="tile" href="events.html#{k}"><div class="art">{illus(k, v['bg'], v['fg'], v['ac'], 't' + k, n + ' illustration')}</div><div><h3>{n}</h3><p>{sum(1 for x in V if x['cat'] == k)} vendors</p></div></a>'''
                    for (k, n, _), v in ((c, next(x for x in V if x['cat'] == c[0])) for c in CATS))
    stories_html = ''.join(f'''<article class="story"><blockquote>“{E(q)}”</blockquote><div class="story-meta"><div><strong>{E(n)}</strong><span>{E(meta)}</span></div></div></article>''' for n, meta, q in STORIES)
    faq_html = ''.join(f'''<details><summary>{E(q)}</summary><p>{E(a)}</p></details>''' for q, a in FAQS)
    body = f'''
<section class="hero">
<div class="wrap hero-grid">
<div class="hero-text">
<span class="hero-eyebrow">Coimbatore · Chennai · Bengaluru · Hyderabad</span>
<h1>Drive home a good car. Throw a great party.</h1>
<p>Browse inspected second-hand cars with transparent histories, and book caterers, decorators, bakers, photographers and musicians — all from one place.</p>
<div class="hero-cta"><a class="btn" href="cars.html">Browse used cars</a><a class="btn ghost" href="events.html">Plan an event</a></div>
<div class="hero-metrics">
<div><b>{len(avail)} cars ready</b><span>140-point inspected</span></div>
<div><b>{len(V)} vendors</b><span>{len(V) * 3} fixed packages</span></div>
<div><b>0 hidden fees</b><span>RC transfer included</span></div>
</div>
</div>
<div class="hero-stage">
{hero_scene()}
<div class="hero-float">
<span class="hero-pill">6-month engine &amp; gearbox warranty</span>
<span class="hero-pill">Combined event quotes in 48 hrs</span>
</div>
</div>
</div>
</section>

<section class="wrap finder-wrap">
<div class="finder" id="quick-finder">
<div class="finder-tabs" role="tablist" aria-label="Quick finder">
<button type="button" class="finder-tab active" role="tab" aria-selected="true" data-finder-tab="cars">Find a used car</button>
<button type="button" class="finder-tab" role="tab" aria-selected="false" data-finder-tab="events">Plan an event</button>
</div>
<div data-finder-panel="cars">
<form id="qf-cars-form" class="finder-row">
<div class="field"><label for="qf-q">Search make, model or city</label><input id="qf-q" name="q" type="text" placeholder="e.g. Creta, Swift, Bengaluru, sunroof"></div>
<div class="field"><label for="qf-type">Body type</label><select id="qf-type" name="type"><option value="all">All body types</option>{''.join(f'<option value="{k}">{n}</option>' for k, n in TYPES)}</select></div>
<div class="field"><label for="qf-max">Max budget</label><select id="qf-max" name="max"><option value="0">Any budget</option><option value="700000">Under ₹7 lakh</option><option value="1000000">Under ₹10 lakh</option><option value="1500000">Under ₹15 lakh</option></select></div>
<button class="btn" type="submit">Search cars</button>
</form>
</div>
<div data-finder-panel="events" hidden>
<form id="qf-events-form" class="finder-row ev">
<div class="field"><label for="qf-occ">Occasion</label><select id="qf-occ" name="occ">{''.join(f'<option>{t}</option>' for t, _, _, _ in OCCASIONS)}<option>Other</option></select></div>
<div class="field"><label for="qf-guests">Estimated guests</label><input id="qf-guests" name="guests" type="number" min="20" max="2000" value="200"></div>
<button class="btn gold" type="submit">Estimate &amp; plan</button>
</form>
</div>
</div>
<div class="trust-strip">
<div class="trust-item"><span class="trust-icon">140</span><div><strong>140-point check</strong><span>Engine, paint, tyres &amp; electronics scored</span></div></div>
<div class="trust-item"><span class="trust-icon">6m</span><div><strong>6-month warranty</strong><span>Engine &amp; gearbox cover on every car</span></div></div>
<div class="trust-item"><span class="trust-icon">7d</span><div><strong>7-day return</strong><span>Up to 500 km peace-of-mind window</span></div></div>
<div class="trust-item"><span class="trust-icon">48h</span><div><strong>Combined quotes</strong><span>One event plan across all {len(V)} vendors</span></div></div>
</div>
</section>

<section class="wrap band">
<div class="duo">
<a class="door cars" href="cars.html"><h2>Used cars</h2><p>Every car is checked on 140 points, comes with its service history and is priced up front. Book a test drive online.</p>
<div class="stats"><div><b>{len(avail)}</b>available now</div><div><b>{len(CARS)}</b>cars listed</div><div><b>{len(TYPES)}</b>body types</div></div><span class="go">See all cars →</span></a>
<a class="door events" href="events.html"><h2>Event services</h2><p>Compare packages from caterers, decorators, cake studios, photographers and musicians, then send one enquiry.</p>
<div class="stats"><div><b>{len(V)}</b>vendors</div><div><b>{len(CATS)}</b>service types</div><div><b>{len(V) * 3}</b>packages</div></div><span class="go">Explore services →</span></a>
</div>
</section>

<section class="wrap band" style="padding-top:0">
<div class="sec-head"><div><h2>Available now</h2><p>A few of the cars on our forecourt this week. Save or compare up to three side by side.</p></div><a href="cars.html">All {len(CARS)} cars →</a></div>
<div class="grid">{''.join(car_card(c) for c in avail[:3])}</div>
</section>

<section class="wrap band" style="padding-top:0">
<div class="sec-head"><div><h2>Services for your event</h2><p>Pick what you need — one service or the whole celebration.</p></div><a href="events.html">All vendors →</a></div>
<div class="cat-tiles">{tiles}</div>
</section>

<section class="band" style="background:var(--panel)"><div class="wrap">
<h2 style="margin-bottom:28px">Buying a car with us</h2>
<ol class="steps">
<li><h3>Choose online</h3><p>Filter by body type, budget or city and check inspection scores and service records.</p></li>
<li><h3>Test drive</h3><p>Book a slot at the hub or ask for a drive from your home within city limits.</p></li>
<li><h3>Finance &amp; paperwork</h3><p>We arrange the loan if you need one and handle the RC transfer and insurance.</p></li>
<li><h3>Drive away</h3><p>Every car comes with a 6-month engine and gearbox warranty and a 7-day return window.</p></li>
</ol></div></section>

<section class="wrap band" id="sell">
<div class="sell-grid">
<div>
<h2>Selling or exchanging your car?</h2>
<p class="lead" style="margin-top:12px">Get an instant ballpark valuation in seconds, then book a physical inspection at our Coimbatore hub or at your doorstep.</p>
<ul class="ticks" style="columns:1;margin-top:16px">
<li>Same-day bank transfer once documents are verified</li>
<li>Free RC transfer &amp; loan foreclosure assistance</li>
<li>Upgrade bonus when trading in for a Ragavendra car</li>
</ul>
</div>
<div class="sell-box" id="sell-estimator">
<h3>Instant valuation estimator</h3>
<div class="row2">
<div class="field"><label for="se-type">Body type</label><select id="se-type"><option value="hatchback">Hatchback</option><option value="sedan">Sedan</option><option value="suv" selected>SUV / Compact SUV</option><option value="muv">MUV / 7-seater</option></select></div>
<div class="field"><label for="se-year">Model year</label><select id="se-year">{''.join(f'<option value="{y}"{" selected" if y == 2021 else ""}>{y}</option>' for y in range(2025, 2014, -1))}</select></div>
</div>
<div class="row2">
<div class="field"><label for="se-km">Kilometres driven</label><select id="se-km"><option value="20000">Under 25,000 km</option><option value="40000" selected>25,000 – 50,000 km</option><option value="70000">50,000 – 80,000 km</option><option value="95000">80,000+ km</option></select></div>
<div class="field"><label for="se-fuel">Fuel</label><select id="se-fuel"><option value="Petrol">Petrol</option><option value="Diesel">Diesel</option></select></div>
</div>
<div class="field"><label for="se-cond">Condition</label><select id="se-cond"><option value="excellent">Excellent — full service history, no dents</option><option value="good" selected>Good — minor wear, clean mechanically</option><option value="fair">Fair — needs tyres or cosmetic touch-up</option></select></div>
<div class="sell-out"><div><span class="small">Indicative valuation</span><strong id="se-range">₹8,50,000 – ₹9,20,000</strong></div><button type="button" id="se-apply" class="btn sm">Request exact quote →</button></div>
</div>
</div>
</section>

<section class="band" style="background:var(--panel)"><div class="wrap">
<div class="sec-head"><div><h2>Stories from recent buyers &amp; hosts</h2><p>Sample feedback showing how Ragavendra pairs cars and celebrations.</p></div></div>
<div class="stories">{stories_html}</div>
</div></section>

<section class="wrap band">
<div class="sec-head"><div><h2>Common questions</h2><p>Everything you need to know about inspections, warranties and event deposits.</p></div></div>
<div class="faq-list">{faq_html}</div>
</section>

<section class="wrap band" id="contact" style="padding-top:0">
<div class="contact-grid">
<div><h2>Visit or get in touch</h2><p class="lead" style="margin-top:12px">Come and see the cars at our Coimbatore hub, or tell us about your event and we’ll put you in touch with the right vendors.</p>
<address>
<div><b>Showroom</b>142 Avinashi Road, Peelamedu, Coimbatore 641004</div>
<div><b>Phone</b>+91 98400 12345 (cars) · +91 98400 67890 (events)</div>
<div><b>Email</b>hello@ragavendra.example</div>
<div><b>Hours</b>Monday to Saturday, 9:30 am – 7:30 pm. Sunday by appointment.</div>
</address></div>
<form data-ok="{DEMO_NOTE}" class="pricebox">
<h3>Send us a message</h3>
<div class="hide-on-sent" style="display:grid;gap:12px">
<div class="row2"><div class="field"><label for="c-name">Your name</label><input id="c-name" name="name" type="text" autocomplete="name" required></div>
<div class="field"><label for="c-phone">Phone</label><input id="c-phone" name="phone" type="tel" autocomplete="tel" required></div></div>
<div class="field"><label for="c-topic">I’m interested in</label><select id="c-topic" name="topic"><option>Buying a used car</option><option>Selling my car</option><option>Booking event services</option><option>Something else</option></select></div>
<div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="msg"></textarea></div>
<button class="btn" type="submit">Send message</button></div>
<p class="ok" role="status"></p>
</form>
</div>
</section>
<div id="compare-tray" class="compare-tray" hidden>
<div id="compare-tray-items" class="compare-tray-items"></div>
<div class="compare-tray-actions"><button type="button" id="compare-clear" class="btn ghost sm">Clear</button><button type="button" id="compare-go" class="btn sm">Compare</button></div>
</div>
<div id="compare-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="compare-modal-title" hidden>
<div class="modal-dialog"><div class="modal-head"><h2 id="compare-modal-title" style="font-size:22px">Side-by-side car comparison</h2><button type="button" id="compare-close" class="icon-btn" aria-label="Close comparison">&times;</button></div><div id="compare-body" class="modal-body"></div></div>
</div>'''
    page('index.html', 'Ragavendra — Used cars & events', body, 'home', extra=json_script('af-cars-data', cars_payload()))

# ------------------------------------------------------------------ cars listing
def build_cars():
    radios = '<input class="vh" type="radio" name="t" id="t-all" checked aria-label="All body types">' + ''.join(f'<input class="vh" type="radio" name="t" id="t-{k}" aria-label="{n}">' for k, n in TYPES)
    pills = '<label for="t-all">All</label>' + ''.join(f'<label for="t-{k}">{n}</label>' for k, n in TYPES)
    cities = sorted({c['city'] for c in CARS})
    city_opts = '<option value="all">All cities</option>' + ''.join(f'<option value="{E(ct)}">{E(ct)}</option>' for ct in cities)
    body = f'''
<section class="phead cars"><div class="wrap"><h1>Second-hand cars for sale</h1>
<p>{sum(c['status'] == 'available' for c in CARS)} of {len(CARS)} cars are available to test drive today. Filter by budget, fuel or city, and compare up to three side by side.</p></div></section>
<section class="wrap listing">
{radios}<input class="vh" type="checkbox" id="avail" aria-label="Show available cars only">
<div class="toolbar">
<div class="toolbar-top">
<div class="field search-box"><label class="vh" for="car-search">Search cars</label>{SEARCH_ICO}<input id="car-search" type="text" placeholder="Search make, model, city, sunroof, ADAS…"></div>
<div class="field"><label class="vh" for="f-fuel">Fuel</label><select id="f-fuel" aria-label="Fuel type"><option value="all">All fuels</option><option value="Petrol">Petrol</option><option value="Diesel">Diesel</option></select></div>
<div class="field"><label class="vh" for="f-gear">Transmission</label><select id="f-gear" aria-label="Transmission"><option value="all">All gearboxes</option><option value="Manual">Manual</option><option value="Automatic">Automatic / CVT / IVT</option></select></div>
<div class="field"><label class="vh" for="f-city">City</label><select id="f-city" aria-label="City">{city_opts}</select></div>
<div class="field"><label class="vh" for="f-budget">Budget</label><select id="f-budget" aria-label="Max budget"><option value="0">Any budget</option><option value="700000">Under ₹7 lakh</option><option value="1000000">Under ₹10 lakh</option><option value="1500000">Under ₹15 lakh</option><option value="2200000">Under ₹22 lakh</option></select></div>
</div>
</div>
<div class="filters">
<div class="pills" role="group" aria-label="Body type">{pills}</div>
<div class="filters-right">
<label class="switch" for="avail">Available only</label>
<select id="f-sort" aria-label="Sort cars" style="width:auto;min-height:42px">
<option value="default">Sort: Featured</option>
<option value="price-asc">Price: Low to High</option>
<option value="price-desc">Price: High to Low</option>
<option value="km-asc">Lowest kilometres</option>
<option value="year-desc">Newest year</option>
<option value="score-desc">Highest inspection score</option>
</select>
<button type="button" id="cars-reset" class="btn soft sm" hidden>Reset filters</button>
</div>
</div>
<div class="results">
<div class="grid">{''.join(car_card(c) for c in CARS)}</div>
<div id="cars-empty" class="empty-state" hidden>
<h3>No cars match those filters</h3>
<p class="small">Try widening your budget or clearing one of the filters.</p>
<button type="button" id="cars-empty-reset" class="btn sm">Reset all filters</button>
</div>
<p class="count"><span>Showing <b id="cars-count">{len(CARS)}</b> of {len(CARS)} cars</span><span>EMI shown for 20% down payment, 9.5% interest, 5 years</span></p>
</div>
</section>
<div id="compare-tray" class="compare-tray" hidden>
<div id="compare-tray-items" class="compare-tray-items"></div>
<div class="compare-tray-actions"><button type="button" id="compare-clear" class="btn ghost sm">Clear</button><button type="button" id="compare-go" class="btn sm">Compare</button></div>
</div>
<div id="compare-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="compare-modal-title" hidden>
<div class="modal-dialog"><div class="modal-head"><h2 id="compare-modal-title" style="font-size:22px">Side-by-side car comparison</h2><button type="button" id="compare-close" class="icon-btn" aria-label="Close comparison">&times;</button></div><div id="compare-body" class="modal-body"></div></div>
</div>'''
    page('cars.html', 'Used cars for sale — Ragavendra', body, 'cars', extra=json_script('af-cars-data', cars_payload()))

# ------------------------------------------------------------------ car detail
def build_car(c):
    uid = c['slug'][:10].replace('-', '')
    e = emi(c['price'])
    overall = round(sum(c['scores']) / len(c['scores']) / 10, 1)
    t_str = title(c)
    keyf = [('Year', c['year']), ('Kilometres', inr(c['km'], False) + ' km'), ('Fuel', c['fuel']), ('Transmission', c['gear']),
            ('Owner', c['owner'] + ' owner'), ('Registration', c['reg']), ('Colour', c['cname']), ('Location', c['city'])]
    specs = [('Engine', c['engine']), ('Max power', c['power']), ('Max torque', c['torque']), ('Mileage', c['mileage']), ('Seats', c['seats']), ('Boot space', c['boot']),
             ('Body type', TNAME[c['type']]), ('Insurance', c['ins'])]
    half = (len(specs) + 1) // 2
    tbl = lambda rows: '<table><tbody>' + ''.join(f'<tr><th scope="row">{a}</th><td>{E(b)}</td></tr>' for a, b in rows) + '</tbody></table>'
    bars = ''.join(f'<div class="bar"><span style="text-align:left;font-weight:500">{n}</span><div class="track"><i class="{"mid" if s < 85 else ""}" style="width:{s}%"></i></div><span>{s}%</span></div>' for n, s in zip(INSPECT, c['scores']))
    sim = [x for x in CARS if x['type'] == c['type'] and x is not c] + [x for x in CARS if x['type'] != c['type'] and x['status'] == 'available']
    sim = sim[:3]
    st = c['status']
    if st == 'available':
        notice = ''
        ftitle, btn, okmsg = 'Book a test drive', 'Request test drive', DEMO_NOTE
    elif st == 'reserved':
        notice = '<p class="notice">A buyer has placed a refundable hold on this car. Join the waitlist and we’ll call you first if it becomes available.</p>'
        ftitle, btn, okmsg = 'Join the waitlist', 'Join waitlist', DEMO_NOTE
    else:
        notice = '<p class="notice sold">This car has been sold. Leave your details and we’ll tell you when a similar one arrives.</p>'
        ftitle, btn, okmsg = 'Get notified', 'Notify me', DEMO_NOTE
    date_fields = '' if st == 'sold' else f'''<div class="row2"><div class="field"><label for="d-date">Preferred date</label><input id="d-date" name="date" type="date" required></div>
<div class="field"><label for="d-slot">Time</label><select id="d-slot" name="slot"><option>Morning (10 am – 1 pm)</option><option>Afternoon (1 pm – 4 pm)</option><option>Evening (4 pm – 7 pm)</option></select></div></div>
<div class="field"><label for="d-where">Where</label><select id="d-where" name="where"><option>At the Ragavendra hub, {E(c['city'])}</option><option>At my home (within city limits)</option></select></div>'''
    swatch = f'<span class="swatch-dot" style="background:{c["colour"]}"></span>'
    kf_html = ''.join(
        f'<div><dt>{a}</dt><dd>{swatch if a == "Colour" else ""}{E(b)}</dd></div>'
        for a, b in keyf
    )
    body = f'''
<div class="wrap crumbs"><a href="../index.html">Home</a><span>/</span><a href="../cars.html">Used cars</a><span>/</span>{E(t_str)}</div>
<section class="wrap detail">
<div>
<div class="title">
<div class="title-top">
<span class="tag {st}" style="background:var(--panel)">{SNAME[st]}</span>
<div class="detail-actions">
<button type="button" class="chip-btn" data-save-kind="car" data-save-slug="{c['slug']}" data-save-title="{E(t_str)}" data-save-sub="{E(c['city'])} · {inr(c['km'], False)} km" data-save-price="{inr(c['price'])}" data-save-href="cars/{c['slug']}.html" data-save-colour="{c['colour']}" aria-pressed="false">{HEART_ICO}<span class="save-label">Save</span></button>
<button type="button" class="chip-btn" data-cmp-slug="{c['slug']}" aria-pressed="false">{CMP_ICO}<span class="cmp-label">Compare</span></button>
<button type="button" class="chip-btn" data-share-title="{E(t_str)}">{SHARE_ICO}<span>Share</span></button>
</div>
</div>
<h1>{E(t_str)} {E(c['variant'])}</h1>
<ul class="chips"><li>{inr(c['km'], False)} km</li><li>{c['fuel']}</li><li>{E(c['gear'])}</li><li>{c['owner']} owner</li><li>{E(c['city'])}</li></ul></div>
<div class="gallery" tabindex="0" aria-label="Car photo views, use left and right arrow keys to switch">
<input class="vh" type="radio" name="g" id="g-side" checked aria-label="Side view"><input class="vh" type="radio" name="g" id="g-front" aria-label="Front view"><input class="vh" type="radio" name="g" id="g-cabin" aria-label="Cabin view">
<div class="views"><div class="v v-side">{car_side(c['colour'], c['type'], 'd' + uid, t_str + ', side view')}</div><div class="v v-front">{car_front(c['colour'], c['type'], 'f' + uid, t_str + ', front view')}</div><div class="v cab v-cabin">{cabin(c['colour'], 'k' + uid, t_str + ', cabin view')}</div></div>
<div class="thumbs"><label for="g-side">Side</label><label for="g-front">Front</label><label for="g-cabin">Cabin</label></div>
</div>
<dl class="keyfacts">{kf_html}</dl>

<div class="block"><h2>About this car</h2><p class="lead" style="color:var(--ink)">{E(c['desc'])}</p></div>
<div class="block"><h2>Features</h2><ul class="ticks">{''.join(f'<li>{E(f)}</li>' for f in c['feats'])}</ul></div>
<div class="block"><h2>Specifications</h2><div class="specs">{tbl(specs[:half])}{tbl(specs[half:])}</div></div>
<div class="block"><h2>Inspection report</h2>
<div class="score"><b>{overall}/10</b><p>Overall condition from our 140-point check, done at the {E(c['city'])} hub. Scores under 85% mean normal wear worth knowing about, not a fault.</p></div>
<div class="bars">{bars}</div></div>
<div class="block"><h2>Service history</h2><ol class="timeline">{''.join(f'<li><b>{d}</b><span>{E(t)}</span></li>' for d, t in c['service'])}</ol></div>
<div class="block"><h2>Documents</h2><ul class="ticks"><li>Original RC ({c['reg']} registration)</li><li>Insurance: {E(c['ins'])}</li><li>Valid pollution certificate</li><li>Service records and both keys</li><li>No loan pending (NOC verified)</li><li>No accident claims on record</li></ul></div>
</div>

<aside class="aside">
<div class="pricebox">
<span class="small">Fixed price, includes RC transfer</span>
<div class="big">{inr(c['price'])}</div>
<p class="emi">EMI from <b id="emi-headline">{inr(e)}/month</b><br><span class="small" id="emi-headline-sub">With {inr(c['price'] * .2)} down, 9.5% interest, 60 months</span></p>
<details class="emi-calc" id="emi-calc" data-price="{c['price']}">
<summary><span>Customise EMI</span><b id="emi-monthly">{inr(e)}/mo</b></summary>
<div class="emi-calc-body">
<div class="emi-row"><label for="emi-down"><span>Down payment</span><span id="emi-down-val">20% ({inr(c['price'] * .2)})</span></label><input id="emi-down" type="range" min="10" max="50" step="5" value="20"></div>
<div class="emi-row"><label><span>Tenure</span></label><div class="tenure-pills"><button type="button" data-tenure="24">24m</button><button type="button" data-tenure="36">36m</button><button type="button" data-tenure="48">48m</button><button type="button" class="active" data-tenure="60">60m</button><button type="button" data-tenure="72">72m</button></div></div>
<div class="emi-row"><label for="emi-rate"><span>Interest rate</span><span id="emi-rate-val">9.5% p.a.</span></label><input id="emi-rate" type="range" min="8" max="13.5" step="0.25" value="9.5"></div>
<div class="emi-split" aria-hidden="true"><div id="emi-bar-p" class="p" style="width:78%"></div><div id="emi-bar-i" class="i" style="width:22%"></div></div>
<div class="emi-nums"><div><span>Loan</span><b id="emi-principal">{inr(c['price'] * .8)}</b></div><div><span>Interest</span><b id="emi-interest">—</b></div><div><span>Total</span><b id="emi-total">—</b></div></div>
</div>
</details>
<details class="breakdown">
<summary>What’s included in {inr(c['price'])}</summary>
<ul>
<li><span>Vehicle price</span><span>{inr(c['price'])}</span></li>
<li><span>RC transfer &amp; RTO paperwork</span><strong>Included</strong></li>
<li><span>140-point inspection &amp; detailing</span><strong>Included</strong></li>
<li><span>6-month engine &amp; gearbox warranty</span><strong>Included</strong></li>
</ul>
</details>
{notice}
<form data-ok="{E(okmsg)}">
<h3>{ftitle}</h3>
<div class="hide-on-sent" style="display:grid;gap:12px">
<div class="field"><label for="d-name">Your name</label><input id="d-name" name="name" type="text" autocomplete="name" required></div>
<div class="field"><label for="d-phone">Phone</label><input id="d-phone" name="phone" type="tel" autocomplete="tel" required></div>
{date_fields}
<button class="btn block" type="submit">{btn}</button></div>
<p class="ok" role="status"></p>
</form>
</div>
<div class="seller"><h3>Ragavendra {E(c['city'])} hub</h3><span>Sold and serviced by Ragavendra</span><span>6-month engine &amp; gearbox warranty</span><span>7-day, 500 km return window</span><span>Call +91 98400 12345</span></div>
</aside>
</section>
<section class="band" style="background:var(--panel)"><div class="wrap">
<div class="sec-head"><h2>Similar cars</h2><a href="../cars.html">See all cars →</a></div>
<div class="grid">{''.join(car_card(x, '../') for x in sim)}</div></div></section>
<div id="compare-tray" class="compare-tray" hidden>
<div id="compare-tray-items" class="compare-tray-items"></div>
<div class="compare-tray-actions"><button type="button" id="compare-clear" class="btn ghost sm">Clear</button><button type="button" id="compare-go" class="btn sm">Compare</button></div>
</div>
<div id="compare-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="compare-modal-title" hidden>
<div class="modal-dialog"><div class="modal-head"><h2 id="compare-modal-title" style="font-size:22px">Side-by-side car comparison</h2><button type="button" id="compare-close" class="icon-btn" aria-label="Close comparison">&times;</button></div><div id="compare-body" class="modal-body"></div></div>
</div>'''
    page(f"cars/{c['slug']}.html", f"{t_str} {c['variant']} — Ragavendra", body, 'cars', desc=c['desc'], extra=json_script('af-cars-data', cars_payload()))

# ------------------------------------------------------------------ events
def lights_svg():
    pts = []
    for i in range(41):
        t = i / 40; x = t * 1200; y = 10 + 40 * 4 * t * (1 - t)
        pts.append(f'<circle cx="{x:.0f}" cy="{y + 8:.0f}" r="11" fill="#ffd27a" opacity=".18"/><circle cx="{x:.0f}" cy="{y + 8:.0f}" r="4.5" fill="#ffe3a3"/>')
    return f'<svg class="lights" viewBox="0 0 1200 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0,10 Q600,90 1200,10" stroke="#160818" stroke-width="2" fill="none"/>{"".join(pts)}</svg>'


def build_events():
    catnav = ''.join(f'<a href="#{k}">{n}</a>' for k, n, _ in CATS) + '<a href="#event-estimator">Budget estimator</a><a href="#plan">Plan my event</a>'
    occ = ''.join(
        f'<div class="occ"><h3>{t}</h3><p>{d}</p><ul class="chips">{"".join(f"<li>{x}</li>" for x in s)}</ul>'
        f'<button type="button" class="btn soft sm" data-occ-load="{E(t)}" data-occ-cats="{E(",".join(s))}" data-occ-guests="{g}">Load into planner →</button></div>'
        for t, d, s, g in OCCASIONS
    )
    cities = sorted({a.strip() for v in V for a in v['areas'].split(',')})
    city_opts = '<option value="all">All service areas</option>' + ''.join(f'<option value="{E(ct)}">{E(ct)}</option>' for ct in cities)
    secs = ''.join(f'''<section class="cat band" id="{k}"><div class="wrap">
<div class="sec-head"><div><h2>{n}</h2><p>{d}</p></div></div>
<div class="grid">{''.join(vendor_card(v) for v in V if v['cat'] == k)}</div></div></section>''' for k, n, d in CATS)
    checks = ''.join(f'<label><input type="checkbox" name="svc" value="{n}">{n}</label>' for _, n, _ in CATS)

    est_selects = []
    for k, n, _ in CATS:
        opts = ['<option value="">Not needed</option>']
        for v in V:
            if v['cat'] != k:
                continue
            for idx, (pname, pprice, punit, _) in enumerate(v['pk']):
                sel_attr = ' selected' if idx == 0 and v == next(x for x in V if x['cat'] == k) and k in ('catering', 'decoration') else ''
                opts.append(f'<option value="{v["slug"]}::{idx}"{sel_attr}>{E(v["name"])} — {E(pname)} ({inr(pprice)} {punit})</option>')
        est_selects.append(f'<div class="field"><label for="est-{k}">{E(n)}</label><select id="est-{k}" class="est-cat-select" data-cat-name="{E(n)}">{"".join(opts)}</select></div>')

    body = f'''
<section class="phead events">{lights_svg()}<div class="wrap"><h1>Event services</h1>
<p>Caterers, decorators, cake studios, photographers and musicians we have worked with — compare their packages, estimate your total budget and send one enquiry.</p>
<nav class="catnav scroll" aria-label="Service types">{catnav}</nav></div></section>

<section class="wrap band" style="padding-bottom:10px">
<div class="toolbar-top" style="grid-template-columns:1.5fr 1fr auto">
<div class="field search-box"><label class="vh" for="v-search">Search vendors</label>{SEARCH_ICO}<input id="v-search" type="text" placeholder="Search caterers, biryani, mandap, DJ, cake flavours…"></div>
<div class="field"><label class="vh" for="v-city">City or region</label><select id="v-city" aria-label="Service area">{city_opts}</select></div>
<button type="button" id="v-reset" class="btn soft sm" hidden>Reset</button>
</div>
</section>

<section class="wrap band" style="padding-top:20px"><h2 style="margin-bottom:20px">Plan by occasion</h2><div class="occasions">{occ}</div></section>
{secs}
<div class="wrap band" id="vendors-empty" hidden><div class="empty-state"><h3>No vendors match your search</h3><p class="small">Try clearing the search text or choosing "All service areas".</p></div></div>

<section class="estimator band" id="event-estimator">
<div class="wrap">
<div class="sec-head"><div><h2>Estimate your event budget</h2><p>Mix and match vendor packages to get an instant ballpark total, then apply it to your enquiry.</p></div></div>
<div class="est-grid">
<div class="est-controls">
<div class="field">
<label for="est-guests-num">Guest count</label>
<div class="est-guests-row">
<input id="est-guests" type="range" min="20" max="1500" step="10" value="200" aria-label="Guest count slider">
<input id="est-guests-num" type="number" min="10" max="2000" value="200">
</div>
</div>
{''.join(est_selects)}
</div>
<div class="est-summary">
<h3>Estimated breakdown</h3>
<div id="est-lines" class="est-lines"></div>
<div class="est-total-box">
<div class="est-total-row"><span>Estimated total</span><strong id="est-total">₹0</strong></div>
<div class="est-total-row small"><span>30% booking advance</span><b id="est-advance">₹0</b></div>
</div>
<button type="button" id="est-apply" class="btn gold block">Apply estimate to enquiry form →</button>
<p class="small" style="margin:0">Includes GST. Per-kg cakes scale automatically (~1 kg per 25 guests).</p>
</div>
</div>
</div>
</section>

<section class="plan band" id="plan"><div class="wrap plan-grid">
<div><h2>Plan my event</h2><p style="margin-top:12px;font-size:17px">Tell us the date, the guest count and what you need. We’ll check availability with the vendors and send you a combined quote.</p>
<ol class="steps gold" style="grid-template-columns:minmax(0,1fr);gap:14px;margin-top:28px">
<li style="border-color:#f2a93b"><h3>Send one enquiry</h3><p style="color:#ecd4e2">Pick the services and share your budget.</p></li>
<li style="border-color:#f2a93b"><h3>Get a combined quote</h3><p style="color:#ecd4e2">Within 48 hours, with each vendor’s package.</p></li>
<li style="border-color:#f2a93b"><h3>Confirm with 30% advance</h3><p style="color:#ecd4e2">Balance is due two days before the event.</p></li></ol></div>
<form data-ok="{DEMO_NOTE}">
<div class="hide-on-sent" style="display:grid;gap:12px">
<div class="row2"><div class="field"><label for="p-name">Your name</label><input id="p-name" name="name" type="text" autocomplete="name" required></div>
<div class="field"><label for="p-phone">Phone</label><input id="p-phone" name="phone" type="tel" autocomplete="tel" required></div></div>
<div class="row2"><div class="field"><label for="p-occ">Occasion</label><select id="p-occ" name="occasion">{''.join(f'<option>{t}</option>' for t, _, _, _ in OCCASIONS)}<option>Other</option></select></div>
<div class="field"><label for="p-date">Event date</label><input id="p-date" name="date" type="date" required></div></div>
<div class="row2"><div class="field"><label for="p-guests">Number of guests</label><input id="p-guests" name="guests" type="number" min="1" inputmode="numeric" required></div>
<div class="field"><label for="p-city">City</label><input id="p-city" name="city" type="text" autocomplete="address-level2"></div></div>
<fieldset><legend>Services needed</legend><div class="checks">{checks}</div></fieldset>
<div class="field"><label for="p-notes">Anything else?</label><textarea id="p-notes" name="notes" placeholder="Budget, venue, theme or food preferences"></textarea></div>
<button class="btn gold" type="submit">Send enquiry</button></div>
<p class="ok" role="status"></p>
</form></div></section>'''
    page('events.html', 'Event services — Ragavendra', body, 'events', extra=json_script('af-vendors-data', vendors_payload()))


def build_vendor(v):
    uid = v['slug'][:10].replace('-', '')
    others = [x for x in V if x['cat'] == v['cat'] and x is not v]
    if len(others) < 2:
        others += [x for x in V if x['cat'] != v['cat']][:2 - len(others)]
    pk = ''.join(f'''<div class="pkg"><h3>{E(n)}</h3><div class="amt">{inr(a)} <small>{u}</small></div><ul class="ticks">{''.join(f'<li>{E(i)}</li>' for i in it)}</ul>
<a class="btn {"gold" if j == 1 else "ghost"} sm" href="#enquire" data-choose-pkg="{j}">Choose {E(n)}</a></div>''' for j, (n, a, u, it) in enumerate(v['pk']))
    addon_checks = ''.join(f'<label><span><input type="checkbox" class="addon-chk" name="addon" value="{E(a)}" data-price="{E(b)}"> {E(a)}</span><span>{E(b)}</span></label>' for a, b in v['addons'])
    v_payload = dict(slug=v['slug'], name=v['name'], pk=v['pk'], addons=v['addons'], defaultGuests=150)
    body = f'''
<div class="wrap crumbs"><a href="../index.html">Home</a><span>/</span><a href="../events.html">Event services</a><span>/</span><a href="../events.html#{v['cat']}">{CNAME[v['cat']]}</a><span>/</span>{E(v['name'])}</div>
<section class="wrap vhead">
<div class="art">{illus(v['cat'], v['bg'], v['fg'], v['ac'], 'h' + uid, CNAME[v['cat']] + ' illustration for ' + v['name'])}</div>
<div class="vinfo">
<div class="title-top">
<span class="tag" style="background:var(--panel);color:var(--gold-ink)">{CNAME[v['cat']]}</span>
<div class="detail-actions">
<button type="button" class="chip-btn" data-save-kind="vendor" data-save-slug="{v['slug']}" data-save-title="{E(v['name'])}" data-save-sub="{E(CNAME[v['cat']])}" data-save-price="{inr(v['start'])} {v['unit']}" data-save-href="events/{v['slug']}.html" data-save-colour="{v['ac']}" data-save-cat="{E(CNAME[v['cat']])}" aria-pressed="false">{HEART_ICO}<span class="save-label">Save</span></button>
<button type="button" class="chip-btn" data-share-title="{E(v['name'])}">{SHARE_ICO}<span>Share</span></button>
</div>
</div>
<h1>{E(v['name'])}</h1><p class="lead">{E(v['tag'])}</p>
<dl class="qf"><div><dt>Starting price</dt><dd>{inr(v['start'])} {v['unit']}</dd></div><div><dt>Event size</dt><dd>{E(v['guests'])}</dd></div>
<div><dt>Serves</dt><dd>{E(v['areas'])}</dd></div><div><dt>Book at least</dt><dd>{v['lead']} ahead</dd></div></dl>
<div class="hero-cta"><a class="btn gold" href="#packages">See packages</a><a class="btn ghost" href="#enquire">Send enquiry</a></div></div>
</section>
<section class="wrap vbody">
<div>
<div class="block" style="margin-top:20px"><h2>About</h2><p class="lead" style="color:var(--ink)">{E(v['about'])}</p></div>
<div class="block" id="packages"><h2>Packages</h2><div class="pkgs">{pk}</div><p class="small" style="margin-top:12px">Prices include GST. Click any package to pre-fill the quote calculator.</p></div>
<div class="block"><h2>{v['listh']}</h2><ul class="menu">{''.join(f'<li>{E(i)}</li>' for i in v['items'])}</ul></div>
<div class="block"><h2>Add-ons</h2><table><tbody>{''.join(f'<tr><th scope="row">{E(a)}</th><td class="num">{E(b)}</td></tr>' for a, b in v['addons'])}</tbody></table></div>
<div class="block"><h2>How booking works</h2><ol class="steps gold" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr))">
<li><h3>Enquire</h3><p>Send your date, guest count and package.</p></li><li><h3>Call &amp; quote</h3><p>The vendor calls within a day with a final quote.</p></li>
<li><h3>Advance</h3><p>Pay 30% to block the date.</p></li><li><h3>Event day</h3><p>Balance is due two days before.</p></li></ol></div>
</div>
<aside><form class="enquiry" id="enquire" data-ok="{DEMO_NOTE}">
<h2>Check availability</h2><p class="small" style="margin:0">{E(v['name'])} usually replies within a day.</p>
<div class="hide-on-sent" style="display:grid;gap:12px">
<div class="field"><label for="e-name">Your name</label><input id="e-name" name="name" type="text" autocomplete="name" required></div>
<div class="field"><label for="e-phone">Phone</label><input id="e-phone" name="phone" type="tel" autocomplete="tel" required></div>
<div class="row2"><div class="field"><label for="e-date">Event date</label><input id="e-date" name="date" type="date" required></div>
<div class="field"><label for="e-guests">Guests</label><input id="e-guests" name="guests" type="number" min="10" value="150" inputmode="numeric"></div></div>
<div class="field"><label for="e-pkg">Package</label><select id="e-pkg" name="package">{''.join(f'<option>{E(n)} — {inr(a)} {u}</option>' for n, a, u, _ in v['pk'])}<option>Not sure yet</option></select></div>
<div class="vendor-quote" id="vendor-quote">
<div class="vendor-quote-total"><span>Estimated quote</span><strong id="vq-total">—</strong></div>
<span class="small" id="vq-note">Select a package to preview an estimate</span>
<span class="small">30% booking advance: <b id="vq-advance">—</b></span>
<div class="addon-list">{addon_checks}</div>
</div>
<div class="field"><label for="e-notes">Notes</label><textarea id="e-notes" name="notes" placeholder="Venue, timings, special requests"></textarea></div>
<button class="btn gold block" type="submit">Send enquiry</button></div>
<p class="ok" role="status"></p>
</form></aside>
</section>
<section class="band" style="background:var(--panel)"><div class="wrap">
<div class="sec-head"><h2>You might also like</h2><a href="../events.html">All event services →</a></div>
<div class="grid">{''.join(vendor_card(x, '../') for x in others[:3])}</div></div></section>'''
    page(f"events/{v['slug']}.html", f"{v['name']} — {CNAME[v['cat']]} — Ragavendra", body, 'events', desc=v['tag'], extra=json_script('af-vendor-data', v_payload))


build_home(); build_cars(); build_events()
for c in CARS: build_car(c)
for v in V: build_vendor(v)
print('cars', len(CARS), 'vendors', len(V))
