"""Generate camo-track.app per-game pages from the app's data files.

Writes the eleven /<game>-camo-tracker.html pages into this repo from
CamoTracker's MW4CamoTracker/Resources/*.json. Rerun after a season's data
lands (bump TODAY/UPDATED and the sitemap's lastmod), then push.
"""
import json, re, os, html, collections

# CamoTracker checked out beside this repo
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'CamoTracker', 'MW4CamoTracker', 'Resources', '')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')
APP = 'https://apps.apple.com/app/id6775247927'
PLAY = 'https://play.google.com/store/apps/details?id=app.camotrack.android'
TODAY = '2026-12-10'
UPDATED = 'December 2026'

def en(x):
    return x.get('en') if isinstance(x, dict) else x

def esc(s):
    return html.escape(s or '', quote=True)

games = json.load(open(R + 'games.json'))

MODE_NAMES = {'multiplayer': 'Multiplayer', 'zombies': 'Zombies', 'warzone': 'Warzone',
              'dmz': 'DMZ', 'campaign': 'Endgame', 'blackout': 'Blackout'}
MODE_CLASS = {'multiplayer': 'mp', 'warzone': 'wz', 'dmz': 'dmz'}

# Per game: slug, page title, meta description, the App Store line (from
# description.txt), and the old single-game app it replaces, if any.
META = {
 'mw4': dict(slug='mw4-camo-tracker', kw='MW4',
   title='MW4 Camo Tracker: Modern Warfare 4 Camos, Mastery & DMZ | Camo Track',
   desc='Track every Modern Warfare 4 camo in Multiplayer, Warzone and DMZ: Gold, Platinum, Harmonic Break, Divergence, the Mastery camos, Pyroclast and the Hajin DMZ map. Free on iPhone, iPad and Android.',
   line='Gold to Divergence, every Mastery camo, Deepfield and the Pyroclast prestige camos'),
 'bo7': dict(slug='bo7-camo-tracker', kw='BO7',
   title='BO7 Camo Tracker: Black Ops 7 Camos, Mastery & Prestige | Camo Track',
   desc='Track every Black Ops 7 camo in Multiplayer, Zombies, Warzone and Endgame: Shattered Gold to Singularity, Infestation, Apocalypse, Genesis, Cold Snap and Nexus Horizon. Free on iPhone, iPad and Android.',
   line='Shattered Gold to Singularity, plus Cold Snap and Nexus Horizon'),
 'bo6': dict(slug='bo6-camo-tracker', kw='BO6',
   title='BO6 Camo Tracker: Black Ops 6 Camos to Dark Matter | Camo Track',
   desc='Track every Black Ops 6 camo in Multiplayer, Zombies and Warzone: Gold to Dark Matter, Mystic Gold to Nebula and Gold Tiger to Abyss. Free on iPhone, iPad and Android.',
   line='Gold to Dark Matter'),
 'mw3': dict(slug='mw3-camo-tracker', kw='MW3',
   title='MW3 Camo Tracker: Modern Warfare III Camos to Interstellar | Camo Track',
   desc='Track every Modern Warfare III camo in Multiplayer and Zombies: Gilded to Interstellar, Golden Enigma to Borealis, mastery badges and the weapon XP camos. Free on iPhone, iPad and Android.',
   line='Gilded to Interstellar and Golden Enigma to Borealis'),
 'mw2': dict(slug='mw2-camo-tracker', kw='MW2',
   title='MW2 Camo Tracker: Modern Warfare II Camos to Orion | Camo Track',
   desc='Track every Modern Warfare II camo: Gold to Orion in Multiplayer and Golden Ivory to Bioluminescent in Zombies, with the mastery badges. Free on iPhone, iPad and Android.',
   line='Gold to Orion and Golden Ivory to Bioluminescent'),
 'vanguard': dict(slug='vanguard-camo-tracker', kw='Vanguard',
   title='Vanguard Camo Tracker: Gold to Atomic & Dark Aether | Camo Track',
   desc='Track every Call of Duty: Vanguard camo in Multiplayer and Zombies, from the first camo to Gold, Diamond, Atomic, Golden Viper, Plague Diamond and Dark Aether. Free on iPhone, iPad and Android.',
   line='Gold to Atomic and Golden Viper to Dark Aether'),
 'bocw': dict(slug='cold-war-camo-tracker', kw='Cold War',
   title='Cold War Camo Tracker: Gold to DM Ultra & Dark Aether | Camo Track',
   desc='Track every Black Ops Cold War camo in Multiplayer and Zombies: 35 camos per weapon, then Gold, Diamond, DM Ultra, Golden Viper, Plague Diamond and Dark Aether. Free on iPhone, iPad and Android.',
   line='Gold to DM Ultra and Golden Viper to Dark Aether'),
 'mw19': dict(slug='mw2019-camo-tracker', kw='MW 2019',
   title='MW 2019 Camo Tracker: Modern Warfare (2019) to Damascus | Camo Track',
   desc='Track every Modern Warfare (2019) camo challenge, all 100 per weapon, then Gold, Platinum and Damascus. Free on iPhone, iPad and Android.',
   line='Gold to Damascus'),
 'bo4': dict(slug='bo4-camo-tracker', kw='BO4',
   title='BO4 Camo Tracker: Black Ops 4 & Blackout Camos to Dark Matter | Camo Track',
   desc='Track every Black Ops 4 camo in Multiplayer, Zombies and Blackout: the camo challenges, then Gold, Diamond and Dark Matter. Free on iPhone, iPad and Android.',
   line='Gold to Dark Matter, with Blackout'),
 'bo3': dict(slug='bo3-camo-tracker', kw='BO3',
   title='BO3 Camo Tracker: Black Ops III Camos to Dark Matter | Camo Track',
   desc='Track every Black Ops III camo: the Multiplayer challenges, Gold, Diamond and Dark Matter, plus the Zombies camos. Free on iPhone, iPad and Android.',
   line='Gold to Dark Matter'),
 'bo2': dict(slug='bo2-camo-tracker', kw='BO2',
   title='BO2 Camo Tracker: Black Ops II Camos, Gold & Diamond | Camo Track',
   desc='Track every Black Ops II camo challenge, from DEVGRU to Skulls, then Gold and Diamond on every weapon. Free on iPhone, iPad and Android.',
   line='Gold and Diamond'),
}

