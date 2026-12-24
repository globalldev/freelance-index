"""Builds docs/index.html from freelance-index.csv. Standard library only."""
import csv, html, json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SITE = 'https://freelance.tg/zakazy/indeks/'
PAGE = 'https://globalldev.github.io/freelance-index/'
SECTIONS = {
    'Дизайн': 'Design', 'Офлайн-услуги': 'Offline services', 'Разработка и IT': 'Software development and IT',
    'Маркетинг и реклама': 'Marketing and advertising', 'Бизнес и жизнь': 'Business and personal services',
    'Тексты и переводы': 'Writing and translation', 'Аудио, видео, съемка': 'Audio, video, photography', 'SEO и трафик': 'SEO and traffic',
}
SOURCES = {'Telegram-каналы': 'Telegram channels', 'Паблики VK': 'VK communities'}
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()

rows = list(csv.DictReader((ROOT / 'freelance-index.csv').open(encoding='utf-8-sig')))
e = html.escape
num = lambda v: f'{int(v):,}' if v else '-'
rub = lambda v: f'{int(v):,} RUB' if v else '-'

pct = lambda v: '-' if v == '' else f'{int(v):+d}%'


def day(iso, year=False):
    d = date.fromisoformat(iso)
    return f'{MONTHS[d.month - 1]} {d.day}' + (f', {d.year}' if year else '')


def span(r):
    a, b = date.fromisoformat(r['week_from']), date.fromisoformat(r['week_to'])
    return f'{MONTHS[a.month - 1]} {a.day} - ' + (str(b.day) if a.month == b.month else f'{MONTHS[b.month - 1]} {b.day}')


def pick(market, dataset, week=None):
    return [r for r in rows if r['market'] == market and r['dataset'] == dataset and week in (None, r['week_from'])]


