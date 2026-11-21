"""Write release notes for a tag: which icons were added, redrawn, promoted, renamed away or removed.

Usage: python3 -I tools/release_notes.py v0.2.0 [previous-tag]
With no previous tag it uses the tag before this one, or treats the release as the first.
Prints Markdown. Also warns about removals, because an icon name is part of the packages' API.
"""
import json
import subprocess
import sys


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, text=True, check=True).stdout


def meta_at(ref):
    try:
        data = json.loads(git('show', f'{ref}:icons.json'))
    except subprocess.CalledProcessError:
        return {}
    return {i['name']: i for i in data['icons']}


def svg_at(ref):
    try:
        out = git('ls-tree', '-r', ref, '--', 'svg/')
    except subprocess.CalledProcessError:
        return {}
    files = {}
    for line in out.splitlines():
        info, path = line.split('\t', 1)
        if path.endswith('.svg'):
            files[path[4:-4]] = info.split()[2]  # blob hash
    return files


def previous_tag(tag):
    try:
        return git('describe', '--tags', '--abbrev=0', f'{tag}^').strip()
    except subprocess.CalledProcessError:
        return None


def main():
    tag = sys.argv[1]
    prev = sys.argv[2] if len(sys.argv) > 2 else previous_tag(tag)
    new_meta, new_svg = meta_at(tag), svg_at(tag)
    counts = {}
    for i in new_meta.values():
        counts[i['status']] = counts.get(i['status'], 0) + 1
    lines = [f'## Opal Icons {tag}', '',
             f'{len(new_meta)} icons: {counts.get("set", 0)} reviewed, {counts.get("draft", 0)} drafts, {counts.get("mockup", 0)} from mockups.', '']
    if not prev:
        lines += ['First release.', '']
    else:
        old_meta, old_svg = meta_at(prev), svg_at(prev)
        added = sorted(set(new_meta) - set(old_meta))
        removed = sorted(set(old_meta) - set(new_meta))
        redrawn = sorted(n for n in new_meta if n in old_svg and n in new_svg and old_svg[n] != new_svg[n])
        promoted = sorted(n for n in new_meta if n in old_meta and old_meta[n]['status'] != 'set' and new_meta[n]['status'] == 'set')
        lines.append(f'Changes since {prev}:')
        lines.append('')
        for title, names in (('Added', added), ('Promoted to the reviewed set', promoted), ('Redrawn', redrawn), ('Removed', removed)):
            if names:
                lines.append(f'**{title} ({len(names)}):** ' + ', '.join(f'`{n}`' for n in names))
                lines.append('')
        if not any((added, removed, redrawn, promoted)):
            lines += ['No icon changes.', '']
        if removed:
            lines += ['> Removed icons break imports of those names (React `…Icon` components, Svelte `…Icon` data, Swift `OpalIcon` members). '
                      'This release should be a major version.', '']
    lines += ['Install: `@perez-studio/opal-icons-react` or `@perez-studio/opal-icons-svelte` from GitHub Packages, '
              f'or the Swift package at this tag. `opal-icons-svg-{tag}.zip` below has the SVG files and sprite.', '']
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