# MW4's mode Mastery camos: image basename to name (en.lproj Localizable.strings)
MW4_MASTERY = {'mercurial_drift': 'Mercurial Drift', 'polyatomic_reforged': 'Polyatomic Reforged',
               'orion_reforged': 'Orion Reforged', 'parallax': 'Parallax',
               'damascus_reforged': 'Damascus Reforged', 'empyros': 'Empyros', 'chiral': 'Chiral',
               'ripple_tide': 'Ripple Tide', 'helio': 'Helio'}

NUM = re.compile(r'\d[\d,]*')

def num(s):
    return int(s.replace(',', ''))

def clean_req(text, weapon_names):
    t = text or ''
    for w in sorted(weapon_names, key=len, reverse=True):
        for pre in (' with the ', ' using the ', ' with ', ' using '):
            t = t.replace(pre + w, '')
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r' \.$', '.', t)
    if t and not t.endswith('.'):
        t += '.'
    return t

def camo_text(c, weapon_names):
    req = (c.get('requirement') or {}).get('description')
    if req:
        return clean_req(en(req), weapon_names)
    if c.get('unlockLevel'):
        return 'Unlocks at weapon level %d.' % c['unlockLevel']
    if c.get('section'):
        return 'No challenge: the first camo in its %s set.' % en(c['section'])
    return 'No challenge.'

def group_ladder(camos, weapon_names):
    """Consecutive camos whose challenge differs only in its numbers, as one line."""
    items = [(en(c['name']), camo_text(c, weapon_names)) for c in camos]
    groups = []
    for name, text in items:
        tmpl = NUM.sub('#', text)
        if groups and groups[-1]['tmpl'] == tmpl and text and '#' in tmpl:
            groups[-1]['names'].append(name); groups[-1]['texts'].append(text)
        else:
            groups.append(dict(tmpl=tmpl, names=[name], texts=[text]))
    lines = []
    for g in groups:
        if len(g['names']) == 1:
            lines.append((g['names'][0], g['texts'][0]))
            continue
        nums = [NUM.findall(t) for t in g['texts']]
        first, last = nums[0], nums[-1]
        counter = [0]
        def sub(m):
            i = counter[0]; counter[0] += 1
            a, b = first[i], last[i]
            return a if a == b else '%s to %s' % (a, b)
        text = NUM.sub(sub, g['texts'][0])
        label = '%s to %s (%d camos)' % (g['names'][0], g['names'][-1], len(g['names']))
        lines.append((label, text))
    return lines

