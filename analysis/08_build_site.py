"""Build the standalone website copy of the dashboard for GitHub Pages.

Reads the dashboard source in dashboard/ (page, script, look, data) and writes
one self-contained file, docs/index.html. Nothing in dashboard/ is changed.
The page only holds group totals, the same figures as dashboard/data/.

Run from the repository root:  python3 analysis/08_build_site.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "dashboard"
OUT = ROOT / "docs"

page = (SRC / "index.html").read_text(encoding="utf-8")
app = (SRC / "app.js").read_text(encoding="utf-8")
look = json.loads((SRC / "look.json").read_text(encoding="utf-8"))

# The page body is everything except the dashboard-only meta tag and the script tag.
body = page.replace("<meta name='dash-one-writer'>", "")
body = body.replace("<script src='app.js'></script>", "").strip()

data = {}
for f in sorted((SRC / "data").glob("*.json")):
    data[f.stem] = json.loads(f.read_text(encoding="utf-8"))["rows"]

c = look["light"]
sizes = look["sizes"]
fonts = look["fonts"]

# The variables the Claude dashboard supplies, set here from the district look.
variables = f"""
:root{{
 --color-fg:{c['text']};--color-fg-muted:{c['muted']};--color-panel:{c['card']};
 --color-border-line:{c['border']};--cds-border:{c['border']};
 --color-ok:{c['good']};--color-warn:{c['warning']};--color-bad:{c['bad']};
 --cds-chart-muted:{c['border']};
 --cds-surface-popover:{c['card']};--cds-shadow-popover:0 4px 14px rgba(0,0,0,.18);
 --cds-radius:{look['corners']};
 --cds-font-size-caption:{sizes['caption']};--cds-font-size-body:{sizes['body']};
 --cds-font-size-heading:{sizes['heading']};--cds-font-size-title:{sizes['title']};
 --cds-font-weight-medium:600;
 --cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:16px;--cds-gap-lg:24px;--cds-gap-xl:40px;
 --cds-pad-sm:8px;--cds-pad-md:12px;--cds-pad-lg:20px;--cds-pad-xl:28px;
 --cds-dur-slow:.3s;--cds-ease-out:cubic-bezier(.22,1,.36,1);
 --font-anthropic-sans:{fonts['text']};--font-anthropic-serif:{fonts['display']};
}}
html{{background:{c['ground']}}}
body{{margin:0;color:{c['text']};font-family:{fonts['text']};line-height:1.5;-webkit-text-size-adjust:100%}}
#dash-root{{max-width:1680px;margin:0 auto;padding:24px clamp(16px,4vw,72px) 48px}}
[hidden]{{display:none !important}}
button{{font:inherit}}
#dash-root .mx-ghost{{opacity:.38}}
.site-foot{{max-width:1680px;margin:0 auto;padding:0 clamp(16px,4vw,72px) 32px;color:{c['muted']};font-size:{sizes['caption']}}}
@media print{{html{{background:#fff}}}}
"""

# A small stand-in for the pieces the Claude dashboard provides to the script.
shim = """
(function () {
  var DATA = %s;
  var draws = {};
  window.dash = {
    colors: %s,
    data: function (id) {
      return DATA[id] ? { status: 'ok', data: DATA[id] } : { status: 'error', data: [] };
    },
    draw: function (name, fn) {
      if (fn) draws[name] = fn;
      if (!draws[name]) return;
      document.querySelectorAll('#dash-root [data-draw="' + name + '"]').forEach(function (el) {
        if (!el.closest('[hidden]')) draws[name](el);
      });
    },
    setLink: function (id) {
      var want = id === 'home' ? '' : '#' + id;
      if (location.hash === want || (want === '' && location.hash === '')) return;
      try { history.pushState(null, '', want || location.pathname + location.search); } catch (e) {}
    }
  };
  window.d3 = {
    groups: function (rows, key) {
      var order = [], map = {};
      rows.forEach(function (r) {
        var k = key(r);
        if (!map[k]) { map[k] = []; order.push(k); }
        map[k].push(r);
      });
      return order.map(function (k) { return [k, map[k]]; });
    },
    max: function (rows, f) {
      var m;
      rows.forEach(function (r) { var v = f(r); if (v != null && (m === undefined || v > m)) m = v; });
      return m;
    }
  };
  // Browser back and forward move between views.
  window.addEventListener('popstate', function () {
    if (typeof window.go === 'function') window.go((location.hash || '').replace('#', '') || 'home', true);
    window.scrollTo(0, 0);
  });
})();
""" % (
    json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
    json.dumps(c["charts"]),
)

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>MCSS ELA Milestones 2025-26</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@700;900&display=swap">
<style>{variables}</style>
</head>
<body>
<div id="dash-root">
{body}
</div>
<p class="site-foot">McIntosh County Schools. Group totals only. Built from the files in this repository by analysis/08_build_site.py.</p>
<script>{shim}</script>
<script>
{app}
</script>
</body>
</html>
"""

OUT.mkdir(exist_ok=True)
(OUT / "index.html").write_text(html, encoding="utf-8")
(OUT / ".nojekyll").write_text("", encoding="utf-8")
print(f"wrote {OUT / 'index.html'} ({len(html):,} characters, {len(data)} data sets)")
