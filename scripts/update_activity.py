"""Render truthful, dependency-free profile graphics from public GitHub data."""
import datetime as dt
import html
import json
import os
from pathlib import Path
import urllib.request

USER = 'naveenbansal00'
ROOT = Path(__file__).resolve().parents[1]

def request(path, payload=None):
    url = 'https://api.github.com/' + path
    headers = {'User-Agent': 'naveenbansal00-profile', 'Accept': 'application/vnd.github+json'}
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def fetch():
    query = '''query { user(login:"naveenbansal00") { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'''
    res = request('graphql', {'query': query})
    if res.get('errors'):
        raise RuntimeError('Could not retrieve contribution calendar; existing graphics preserved.')
    cal = res['data']['user']['contributionsCollection']['contributionCalendar']
    repos = request('users/' + USER + '/repos?per_page=100&type=owner')
    totals = {}
    names = []
    for repo in repos:
        if repo['fork'] or repo['private']:
            continue
        names.append(repo['name'])
        for language, count in request('repos/' + USER + '/' + repo['name'] + '/languages').items():
            if language == 'Jupyter Notebook':
                continue
            totals[language] = totals.get(language, 0) + count
    return {'generated_at': dt.datetime.now(dt.timezone.utc).isoformat(), 'calendar': cal, 'languages': totals, 'repositories': names}

def streaks(days, today):
    active = {d['date'] for d in days if d['contributionCount'] > 0}
    current = longest = run = 0
    for day in days:
        run = run + 1 if day['contributionCount'] else 0
        longest = max(longest, run)
    date = dt.date.fromisoformat(today)
    if date.isoformat() not in active:
        date -= dt.timedelta(days=1)
    while date.isoformat() in active:
        current += 1
        date -= dt.timedelta(days=1)
    return current, longest

def text(x, y, value, size=14, fill=None, weight='400'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill or "currentColor"}" font-weight="{weight}">{html.escape(str(value))}</text>'