def join_list(xs):
    xs = list(xs)
    if len(xs) <= 1:
        return ''.join(xs)
    return ', '.join(xs[:-1]) + ' and ' + xs[-1]

def plural_class(name, n):
    if n == 1 and name.endswith('s'):
        name = name[:-1]
    return '%d %s' % (n, name)

def load_game(g):
    gid = g['id']
    p = '' if gid == 'mw4' else gid + '_'
    w = json.load(open(R + ('weapons.json' if gid == 'mw4' else p + 'weapons.json')))
    modes = []
    for m in g['modes']:
        f = R + (m['id'] + '.json' if gid == 'mw4' else p + m['id'] + '.json')
        d = json.load(open(f))
        label = en(m.get('name')) or MODE_NAMES[m['id']]
        modes.append((m['id'], label, d))
    return w, modes

def step_requirement(step, cat_of, cat_names, weapon_names):
    """The step's challenge: one line, or one per class."""
    if step.get('requirement'):
        return [('', clean_req(en(step['requirement']['description']), weapon_names))]
    per = collections.OrderedDict()
    if step.get('byWeapon') and not step.get('byCategory'):
        texts = collections.Counter(clean_req(en(r['description']), weapon_names).lower()
                                    for r in step['byWeapon'].values())
        top, n = texts.most_common(1)[0]
        orig = next(clean_req(en(r['description']), weapon_names) for r in step['byWeapon'].values()
                    if clean_req(en(r['description']), weapon_names).lower() == top)
        if n == len(step['byWeapon']):
            return [('', orig)]
        if n >= 0.75 * len(step['byWeapon']):
            return [('', '%s (on most weapons; a few have their own, shown in the app)' % orig.rstrip('.') + '.')]
    if step.get('byCategory'):
        for cid, r in step['byCategory'].items():
            per.setdefault(cat_names.get(int(cid), cid), set()).add(clean_req(en(r['description']), weapon_names))
    elif step.get('byWeapon'):
        for wid, r in step['byWeapon'].items():
            c = cat_of.get(int(wid))
            per.setdefault(cat_names.get(c, '?'), set()).add(clean_req(en(r['description']), weapon_names))
    else:
        return []
    texts = set().union(*per.values())
    if len(texts) == 1:
        return [('', texts.pop())]
    if all(len(v) == 1 for v in per.values()):
        return [(k, next(iter(v))) for k, v in per.items()]
    return [('', 'The challenge differs from weapon to weapon; the app shows each one.')]

def gate_text(step, idx, prev, cats, mode_weapons):
    unlock = step.get('unlock') or ['weapon', 'category', 'mode'][idx]
    if idx == 0:
        return 'Opens on a weapon once all of its base camos are done.'
    if unlock == 'weapon':
        return 'Opens on a weapon once it has %s.' % prev
    if unlock == 'category':
        nbc = step.get('neededByCategory')
        if nbc:
            counts = [plural_class(cats[int(k)], v) for k, v in nbc.items() if int(k) in cats]
            return 'Opens on a weapon once enough weapons in its class have %s: %s.' % (prev, join_list(counts))
        if step.get('needed'):
            return 'Opens on a weapon once %d weapons in its class have %s.' % (step['needed'], prev)
        return 'Opens on a weapon once every launch weapon in its class has %s.' % prev
    if unlock == 'mode':
        if step.get('needed'):
            return 'Opens on a weapon once %d weapons have %s.' % (step['needed'], prev)
        return 'Opens on a weapon once every launch weapon has %s.' % prev
    return ''

