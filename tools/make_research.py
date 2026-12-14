#!/usr/bin/env python3
"""Build research.html, the research-focused edition, from v2.html.

v2.html stays the source of truth: shared fixes (mascot, research section,
living panels, drawer) land there, and this script re-derives the research
edition by swapping the GTM framing for research framing. Every number used
here already appears, with its source, in v2.html.

    python3 tools/make_research.py
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
s = (ROOT / 'v2.html').read_text()


def sub(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} match(es), found {n}: {old[:80]!r}')
    s = s.replace(old, new)


def rsub(pattern, new):
    global s
    s, n = re.subn(pattern, lambda m: new, s, count=1, flags=re.S)
    if n != 1:
        sys.exit(f'pattern not found: {pattern[:80]!r}')


# ---- head ---------------------------------------------------------------
sub('aria-personal-web/v2.html', 'aria-personal-web/research.html', count=s.count('aria-personal-web/v2.html') or 1)
sub('"jobTitle": "Head of Growth, AdaL"', '"jobTitle": "Ph.D. Researcher, Computer Science"')
sub('<title>Aria Shi — AI-Native GTM &amp; Growth Leader</title>',
    '<title>Aria Shi (Zhan Shi) — Research · Self-Evolving Agents &amp; Private Text</title>')
rsub(r'<meta name="description" content="[^"]*">',
     '<meta name="description" content="Aria Shi (publishes as Zhan Shi), Computer Science Ph.D. researcher at Santa Clara University: '
     'self-evolving agents, prompt optimization, privacy-preserving text and recommendation. 11 papers and preprints, 5 peer-reviewed, '
     'incl. PrivateNLP 2026 (ACL), CAIS 2026, EdgeSP 2025 and PST 2026.">')

# ---- nav ----------------------------------------------------------------
sub('<a class="nav-link" href="#story" data-jump="process">AdaL GTM</a>',
    '<a class="nav-link" href="#story" data-jump="process">Agenda</a>')
sub('<a class="nav-link" href="#story" data-jump="wheel">12 Milestones</a>',
    '<a class="nav-link" href="#story" data-jump="wheel">12 Results</a>')
sub('<a class="nav-link" href="#research" data-jump="research">Research</a>',
    '<a class="nav-link" href="#research" data-jump="research">Papers</a>')
sub('<a class="nav-link" href="./index.html">Portal v1 ↗</a>',
    '<a class="nav-link" href="./v2.html">Full profile ↗</a>')
sub('''<button class="nav-cta" id="nav-cta" type="button" data-open-drawer="adal">
      <span>Full Resume</span>''', '''<button class="nav-cta" id="nav-cta" type="button" data-open-drawer="papers">
      <span>Papers &amp; CV</span>''')

# ---- hero ---------------------------------------------------------------
rsub(r'<p id="hero-meta">.*?</p>',
     '<p id="hero-meta">\n        <strong>CS Ph.D. Researcher</strong> · Santa Clara University · '
     '<strong>Self-evolving agents</strong> · Private text · 11 papers as <strong>Zhan Shi</strong>\n      </p>')

# venue badges for accepted / published work, under the hero line (fade in with it)
# Logos: ACL, ACM (CAIS; WSDM is an ACM conference) and IEEE from Wikimedia Commons / ACL Anthology,
# PST from pstnet.ca (white artwork, so it sits on a dark chip). SEC has no logo: its sponsors' marks.
VENUES = [  # (logos, venue, year, paper, link)
    (['acl.svg'], 'PrivateNLP @ ACL', '2026', 'STAMP-R', 'https://aclanthology.org/2026.privatenlp-main.4/'),
    (['acm.svg'], 'CAIS', '2026', 'TSGD-M', 'https://doi.org/10.1145/3786335.3813168'),
    (['pst.png'], 'PST', '2026', 'Semantic Quantization', 'https://arxiv.org/abs/2609.22149'),
    (['acm.svg'], 'WSDM Workshop', '2026', 'S-LLMR', 'https://arxiv.org/abs/2512.21526'),
    (['ieee.svg'], 'S&amp;P Symposium', '2026', 'Poster: STAMP',
     'https://www.ieee-security.org/TC/SP2026/downloads/posters/sp2026posters-final104.pdf'),
    (['acm.svg', 'ieee.svg'], 'EdgeSP @ SEC', '2025', 'RL Rewriter', 'https://doi.org/10.1145/3769102.3774433'),
]
def logo(f):
    cls = 'hv-l is-dark' if f == 'pst.png' else 'hv-l is-' + f.split('.')[0]
    return f'<img class="{cls}" src="./assets/venues/{f}" alt="" width="40" height="18" decoding="async">'
BADGES = ''.join(
    f'<a class="hv" href="{u}" target="_blank" rel="noopener" title="{n} {y}: {t}">'
    f'<i>{"".join(logo(f) for f in ls)}</i><b>{n}</b><span>{y}</span></a>' for ls, n, y, t, u in VENUES)
sub('11 papers as <strong>Zhan Shi</strong>\n      </p>',
    '11 papers as <strong>Zhan Shi</strong>\n        <span class="hv-row" aria-label="Accepted and published at">'
    + BADGES + '</span>\n      </p>')
# #hero is pointer-events:none and the line fades by inline opacity: only take clicks while it is visible
sub('</body>', """  <script>
    (() => {
      const meta = document.getElementById('hero-meta'), row = meta && meta.querySelector('.hv-row');
      if (!row) return;
      const sync = () => { row.style.pointerEvents = +getComputedStyle(meta).opacity > 0.5 ? 'auto' : 'none'; };
      new MutationObserver(sync).observe(meta, { attributes: true, attributeFilter: ['style'] });
      sync();
    })();
  </script>
