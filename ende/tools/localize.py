"""Maintain inline RU/EN/UK course text. No network or translation service.

sync reuses reviewed translations; review explicitly acknowledges edited text.
Build/check warnings never prevent a Russian fallback. Invalid data still fails.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ('en', 'uk')
RUSSIAN = re.compile('[А-Яа-яЁё]')
FIELDS = {'title', 'instruction', 'goal', 'text', 'task', 'retellTask',
          'explanation', 'note', 'retry', 'transfer', 'sense', 'alt', 'label'}
PROTECTED = {'model', 'canonical', 'examples', 'alternatives', 'transcript',
             'problematicForm', 'rights'}


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, value):
    path = Path(path)
    text = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    if path.exists() and path.read_text(encoding='utf-8') == text:
        return
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(text, encoding='utf-8')
    temp.replace(path)


def fingerprint(text):
    normal = unicodedata.normalize('NFC', text.replace('\r\n', '\n'))
    return hashlib.sha256(normal.encode('utf-8')).hexdigest()


def localized(value):
    return isinstance(value, dict) and 'ru' in value


@dataclass
class Field:
    key: str
    context: str
    file: str
    container: dict | list
    member: str | int

    @property
    def value(self):
        return self.container[self.member]

    @value.setter
    def value(self, value):
        self.container[self.member] = value

    @property
    def ru(self):
        return self.value['ru'] if localized(self.value) else self.value


def fields(document, file=''):
    """Use existing IDs, not array positions, wherever the schema supplies IDs."""
    root_id = document.get('id', document.get('kind', file))

    def visit(value, selector, role, component='', eligible=False):
        if localized(value) or isinstance(value, str):
            return
        if isinstance(value, dict):
            component = value.get('component', component)
            for name, child in value.items():
                if (name in PROTECTED and not (name == 'model' and isinstance(child, dict))) or (document.get('kind') == 'prompt' and name == 'text'):
                    continue
                child_selector = selector + '/' + name
                child_role = role + '/' + name
                may_translate = name in FIELDS
                if may_translate and (localized(child) or isinstance(child, str) and RUSSIAN.search(child)):
                    yield Field(root_id + child_selector, document['kind'] + ':' + component + ':' + child_role, file, value, name)
                elif isinstance(child, (dict, list)):
                    yield from visit(child, child_selector, child_role, component, name == 'outcomes')
        elif isinstance(value, list):
            for index, child in enumerate(value):
                anchor = '@' + child['id'] if isinstance(child, dict) and 'id' in child else str(index)
                child_selector = selector + '/' + anchor
                if eligible and (localized(child) or isinstance(child, str) and RUSSIAN.search(child)):
                    yield Field(root_id + child_selector, document['kind'] + ':' + component + ':' + role + '/[]', file, value, index)
                else:
                    yield from visit(child, child_selector, role + '/[]', component)

    yield from visit(document, '', '')


def documents(root=ROOT):
    return {path: load(path) for path in sorted((root / 'content').rglob('*.json'))
            if 'schemas' not in path.relative_to(root / 'content').parts}


def registry_path(root):
    return root / 'docs/localization-state.json'


def registry(root=ROOT):
    path = registry_path(root)
    return load(path) if path.exists() else {'version': 1, 'sources': {}, 'entries': {}}


def all_fields(docs, root):
    return [field for path, doc in docs.items()
            for field in fields(doc, str(path.relative_to(root)))]


def status(field, language, state):
    value = field.value
    target = value.get(language) if localized(value) else None
    if not isinstance(target, str) or not target.strip():
        return 'missing'
    approval = state['entries'].get(field.key, {}).get('languages', {}).get(language)
    if not approval:
        return 'unreviewed'
    if approval == {'sourceHash': fingerprint(field.ru), 'targetHash': fingerprint(target)}:
        return 'ready'
    return 'stale'


def approve(field, language, state):
    entry = state['entries'].setdefault(field.key, {})
    source_hash = fingerprint(field.ru)
    state['sources'][source_hash] = field.ru
    entry.update(sourceHash=source_hash, context=field.context)
    entry.setdefault('languages', {})[language] = {
        'sourceHash': source_hash, 'targetHash': fingerprint(field.value[language])}


def sync(root=ROOT):
    docs, state = documents(root), registry(root)
    records = all_fields(docs, root)
    memory = defaultdict(set)
    # A moved outcome (without its own ID) can recover approval by exact content.
    prior = defaultdict(set)
    for entry in state['entries'].values():
        for language, approval in entry.get('languages', {}).items():
            prior[(entry.get('context'), language, approval['sourceHash'])].add(approval['targetHash'])
    changed = reused = 0
    for field in records:
        if not localized(field.value):
            field.value = {'ru': field.ru, 'en': None, 'uk': None}
            changed += 1
        for language in LANGUAGES:
            field.value.setdefault(language, None)
            target = field.value[language]
            if isinstance(target, str) and fingerprint(target) in prior[(field.context, language, fingerprint(field.ru))]:
                approve(field, language, state)
            if status(field, language, state) == 'ready':
                memory[(field.context, fingerprint(field.ru), language)].add(target)
    for field in records:
        for language in LANGUAGES:
            if status(field, language, state) == 'ready':
                continue
            old = state['entries'].get(field.key, {}).get('languages', {}).get(language, {})
            target = field.value.get(language)
            untouched = not target or old.get('targetHash') == fingerprint(target)
            choices = memory[(field.context, fingerprint(field.ru), language)]
            if untouched and len(choices) == 1:
                field.value[language] = next(iter(choices))
                approve(field, language, state)
                reused += 1
    for path, doc in docs.items():
        doc['schemaVersion'] = '1.1.0'
        if doc['kind'] == 'course':
            doc['contentVersion'] = '1.2.0'
        write(path, doc)
    write(registry_path(root), state)
    return {'wrapped': changed, 'reused': reused, 'fields': len(records)}


def issues(records, state):
    return [{'key': f.key, 'file': f.file, 'language': language,
             'status': status(f, language, state), 'ru': f.ru,
             'translation': f.value.get(language) if localized(f.value) else None,
             'previousRu': state['sources'].get(state['entries'].get(f.key, {}).get('languages', {}).get(language, {}).get('sourceHash'))}
            for f in records for language in LANGUAGES if status(f, language, state) != 'ready']


def report(items):
    groups = defaultdict(list)
    for item in items:
        groups[(item['ru'], item['language'], item['status'])].append(item)
    for (_, language, reason), group in list(groups.items())[:20]:
        first = group[0]
        print(f"WARNING {language}/{reason}: {first['file']} :: {first['key']} ({len(group)} occurrences)")
    if items:
        print(f'WARNING: {len(items)} language-field issues in {len(groups)} groups; Russian fallback remains available.')
    else:
        print('PASS: all course translations are current and reviewed.')


def compile_document(document, state, file=''):
    output = deepcopy(document)
    for field in fields(output, file):
        value = deepcopy(field.value) if localized(field.value) else {'ru': field.ru, 'en': None, 'uk': None}
        value['$key'] = field.key
        value['$available'] = ['ru'] + [lang for lang in LANGUAGES if status(field, lang, state) == 'ready']
        field.value = value
    return output


def review(root=ROOT, keys=(), languages=LANGUAGES, all_ready=False):
    docs, state = documents(root), registry(root)
    records = all_fields(docs, root)
    found = {f.key for f in records}
    if set(keys) - found:
        raise ValueError('Unknown keys: ' + ', '.join(set(keys) - found))
    count = 0
    for field in records:
        if not all_ready and field.key not in keys:
            continue
        if not localized(field.value):
            continue
        for lang in languages:
            if isinstance(field.value.get(lang), str) and field.value[lang].strip() and status(field, lang, state) != 'ready':
                approve(field, lang, state)
                count += 1
    write(registry_path(root), state)
    return count


def update_common(root, key, scope='lesson', apply=False):
    docs, state = documents(root), registry(root)
    records = all_fields(docs, root)
    source = next((f for f in records if f.key == key), None)
    if source is None or not localized(source.value):
        raise ValueError('Choose an existing localized field key.')
    old_hash = state['entries'].get(key, {}).get('sourceHash')
    if not old_hash or old_hash == fingerprint(source.ru):
        raise ValueError('Edit the representative RU text before update-common; review it afterwards.')
    peers = [f for f in records if f.key != key and f.context == source.context
             and fingerprint(f.ru) == old_hash and (scope == 'course' or f.file == source.file)]
    for field in peers:
        print(('UPDATE ' if apply else 'PREVIEW ') + field.key)
        for language in ('ru', *LANGUAGES):
            old = field.value.get(language) if localized(field.value) else field.value if language == 'ru' else None
            new = source.value.get(language)
            if old != new:
                print(f'  - {language}: {old}')
                print(f'  + {language}: {new}')
        if apply:
            field.value = deepcopy(source.value)
    if apply:
        for path, doc in docs.items():
            write(path, doc)
    return len(peers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('sync')
    check = commands.add_parser('check')
    check.add_argument('--json', action='store_true')
    reviewed = commands.add_parser('review')
    reviewed.add_argument('--key', action='append', default=[])
    reviewed.add_argument('--all-ready', action='store_true')
    reviewed.add_argument('--lang', choices=['en', 'uk', 'all'], default='all')
    common = commands.add_parser('update-common')
    common.add_argument('--key', required=True)
    common.add_argument('--scope', choices=['lesson', 'course'], default='lesson')
    common.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    if args.command == 'sync':
        print(sync(root))
    elif args.command == 'review':
        if not args.key and not args.all_ready:
            parser.error('review requires --key or --all-ready after checking the translations')
        print('Reviewed language-fields:', review(root, args.key, LANGUAGES if args.lang == 'all' else [args.lang], args.all_ready))
    elif args.command == 'update-common':
        print('Affected fields:', update_common(root, args.key, args.scope, args.apply))
    records = all_fields(documents(root), root)
    pending = issues(records, registry(root))
    if args.command == 'check' and args.json:
        print(json.dumps(pending, ensure_ascii=False, indent=2))
    else:
        report(pending)


if __name__ == '__main__':
    main()