def mastery_section(mode_label, d, cats, cat_of, weapon_names, mode_weapons):
    comp = d.get('completionist') or {}
    steps = comp.get('steps') or []
    if not steps:
        return '', []
    out = ['<h3>%s Mastery camos</h3>' % esc(mode_label), '<ol class="ladder">']
    names = []
    prev = None
    for i, s in enumerate(steps):
        name = en(s.get('name')) or {0: 'Gold', 1: 'Platinum', 2: 'Harmonic Break'}[i]
        names.append(name)
        reqs = step_requirement(s, cat_of, {k: v for k, v in cats.items()}, weapon_names)
        gate = gate_text(s, i, prev, cats, mode_weapons)
        body = [esc(gate)]
        if not reqs:
            body.append('No challenge of its own: the game awards it as soon as it opens, and so does the app.')
        elif len(reqs) == 1:
            body.append('Challenge: ' + esc(reqs[0][1]))
        else:
            body.append('Challenge by class:</p><ul class="byclass">' + ''.join(
                '<li><strong>%s:</strong> %s</li>' % (esc(k), esc(v)) for k, v in reqs) + '</ul><p>')
        out.append('<li><h4>%s</h4><p>%s</p></li>' % (esc(name), ' '.join(body)))
        prev = name
    final = comp.get('final') or {}
    if final.get('enabled', True) and en(final.get('name')):
        fname = en(final['name']); names.append(fname)
        n = final.get('harmonicBreaksNeeded')
        out.append('<li><h4>%s</h4><p>No challenge: a weapon earns it once it has its own %s and %s %s camos are done across %s.</p></li>'
                   % (esc(fname), esc(prev), n, esc(prev), esc(mode_label)))
    out.append('</ol>')
    return '\n'.join(out), names

def head(title, desc, canonical, extra_ld):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="apple-itunes-app" content="app-id=6775247927">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Camo Track">
<meta property="og:title" content="{esc(title.replace(' | Camo Track', ''))}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://camo-track.app/img/icon.png">
<meta property="og:image:alt" content="The Camo Track app icon">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#0c0a07">
<link rel="icon" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css?v=5">
<script type="application/ld+json">
{extra_ld}
</script>
</head>
<body>

<div class="wrap">
  <div class="top">
    <a class="brand" href="/"><img src="/img/icon-96.png" alt="" width="34" height="34">Camo Track</a>
    <nav><a href="/#games">Games</a><a href="/support">Support</a><a href="/privacy-policy">Privacy</a></nav>
  </div>
</div>
'''

FOOTER = '''<footer>
  <div class="wrap">
    <p class="links"><a href="/support">Support</a><a href="/privacy-policy">Privacy Policy</a><a href="mailto:support@camo-track.app">support@camo-track.app</a></p>
    <p>Looking for one of the older single-game camo trackers? They're at <a href="https://camotracker.djr.li">camotracker.djr.li</a>, and Camo Track can import their export files.</p>
    <p class="legal">Camo Track is unofficial and not affiliated with Activision. The Call of Duty franchise is a trademark of Activision Publishing, Inc. All other trademarks and trade names are the property of their respective owners. All in-game images are the property of Activision, Sledgehammer Games, Infinity Ward, Raven Software, Treyarch or their respective owners and are used for educational purposes only.</p>
  </div>