def table(head, body):
    return '<div class="scroll"><table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>' + ''.join(
        '<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in body) + '</tbody></table></div>'


def chart(points):
    """A line with a dot on every week. Labels: first, last, lowest, highest."""
    if len(points) < 3:
        return ''
    w, h, x0, x1, top, bottom = 520, 230, 24, 496, 40, 50
    values = [v for _, v in points]
    low, high = min(values), max(values)
    x = lambda i: x0 + i * (x1 - x0) / (len(points) - 1)
    y = lambda v: top + (1 - (v - low) / ((high - low) or 1)) * (h - top - bottom)
    line = ' '.join(('L' if i else 'M') + f'{x(i):.1f} {y(v):.1f}' for i, v in enumerate(values))
    last = len(points) - 1
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Orders per week on Russian-language platforms">',
           f'<path d="{line} L{x1} {h - bottom + 8} L{x0} {h - bottom + 8} Z" class="area"/><path d="{line}" class="line"/>']
    for i, (week, v) in enumerate(points):
        out.append(f'<line x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{h - bottom + 12}" y2="{h - bottom + 17}" class="tick"/><circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="4" class="dot"/>')
    for i in sorted({0, last, values.index(low), values.index(high)}):
        out.append(f'<text x="{x(i):.1f}" y="{y(values[i]) - 12:.1f}" text-anchor="middle" class="value{" now" if i == last else ""}">{num(values[i])}</text>')
    step = max(1, len(points) // 4)
    for i in sorted({*range(0, len(points), step), last}):
        if i != last and last - i < step:
            continue
        out.append(f'<text x="{x(i):.1f}" y="{h - 12}" text-anchor="{"start" if i == 0 else "end" if i == last else "middle"}" class="date">{day(points[i][0])}</text>')
    return ''.join(out) + '</svg>'


total = pick('ru', 'total')
intl = {r['week_from']: r for r in pick('intl', 'total')}
now = total[0]
week = now['week_from']
period = f"{span(now)}, {now['week_to'][:4]}"
answer = (f"In the week of {period} the freelance.tg feed received {num(now['orders'])} one-off freelance orders from Russian-language platforms. "
          f"The median budget is {rub(now['median_rub'])}, half of the priced orders fall between {num(now['p25_rub'])} and {rub(now['p75_rub'])}.")
title = 'Russian Freelance Market Index: weekly orders and budgets'
schema = {
    '@context': 'https://schema.org', '@type': 'Dataset', 'name': title, 'description': answer, 'url': PAGE, 'sameAs': SITE,
    'license': 'https://creativecommons.org/licenses/by/4.0/', 'isAccessibleForFree': True, 'dateModified': date.today().isoformat(),
    'temporalCoverage': f"{total[-1]['week_from']}/{now['week_to']}", 'spatialCoverage': 'Russia', 'keywords': ['freelance', 'freelance market', 'Russia', 'budgets', 'open data'],
    'creator': {'@type': 'Organization', 'name': 'freelance.tg', 'url': 'https://freelance.tg/'},
    'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': 'https://raw.githubusercontent.com/globalldev/freelance-index/main/freelance-index.csv'}],
}
sections = [r for r in pick('ru', 'section', week) if r['name'] in SECTIONS and int(r['orders']) >= 10]
sources = [r for r in pick('ru', 'source', week) + pick('intl', 'source', week) if int(r['orders']) >= 10]
sources.sort(key=lambda r: -int(r['orders']))
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(answer)}">
<link rel="canonical" href="{PAGE}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<style>
:root{{color-scheme:light dark;--bg:#fff;--ink:#0a1628;--muted:#5c6b7e;--line:#e1e7ee;--blue:#2f74d6}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f0f10;--ink:#f2f3f5;--muted:#9aa3ad;--line:#2a2b2e;--blue:#5c9bf0}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:40px 20px 64px}}
h1{{font-size:clamp(28px,6vw,40px);line-height:1.15;margin:0 0 16px}}h2{{font-size:23px;margin:40px 0 10px}}
a{{color:var(--blue)}}.muted{{color:var(--muted)}}.scroll{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse;font-size:16px}}th{{text-align:left;font-weight:500;color:var(--muted)}}
th,td{{padding:9px 14px 9px 0;border-bottom:1px solid var(--line)}}th:not(:first-child),td:not(:first-child){{text-align:right;white-space:nowrap}}
svg{{display:block;width:100%;max-width:640px;height:auto;margin:20px 0}}@media (max-width:480px){{table{{font-size:14px}}th,td{{padding-right:8px}}td:first-child{{white-space:normal}}}}.line{{fill:none;stroke:var(--blue);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}}.area{{fill:var(--blue);opacity:.1}}
.dot{{fill:var(--blue);stroke:var(--bg);stroke-width:1.5}}.tick{{stroke:var(--muted)}}.value{{font-size:14px;font-weight:600;fill:var(--ink);opacity:.75}}.now{{font-weight:700;opacity:1}}.date{{font-size:13px;fill:var(--muted)}}
</style>
</head>
<body><main>
<h1>{e(title)}</h1>
<p>{e(answer)}</p>
{chart([(r['week_from'], int(r['orders'])) for r in reversed(total)])}
<p><a href="https://raw.githubusercontent.com/globalldev/freelance-index/main/freelance-index.csv">Download the CSV</a> · <a href="https://github.com/globalldev/freelance-index">Repository</a> · <a href="{SITE}">Russian version with conclusions</a></p>
<h2>Orders by week</h2>
{table(['Week', 'Orders', 'Median, RUB', 'Change', 'Abroad'], [[span(r), num(r['orders']), num(r['median_rub']), pct(r['change_pct']), num(intl.get(r['week_from'], {}).get('orders'))] for r in total])}
<h2>By category, {e(period)}</h2>
{table(['Category', 'Orders', 'Median, RUB', 'Change'], [[e(SECTIONS[r['name']]), num(r['orders']), num(r['median_rub']), pct(r['change_pct'])] for r in sections])}
<h2>By platform, {e(period)}</h2>
{table(['Platform', 'Orders', 'Median, RUB', 'Change'], [[e(SOURCES.get(r['name'], r['name'])), num(r['orders']), num(r['median_rub']), pct(r['change_pct'])] for r in sources])}
<h2>How it is counted</h2>
<p>The orders come from the feed of <a href="https://freelance.tg/">freelance.tg</a>, an aggregator that reads freelance marketplaces and Telegram channels. An order belongs to the week it was published on its platform, Monday to Sunday, Moscow time. Vacancies and offers of services are left out.</p>
<p>"Abroad" is Freelancer.com and Workana, they are not part of the main number. The change compares only the platforms that were already read a week earlier. A dash means there is nothing to compare with. Foreign budgets are converted to rubles.</p>
<h2>License</h2>
<p>CC BY 4.0. Cite as: freelance.tg, "Freelance index", {SITE}</p>
</main></body></html>
"""
(ROOT / 'docs').mkdir(exist_ok=True)
(ROOT / 'docs/index.html').write_text(page, encoding='utf-8', newline='\n')
(ROOT / 'docs/.nojekyll').write_text('')
print(answer)
