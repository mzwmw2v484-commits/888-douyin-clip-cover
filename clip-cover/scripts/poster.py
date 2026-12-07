"""Render the established portrait poster templates using a local cover plan."""
import argparse
import json
from pathlib import Path

from cover_layout import ASSETS, render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('style', choices=['orange-blue-poster', 'spring-mountains', 'warm-live'])
    parser.add_argument('plan', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding='utf-8'))
    style = ASSETS / (args.style + '.json')
    if args.style == 'spring-mountains':
        frame = ASSETS / 'spring-mountains.jpg'
    else:
        frame = args.plan.parent / plan['frame']
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(frame, '\n'.join(plan['title']), args.output, style_path=style,
           position=plan.get('position'), focus=plan.get('focus', [.5, .35]),
           subject=plan.get('subject'), subtitle=plan.get('label', ''),
           caption=plan.get('caption', ''))


if __name__ == '__main__':
    main()