</footer>
</body>
</html>
'''

def prestige_section(gid, w):
    pcs = w.get('prestigeCamos') or []
    if not pcs:
        return ''
    stages = [en(s['name']) for s in w.get('weaponPrestige', [])]
    pm = stages[-1] if stages else 'Prestige Master'
    pm_max = (w.get('weaponPrestige') or [{}])[-1].get('maxLevel')
    rows = []
    for p in pcs:
        name = en(p['name'])
        stage = stages[p['stage'] - 1] if p.get('stage') else pm
        own = p.get('byWeapon') and len({en(v.get('name')) for v in p['byWeapon'].values() if v.get('name')}) > 1
        if p.get('weaponsNeeded'):
            txt = 'Comes to every weapon once %d weapons reach %s level %d.' % (p['weaponsNeeded'], stage, p['level'])
        elif p.get('afterWeaponMaxLevel'):
            txt = 'Reach the %s level just past the weapon\'s own max level.' % stage
        elif p.get('level'):
            txt = 'Reach %s level %d.' % (stage, p['level'])
        else:
            txt = 'Reach %s.' % stage
        if own:
            name = 'A camo of its own on each weapon (%s on the first)' % name
        rows.append('<li><strong>%s:</strong> %s</li>' % (esc(name), esc(txt)))
    intro = 'Past a weapon\'s max level, Weapon Prestige runs through %s, up to level %s. Camo Track keeps the level and the camos each stage unlocks:' % (
        join_list(stages), pm_max)
    return '<h2>Weapon Prestige camos</h2>\n<p>%s</p>\n<ul>%s</ul>' % (esc(intro), ''.join(rows))

def build(g, order):
    gid = g['id']; m = META[gid]
    name = en(g['name']); short = g.get('shortName')
    w, modes = load_game(g)
    cats = {c['categoryId']: en(c['name']) for c in w['categories']}
    cat_of = {x['weaponId']: c['categoryId'] for c in w['categories'] for x in c['weapons']}
    weapon_names = [en(x['name']) for c in w['categories'] for x in c['weapons']]
    wname = {x['weaponId']: en(x['name']) for c in w['categories'] for x in c['weapons']}
    nweap = len(weapon_names)
    mode_labels = [lab for _, lab, _ in modes]
    canonical = 'https://camo-track.app/' + m['slug']

    sections = []
    all_final = []
    total_camos = 0
    for mid, label, d in modes:
        wc = d['weaponCamos']
        lens = [len(x['camos']) for x in wc]
        total_camos += sum(lens)
        first = wc[0]
        fw = wname.get(first['weaponId'], 'first weapon')
        fc = cats.get(cat_of.get(first['weaponId']), '')
        lines = group_ladder(first['camos'], weapon_names)
        # Do the other weapons share the first one's challenges?
        def sig(x):
            return [NUM.sub('#', camo_text(c, weapon_names)) for c in x['camos']]
        same = all(sig(x) == sig(first) for x in wc)
        per = ('%d camos on every weapon' % lens[0]) if min(lens) == max(lens) else ('%d to %d camos per weapon' % (min(lens), max(lens)))
        s = ['<section class="mode" id="%s">' % mid,
             '<h2>%s %s camos</h2>' % (esc(short if short not in ('VG', 'CW', 'MW') else name), esc(label)),
             '<p>%s: %d weapons, %s, %s in all.</p>' % (esc(label), len(wc), per, format(sum(lens), ','))]
        s.append('<p>The camo challenges on the %s (%s)%s:</p>' % (
            esc(fw), esc(fc), '' if same else '; other weapons have their own versions, and the app shows each one'))
        s.append('<ul class="camo-list">' + ''.join('<li><strong>%s:</strong> %s</li>' % (esc(a), esc(b)) for a, b in lines) + '</ul>')
        ms, names = mastery_section(label, d, cats, cat_of, weapon_names, len(wc))
        all_final.append((label, names))
        if ms:
            s.append(ms)
        if gid == 'mw4' and d.get('mastery'):
            tiers = []
            for k in ('tier1', 'tier2', 'tier3'):
                t = d['mastery'].get(k)
                if not t: continue
                base = t['imageURL'].split('/')[-1].split('.')[0]
                tiers.append('<li><strong>%s:</strong> %s</li>' % (esc(MW4_MASTERY.get(base, base)), esc(en(t['requirement']['description']))))
            s.append('<h3>%s mode Mastery</h3><p>Three more camos for the mode as a whole, each with its own long challenge:</p><ul>%s</ul>' % (esc(label), ''.join(tiers)))
        s.append('</section>')
        sections.append('\n'.join(s))

    # Facts list
    cls = ', '.join('%d %s' % (len(c['weapons']), en(c['name'])) for c in w['categories'])
    facts = ['<li><strong>%d weapons</strong>: %s.</li>' % (nweap, esc(cls)),
             '<li><strong>%s</strong>, each with its own progress.</li>' % esc(join_list(mode_labels) if len(mode_labels) > 1 else mode_labels[0]),
             '<li><strong>%s camos</strong> to track across %s.</li>' % (format(total_camos, ','), 'every mode' if len(modes) > 1 else 'the game')]
    ladders = [('%s: %s' % (lab, ' → '.join(n))) for lab, n in all_final if n]
    if ladders:
        facts.append('<li><strong>Mastery</strong>: %s.</li>' % esc('; '.join(ladders)))

    extra = []
    if gid == 'mw4':
        h = json.load(open(R + 'hajin.json'))
        mcats = [en(c['name']) if isinstance(c.get('name'), dict) else c.get('name') for c in h['categories']]
        guide = [x for x in (h['guide'].keys() if isinstance(h['guide'], dict) else [gg.get('title') for gg in h['guide']])]
        extra.append('<h2>The MW4 DMZ map: Hajin</h2>')
        extra.append('<p>Camo Track carries the full Hajin Tac Map with %d markers in %d layers, from %s to %s, plus your own pins. Next to it are guide tables for %s.</p>' % (
            len(h['markers']), len(mcats), esc(', '.join(mcats[2:8])), esc(join_list(mcats[13:18])), esc(join_list([x.lower() if x not in ('FOB stations', 'FOB upgrades', 'Infil', 'Operator Prestige') else x for x in guide]))))
        extra.append('<p>It can also read your stash from a photo or a screenshot and count every stack, all on your phone.</p>')
        cap = g.get('capstone')
        if cap:
            extra.append('<h2>%s: Global Mastery</h2><p>%s is the camo for the whole game: it asks for every mode\'s Mastery camos (%s). The Mastery tab shows how many of the nine you have.</p>' % (
                esc(en(cap['name'])), esc(en(cap['name'])), esc(join_list(mode_labels))))
    if gid == 'bo7' and g.get('capstone'):
        cap = en(g['capstone']['name'])
        finals = [n[-1] for _, n in all_final if n]
        extra.append('<h2>%s</h2><p>%s is Black Ops 7\'s camo for the whole game: it asks for each mode\'s final camo, %s. The Mastery tab shows which you have.</p>' % (
            esc(cap), esc(cap), esc(join_list(finals))))
    pres = prestige_section(gid, w)
    if pres:
        extra.append(pres)

    legacy = g.get('legacyApp')
    legacy_p = ('<p>Used the old <strong>%s</strong> app? Export from it, import the file in Camo Track and carry on where you left off.</p>' % esc(legacy)) if legacy else ''

    others = ''.join('<li><a href="/%s">%s camo tracker</a></li>' % (META[x['id']]['slug'], esc(en(x['name'])))
                     for x in order if x['id'] != gid)

    ld = json.dumps({
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebPage', '@id': canonical, 'url': canonical, 'name': m['title'].replace(' | Camo Track', ''),
             'description': m['desc'], 'dateModified': TODAY, 'inLanguage': 'en',
             'isPartOf': {'@id': 'https://camo-track.app/#website'},
             'about': {'@id': 'https://camo-track.app/#app'}},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Camo Track', 'item': 'https://camo-track.app/'},
                {'@type': 'ListItem', 'position': 2, 'name': '%s camo tracker' % name, 'item': canonical}]},
        ]}, indent=1, ensure_ascii=False)

    body = f'''<main class="wrap page game-page">