def render(data):
    stamp = data['generated_at'][:10]
    weeks = data['calendar']['weeks']
    days = [d for w in weeks for d in w['contributionDays'] if d['date'] <= stamp]
    current, longest = streaks(days, stamp)
    themes = {'dark': ('#0D1825', '#F2F5EF', '#A1B8BB', '#253B49'), 'light': ('#EFF4F0', '#122B33', '#46626B', '#D5E2DB')}
    for mode, (bg, fg, muted, quiet) in themes.items():
        def start(title, height):
            return f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-labelledby="title"><title id="title">{html.escape(title)}</title><rect width="1000" height="{height}" rx="16" fill="{bg}"/><g font-family="Arial,Helvetica,sans-serif" color="{fg}">'
        s = start('Public GitHub contribution activity, updated ' + stamp, 300)
        s += text(28, 36, 'GITHUB / PUBLIC ACTIVITY', 14, muted, '600')
        for x, value, label in [(28, data['calendar']['totalContributions'], 'contributions · last 12 months'), (390, current, 'current streak · days'), (705, longest, 'longest streak · in this window')]:
            s += text(x, 88, value, 36, fg, '700') + text(x, 112, label, 14, muted)
        # Calendar cells encode real counts; never manufacture activity.
        for col, week in enumerate(weeks):
            for day in week['contributionDays']:
                if day['date'] > stamp:
                    continue
                n = day['contributionCount']; row = (dt.date.fromisoformat(day['date']).weekday() + 1) % 7
                color = quiet if not n else '#287D70' if n < 3 else '#36A286' if n < 6 else '#60C9A0' if n < 10 else '#9DE2B5'
                s += f'<rect x="{28 + col * 17.5}" y="{140 + row * 16}" width="13" height="12" rx="2" fill="{color}"><title>{day["date"]}: {n} contributions</title></rect>'
        s += text(28, 282, 'GitHub contribution calendar · updated ' + stamp, 12, muted)
        s += '</g></svg>'
        (ROOT / 'assets' / f'activity-{mode}.svg').write_text(s)
        languages = sorted(data['languages'].items(), key=lambda item: item[1], reverse=True)
        total = sum(n for _, n in languages)
        shown = languages[:6]
        if len(languages) > 6:
            shown += [('Other', sum(n for _, n in languages[6:]))]
        colors = ['#3DB597', '#6DAEDB', '#B09ACD', '#D2AA64', '#D88677', '#879EA5', '#657B85']
        s = start('Language distribution in public repositories, notebook files excluded', 248)
        s += text(28, 36, 'CODE / LANGUAGE MIX', 14, muted, '600')
        s += text(28, 65, 'Public source bytes · notebook files excluded · not a proficiency rating', 14, muted)
        x = 28
        for (name, count), color in zip(shown, colors):
            width = count / max(total, 1) * 944
            s += f'<rect x="{x:.2f}" y="92" width="{width:.2f}" height="16" fill="{color}"/>'
            x += width
        for i, ((name, count), color) in enumerate(zip(shown, colors)):
            x = 28 + (i % 4) * 238; y = 145 + (i // 4) * 35
            s += f'<circle cx="{x + 5}" cy="{y - 5}" r="5" fill="{color}"/>'
            s += text(x + 19, y, f'{name} {count / max(total, 1):.1%}', 14, fg)
        s += text(28, 224, str(len(data['repositories'])) + ' public repositories · forks excluded · updated ' + stamp, 12, muted)
        s += '</g></svg>'
        (ROOT / 'assets' / f'languages-{mode}.svg').write_text(s)
    # Compact graphics preserve readable labels on narrow profile layouts.
    for mode, (bg, fg, muted, quiet) in themes.items():
        def start_mobile(title, height):
            return f'<svg xmlns="http://www.w3.org/2000/svg" width="500" height="{height}" viewBox="0 0 500 {height}" role="img" aria-label="{html.escape(title)}"><rect width="500" height="{height}" rx="16" fill="{bg}"/><g font-family="Arial,Helvetica,sans-serif" color="{fg}">'
        s = start_mobile('GitHub activity, updated ' + stamp, 420)
        s += text(22, 34, 'GITHUB / ACTIVITY', 16, muted, '600')
        for x, value, label in [(22, data['calendar']['totalContributions'], 'Contributions'), (194, current, 'Current streak'), (354, longest, 'Longest streak')]:
            s += text(x, 83, value, 32, fg, '700') + text(x, 107, label, 13, muted)
        s += text(22, 137, 'Calendar and longest streak: last 12 months', 13, muted)
        for col, week in enumerate(weeks):
            for day in week['contributionDays']:
                if day['date'] > stamp:
                    continue
                n = day['contributionCount']; row = (dt.date.fromisoformat(day['date']).weekday() + 1) % 7
                color = quiet if not n else '#287D70' if n < 3 else '#36A286' if n < 6 else '#60C9A0' if n < 10 else '#9DE2B5'
                s += f'<rect x="{22 + (col % 27) * 17}" y="{160 + (col // 27) * 112 + row * 14}" width="13" height="10" rx="2" fill="{color}"><title>{day["date"]}: {n} contributions</title></rect>'
        s += text(22, 400, 'GitHub calendar · updated ' + stamp, 13, muted) + '</g></svg>'
        (ROOT / 'assets' / f'activity-mobile-{mode}.svg').write_text(s)
        s = start_mobile('Public repository language mix, excluding notebooks', 340)
        s += text(22, 34, 'CODE / LANGUAGE MIX', 16, muted, '600')
        s += text(22, 63, 'Public source bytes · notebook files excluded', 13, muted)
        x = 22
        for (name, count), color in zip(shown, colors):
            width = count / max(total, 1) * 456
            s += f'<rect x="{x:.2f}" y="84" width="{width:.2f}" height="16" fill="{color}"/>'
            x += width
        for i, ((name, count), color) in enumerate(zip(shown, colors)):
            x = 22 + (i % 2) * 242; y = 138 + (i // 2) * 39
            s += f'<circle cx="{x+5}" cy="{y-5}" r="5" fill="{color}"/>'
            s += text(x+18, y, f'{name} {count / max(total, 1):.1%}', 14, fg)
        s += text(22, 312, 'Forks excluded · not a proficiency rating · ' + stamp, 12, muted) + '</g></svg>'
        (ROOT / 'assets' / f'languages-mobile-{mode}.svg').write_text(s)
    return {'contributions': data['calendar']['totalContributions'], 'current_streak': current, 'longest_streak_in_window': longest, 'source_bytes': sum(data['languages'].values())}

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--snapshot', type=Path, help='Render an existing public-data snapshot offline')
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text()) if args.snapshot else fetch()
    result = render(data)
    (ROOT / 'assets' / 'public-activity.json').write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps(result))