</body>""")
sub('</style>', """    /* research edition: venue badges under the hero line */
    .hv-row { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin: 14px auto 0; max-width: 1200px; pointer-events: none; }
    .hv { display: inline-flex; align-items: center; gap: 7px; padding: 5px 12px 5px 8px; border-radius: 999px;
      background: rgba(255,255,255,.62); border: 1px solid rgba(0,0,0,.06); color: var(--ink); text-decoration: none;
      font-size: 12.5px; line-height: 1; backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
      transition: transform .2s ease, box-shadow .2s ease, background .2s ease; }
    .hv:hover, .hv:focus-visible { transform: translateY(-2px); background: #fff; box-shadow: 0 6px 18px rgba(0,0,0,.08); }
    .hv i { display: inline-flex; align-items: center; gap: 4px; height: 22px; }
    .hv-l { height: 18px; width: auto; display: block; }
    .hv-l.is-acl { height: 14px; margin-left: 4px; }
    .hv-l.is-ieee { height: 15px; }
    .hv-l.is-dark { height: 22px; padding: 3px 7px; border-radius: 999px; background: #1c2733; box-sizing: border-box; }
    .hv b { font-weight: 600; }
    .hv span { color: var(--sub); font-variant-numeric: tabular-nums; }
    @media (max-width: 700px) {
      .hv-row { gap: 6px; margin-top: 10px; }
      .hv { font-size: 11px; padding: 3px 8px 3px 3px; gap: 5px; }
      .hv i { height: 18px; } .hv-l { height: 15px; } .hv-l.is-acl { height: 12px; } .hv-l.is-ieee { height: 12px; } .hv-l.is-dark { height: 18px; padding: 2px 6px; }
      .hv span { display: none; }
    }
  </style>""")

# ---- manifesto ----------------------------------------------------------
sub("row1.append(makeWordEl('Scaling', true), makeWordEl('AI', false));",
    "row1.append(makeWordEl('Teaching', true), makeWordEl('agents', false));")
sub("row2.append(makeWordEl('from', false), makeWordEl('0→1', false), makeWordEl('to category.', true));",
    "row2.append(makeWordEl('to', false), makeWordEl('improve', false), makeWordEl('themselves.', true));")
sub("makeLabelEl('Head of Growth', 'var(--ice)', 4, false)", "makeLabelEl('Publishes as Zhan Shi', 'var(--ice)', 4, false)")
sub("mTrackEl.appendChild(makeWordEl('Driving', true));", "mTrackEl.appendChild(makeWordEl('Publishing', true));")
sub("""        makeLabelEl('9× ARR', 'var(--peach)', -8, true, true),
        makeLabelEl('& 40× signups', 'var(--lavender)', 6, false, false)""",
    """        makeLabelEl('11 papers', 'var(--peach)', -8, true, true),
        makeLabelEl('& 5 peer-reviewed', 'var(--lavender)', 6, false, false)""")
sub("mTrackEl.append(makeWordEl('repeatable', true), makeWordEl('growth.', false));",
    "mTrackEl.append(makeWordEl('on', true), makeWordEl('honest,', true), makeWordEl('private', false), makeWordEl('AI.', false));")
sub("""        makeWordEl('200K', false),
        makeWordEl('builders', false),
        makeWordEl('–', true),
        makeWordEl('60+', true),
        makeWordEl('events', true)""",
    """        makeWordEl('Author', true),
        makeWordEl('re-ID', true),
        makeWordEl('0.89', false),
        makeWordEl('→', true),
        makeWordEl('0.29', false)""")
sub("makeLabelEl('AdalFlow 4.2K★', 'var(--sky2)', -8, true)", "makeLabelEl('STAMP-R · ACL', 'var(--sky2)', -8, true)")
sub("makeLabelEl('3 LLM Papers', 'var(--lavender)', 3, true)", "makeLabelEl('TSGD-M · CAIS', 'var(--lavender)', 3, true)")
sub("""        makeWordEl('from', true),
        makeWordEl('Meta', true),""", """        makeWordEl('with', true),
        makeWordEl('eBay', true),""")
sub("makeLabelEl('Auto-GTM 6×', 'var(--ice)', -10, true)", "makeLabelEl('334 vs 76 runs', 'var(--ice)', -10, true)")
rsub(r"const closing = \[.*?\];", """const closing = [
        ['across', true], ['self-evolving', false], ['agents,', false], ['prompt', false],
        ['optimization,', false], ['privacy-preserving', false], ['text', false], ['and', true],
        ['recommendation', false], ['–', true], ['every', false], ['claim', false],
        ['traced', true], ['to', true], ['its', true], ['evidence.', false]
      ];""")

sub("lbl2.style.left = '3.1em';", "lbl2.style.left = '7em';")

# ---- process header -----------------------------------------------------
rsub(r'<h2 class="process-h2">.*?</h2>', '''<h2 class="process-h2">
          <span class="process-line">
            <span class="pw is-muted">From</span>
            <span class="pw">hypotheses</span>
            <span class="pw pw-chip" id="process-chip" aria-hidden="true"></span>
            <span class="pw is-muted">to</span>
            <span class="pw">evidence,</span>
          </span>
          <span class="process-line">
            <span class="pw">agents</span>
            <span class="pw is-muted">that</span>
            <span class="pw">improve</span>
            <span class="pw">themselves</span>
          </span>
        </h2>''')
rsub(r'<p class="process-sub" id="process-sub">.*?</p>',
     '<p class="process-sub" id="process-sub">CS Ph.D. researcher at Santa Clara University working on self-evolving agents, '
     'prompt optimization and privacy-preserving NLP, with eBay and the AdaL / SylphAI team. Click any card for the detail.</p>')
sub('''<button class="process-btn" id="process-btn" type="button" data-open-drawer="adal">
          <span>View Full Resume &amp; Papers</span>''', '''<button class="process-btn" id="process-btn" type="button" data-open-drawer="papers">
          <span>View Papers &amp; CV</span>''')

# ---- 12 cards: research results -----------------------------------------
sub('<p class="ms-eyebrow">12 Milestones · newest first</p>', '<p class="ms-eyebrow">12 Research results · newest first</p>')
sub('<span class="ms-year" id="ms-year">2026</span>', '<span class="ms-year" id="ms-year">2025–26</span>')
sub('<b id="ms-metric">9×</b> <span id="ms-name">ARR Growth</span>', '<b id="ms-metric">11</b> <span id="ms-name">Papers &amp; Preprints</span>')
sub('<p class="ms-sub" id="ms-sub">AdaL · 0→1 positioning · 5+ launches</p>',
    '<p class="ms-sub" id="ms-sub">Ph.D. · SCU · 5 peer-reviewed · 4 first/co-first</p>')
rsub(r"const ARIA_CARDS = \[.*?\n      \];", """const ARIA_CARDS = [
        { img: ASSETS.gridB, pos: '100% 100%', dot: 'var(--violet)',       org: 'Ph.D. · SCU',        year: '2025–26', tag: 'Research',        metric: '11',    title: 'Papers & Preprints',  sub: '5 peer-reviewed · 4 first/co-first',      go: 'research' },
        { img: ASSETS.gridA, pos: '100% 0%',   dot: 'var(--harbour-deep)', org: 'MatrAIx',            year: '2026',    tag: 'PALE Benchmark',  metric: '3',     title: 'Agent Environments',  sub: 'Personal Agents\\' Last Exam · 2 plan-approved', go: 'research' },
        { img: ASSETS.gridA, pos: '0% 100%',   dot: 'var(--sage)',         org: 'TMLR (review)',      year: '2026',    tag: 'Hypotheses',      metric: '2',     title: 'Pre-registered Benchmarks', sub: 'NAS-Bench-201 + HPOBench · co-first', go: 'research' },
        { img: ASSETS.gridB, pos: '100% 0%',   dot: 'var(--sage)',         org: 'AdaL',               year: '2026',    tag: 'AutoResearch',    metric: '4.4×',  title: 'More Experiments',    sub: '334 vs 76 runs · 1.105 vs 1.154 BPB',     tab: 'autoflow' },
        { img: ASSETS.gridB, pos: '0% 0%',     dot: 'var(--sage)',         org: 'arXiv',              year: '2026',    tag: '@skills',         metric: '56K+',  title: 'Skills Indexed',      sub: 'Open protocol · AdaL CLI',                go: 'research' },
        { img: ASSETS.gridC, pos: '100% 0%',   dot: 'var(--coral)',        org: 'PST',                year: '2026',    tag: 'Synthetic Data',  metric: '4',     title: 'Quality Axes',        sub: 'Fidelity · utility · diversity · privacy', go: 'research' },
        { img: ASSETS.gridC, pos: '0% 0%',     dot: 'var(--coral)',        org: 'PrivateNLP @ ACL',   year: '2026',    tag: 'STAMP-R',         metric: '3×',    title: 'Harder to Re-ID',     sub: 'Author F1 0.89 → 0.29 · first author',    go: 'research' },
        { img: ASSETS.gridB, pos: '0% 100%',   dot: 'var(--violet)',       org: 'ACM CAIS',           year: '2026',    tag: 'TSGD-M',          metric: '6',     title: 'Benchmarks',          sub: 'Plugs into TextGrad, DSPy & AdalFlow',    go: 'research' },
        { img: ASSETS.gridA, pos: '0% 0%',     dot: 'var(--amber)',        org: 'WSDM Workshop',      year: '2025',    tag: 'S-LLMR',          metric: '0.796', title: 'DeepFM AUC',          sub: 'From 0.768 on Amazon Toys · co-first',    go: 'research' },
        { img: ASSETS.gridC, pos: '0% 100%',   dot: 'var(--violet)',       org: 'eBay',               year: '2025',    tag: 'eBay Research',   metric: '67%',   title: 'Prod Adoption',       sub: 'RL-tuned LLM product descriptions',       tab: 'papers' },
        { img: ASSETS.gridC, pos: '100% 100%', dot: 'var(--coral)',        org: 'Talks',              year: '2025–26', tag: 'Talks & Posters', metric: '4',     title: 'Venues',              sub: 'EdgeSP · IEEE S&P · CAIS · ACL',          go: 'research' },
        { img: ASSETS.gridA, pos: '100% 100%', dot: 'var(--sage)',         org: 'SylphAI',            year: '2024–26', tag: 'Open Source',     metric: '4.2K★', title: 'AdalFlow OSS',        sub: 'Auto-optimizing LLM library',             tab: 'autoflow' },
      ];""")

# ---- drawer: papers first ----------------------------------------------
sub('<button class="drawer-tab is-active" type="button" data-tab="adal">AdaL GTM</button>',
    '<button class="drawer-tab" type="button" data-tab="adal">AdaL GTM</button>')
sub('<button class="drawer-tab" type="button" data-tab="papers">Papers</button>', '')
sub('<div class="drawer-tabs" role="tablist">',
    '<div class="drawer-tabs" role="tablist">\n        <button class="drawer-tab is-active" type="button" data-tab="papers">Papers</button>')
sub('<section class="drawer-panel is-active" data-tab-panel="adal">', '<section class="drawer-panel" data-tab-panel="adal">')
sub('<section class="drawer-panel" data-tab-panel="papers">', '<section class="drawer-panel is-active" data-tab-panel="papers">')

# ---- mascot lines -------------------------------------------------------
sub('''"I scale AI products from <b>0 → 1</b>."''', '''"I build agents that <b>improve themselves</b>."''')
sub('''"AdaL went <b>9× ARR</b> on my watch."''', '''"From hypotheses to <b>evidence</b>."''')
sub('''"12 milestones! <b>Click a card</b> for the details."''', '''"12 results! <b>Click a card</b> for the details."''')
sub('''"<b>200K</b> builders in the AdaL community."''', '''"<b>5</b> of my 11 papers are peer-reviewed."''')
sub('''"Want the full story? Hit <b>Full Resume</b> ↗"''', '''"All papers + BibTeX: hit <b>Papers &amp; CV</b> ↗"''')

out = ROOT / 'research.html'
out.write_text(s)
print('wrote', out, len(s))