<p class="crumbs"><a href="/">Camo Track</a> › {esc(name)}</p>
<h1>{esc(m['kw'])} camo tracker</h1>
<p class="lede">Camo Track keeps every {esc(name)} camo challenge in one place on iPhone, iPad and Android: {esc(join_list(mode_labels))}, {esc(m['line'])}. Every weapon shows the exact challenge, and the game keeps its own progress next to the other ten Call of Duty games in the app.</p>
<div class="cta"><a href="{APP}"><img src="/img/app-store-badge.svg" alt="Download Camo Track on the App Store" width="162" height="54"></a><a href="{PLAY}"><img src="/img/google-play-badge.png" alt="Get Camo Track on Google Play" width="181" height="54"></a></div>
<p class="note">You enter your own progress: no app can read it from the game. Data as of {UPDATED}; new weapons and camos reach the app without an update.</p>

<h2>The {esc(m['kw'])} grind at a glance</h2>
<ul class="facts">{''.join(facts)}</ul>

{chr(10).join(sections)}

{chr(10).join(extra)}

<h2>Tracking {esc(m['kw'])} in Camo Track</h2>
<ul>
<li><strong>Suggested</strong> points at the weapon closest to its next camo{', and each Mastery camo shows what still holds it shut, class by class' if any(n for _, n in all_final) else ''}.</li>
<li><strong>Full tracking</strong> keeps weapon levels and counts every kill; <strong>Quick tick</strong> lets you tap the highest camo you have and ticks everything before it.</li>
<li><strong>Stats</strong> shows each mode's completion and a class breakdown, and you can share a progress card at a milestone.</li>
</ul>
{legacy_p}
<p>Spot something wrong in the {esc(name)} data? Use <strong>Report a data issue</strong> on the weapon, and the fix reaches everyone without an app update.</p>

<h2>The other games in Camo Track</h2>
<ul class="game-links">{others}</ul>
</main>
'''
    page = head(m['title'], m['desc'], canonical, ld) + body + FOOTER
    open(OUT + m['slug'] + '.html', 'w').write(page)
    return m['slug']

slugs = [build(g, games) for g in games]
print(slugs)
