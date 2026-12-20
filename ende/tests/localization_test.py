"""Authoring and build regressions; every mutation uses a disposable directory."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import localize as L
from build import build


class LocalizationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / 'content').mkdir()
        (self.root / 'docs').mkdir()
        self.path = self.root / 'content/lesson.json'
        self.doc = {'kind': 'lesson', 'id': 'L1', 'schemaVersion': '1.1.0',
                    'outcomes': [], 'sections': [{'id': 'S1', 'exercises': [
                        {'id': 'E1', 'component': 'EX10', 'instruction': 'Ответьте вслух.',
                         'payload': {'task': 'Introduce yourself.', 'model': {
                             'model': 'I live in Bristol.', 'note': 'Это пример.'}}}]}]}
        L.write(self.path, self.doc)

    def tearDown(self):
        self.temp.cleanup()

    def records(self):
        return L.all_fields(L.documents(self.root), self.root)

    def instruction(self):
        return next(f for f in self.records() if f.key.endswith('/instruction'))

    def fill(self, key=None):
        docs = L.documents(self.root)
        for field in L.all_fields(docs, self.root):
            if key is None or field.key == key:
                field.value['en'] = 'Answer aloud.'
                field.value['uk'] = 'Дайте відповідь уголос.'
        for path, doc in docs.items():
            L.write(path, doc)

    def test_sync_wraps_russian_preserves_models_and_is_idempotent(self):
        result = L.sync(self.root)
        self.assertEqual(result['wrapped'], 2)
        migrated = L.load(self.path)
        payload = migrated['sections'][0]['exercises'][0]['payload']
        self.assertEqual(payload['task'], 'Introduce yourself.')
        self.assertEqual(payload['model']['model'], 'I live in Bristol.')
        self.assertIsNone(self.instruction().value['en'])
        previous = self.path.read_bytes()
        self.assertEqual(L.sync(self.root)['wrapped'], 0)
        self.assertEqual(self.path.read_bytes(), previous)

    def test_source_edit_invalidates_both_languages_review_is_independent(self):
        L.sync(self.root)
        key = self.instruction().key
        self.fill(key)
        L.review(self.root, keys=[key])
        self.assertEqual(L.status(self.instruction(), 'en', L.registry(self.root)), 'ready')
        doc = L.load(self.path)
        doc['sections'][0]['exercises'][0]['instruction']['ru'] = 'Ответьте коротко.'
        L.write(self.path, doc)
        for lang in L.LANGUAGES:
            self.assertEqual(L.status(self.instruction(), lang, L.registry(self.root)), 'stale')
        L.review(self.root, keys=[key], languages=['en'])
        self.assertEqual(L.status(self.instruction(), 'en', L.registry(self.root)), 'ready')
        self.assertEqual(L.status(self.instruction(), 'uk', L.registry(self.root)), 'stale')

    def test_target_edit_also_requires_review(self):
        L.sync(self.root)
        self.fill()
        L.review(self.root, all_ready=True)
        doc = L.load(self.path)
        doc['sections'][0]['exercises'][0]['instruction']['en'] = 'Answer in a phrase.'
        L.write(self.path, doc)
        field = self.instruction()
        self.assertEqual(L.status(field, 'en', L.registry(self.root)), 'stale')
        self.assertEqual(L.status(field, 'uk', L.registry(self.root)), 'ready')

    def test_new_duplicate_reuses_only_reviewed_same_context(self):
        L.sync(self.root)
        self.fill()
        L.review(self.root, all_ready=True)
        doc = L.load(self.path)
        duplicate = deepcopy(doc['sections'][0]['exercises'][0])
        duplicate.update(id='E2', instruction='Ответьте вслух.')
        doc['sections'][0]['exercises'].append(duplicate)
        L.write(self.path, doc)
        self.assertGreaterEqual(L.sync(self.root)['reused'], 2)
        field = next(f for f in self.records() if '@E2/instruction' in f.key)
        self.assertEqual(L.status(field, 'uk', L.registry(self.root)), 'ready')

    def test_new_lesson_reuses_translations_without_editing_runtime(self):
        L.sync(self.root)
        self.fill()
        L.review(self.root, all_ready=True)
        second = deepcopy(self.doc)
        second['id'] = 'L2'
        L.write(self.root / 'content/new-lesson.json', second)
        L.sync(self.root)
        for f in self.records():
            self.assertEqual(L.status(f, 'en', L.registry(self.root)), 'ready')

    def test_conflicting_reviewed_translations_are_not_guessed(self):
        L.sync(self.root)
        self.fill()
        doc = L.load(self.path)
        second = deepcopy(doc['sections'][0]['exercises'][0])
        second['id'] = 'E2'
        second['instruction']['en'] = 'Speak your answer.'
        doc['sections'][0]['exercises'].append(second)
        L.write(self.path, doc)
        L.review(self.root, all_ready=True)
        doc = L.load(self.path)
        third = deepcopy(second)
        third.update(id='E3', instruction='Ответьте вслух.')
        doc['sections'][0]['exercises'].append(third)
        L.write(self.path, doc)
        L.sync(self.root)
        f = next(f for f in self.records() if '@E3/instruction' in f.key)
        self.assertIsNone(f.value['en'])
        self.assertEqual(L.status(f, 'uk', L.registry(self.root)), 'ready')

    def test_card_ids_survive_reordering(self):
        L.sync(self.root)
        self.fill()
        L.review(self.root, all_ready=True)
        doc = L.load(self.path)
        extra = deepcopy(doc['sections'][0]['exercises'][0])
        extra['id'] = 'E2'
        doc['sections'][0]['exercises'].insert(0, extra)
        L.write(self.path, doc)
        self.assertEqual(L.status(self.instruction(), 'en', L.registry(self.root)), 'unreviewed')
        L.sync(self.root)
        for f in self.records():
            self.assertEqual(L.status(f, 'en', L.registry(self.root)), 'ready')

    def test_edited_translation_is_not_overwritten_by_sync(self):
        L.sync(self.root)
        self.fill()
        L.review(self.root, all_ready=True)
        doc = L.load(self.path)
        e = doc['sections'][0]['exercises'][0]
        extra = deepcopy(e)
        extra['id'] = 'E2'
        extra['instruction']['en'] = 'An intentional custom translation.'
        doc['sections'][0]['exercises'].append(extra)
        L.write(self.path, doc)
        L.sync(self.root)
        f = next(f for f in self.records() if '@E2/instruction' in f.key)
        self.assertEqual(f.value['en'], 'An intentional custom translation.')
        self.assertEqual(L.status(f, 'en', L.registry(self.root)), 'unreviewed')

    def test_outcome_reordering_recovers_exact_approved_content(self):
        doc = L.load(self.path)
        doc['outcomes'] = ['Первая цель.', 'Вторая цель.']
        L.write(self.path, doc)
        L.sync(self.root)
        self.fill()
        L.review(self.root, all_ready=True)
        doc = L.load(self.path)
        doc['outcomes'].reverse()
        L.write(self.path, doc)
        L.sync(self.root)
        for f in self.records():
            self.assertEqual(L.status(f, 'uk', L.registry(self.root)), 'ready')

    def test_compiler_warns_and_does_not_use_stale_translation(self):
        L.sync(self.root)
        self.fill()
        field = self.instruction()
        output = L.compile_document(L.load(self.path), L.registry(self.root))
        value = output['sections'][0]['exercises'][0]['instruction']
        self.assertEqual(value['$available'], ['ru'])
        self.assertEqual(value['ru'], field.ru)
        buffer = StringIO()
        with redirect_stdout(buffer):
            L.report(L.issues(self.records(), L.registry(self.root)))
        self.assertIn('WARNING', buffer.getvalue())
        self.assertEqual(L.load(self.path)['sections'][0]['exercises'][0]['instruction'].keys(), {'ru', 'en', 'uk'})

    def test_common_update_is_preview_by_default_and_respects_scope(self):
        L.sync(self.root)
        self.fill()
        L.review(self.root, all_ready=True)
        doc = L.load(self.path)
        extra = deepcopy(doc['sections'][0]['exercises'][0])
        extra['id'] = 'E2'
        doc['sections'][0]['exercises'].append(extra)
        L.write(self.path, doc)
        L.sync(self.root)
        doc = L.load(self.path)
        doc['sections'][0]['exercises'][0]['instruction']['ru'] = 'Новая инструкция.'
        L.write(self.path, doc)
        key = next(f.key for f in self.records() if '@E1/instruction' in f.key)
        before = self.path.read_bytes()
        with redirect_stdout(StringIO()):
            self.assertEqual(L.update_common(self.root, key), 1)
        self.assertEqual(self.path.read_bytes(), before)
        with redirect_stdout(StringIO()):
            L.update_common(self.root, key, apply=True)
        for f in self.records():
            if f.key.endswith('/instruction'):
                self.assertEqual(f.ru, 'Новая инструкция.')
                self.assertEqual(L.status(f, 'en', L.registry(self.root)), 'stale')

    def test_failed_build_preserves_existing_artifacts(self):
        (self.root / 'content/schemas').mkdir()
        actual = Path(__file__).resolve().parents[1]
        shutil.copyfile(actual / 'content/schemas/content.schema.json', self.root / 'content/schemas/content.schema.json')
        (self.root / 'src').mkdir()
        old = [self.root / 'src/content-data.js', self.root / 'standalone.html']
        for path in old:
            path.write_text('previous build', encoding='utf-8')
        with self.assertRaises(Exception), redirect_stdout(StringIO()):
            build(self.root)
        self.assertTrue(all(path.read_text(encoding='utf-8') == 'previous build' for path in old))

    def test_build_with_missing_translation_succeeds_and_marks_fallback(self):
        actual = Path(__file__).resolve().parents[1]
        self.path.unlink()  # Remove only this test's minimal fixture.
        paths = ['course.json', 'modules/M01/module.json', 'modules/M01/lessons/L01.json',
                 'lexicon/core.json', 'assets/manifest.json', 'prompts/P01-A.json']
        for relative in paths:
            value = L.load(actual / 'content' / relative)
            if value['kind'] == 'course':
                value['moduleIds'] = ['ER-M01']
            if value['kind'] == 'module':
                value['lessonIds'] = ['ER-M01-L01']
            if value['kind'] == 'lesson':
                value['sections'][0]['exercises'][0]['instruction']['uk'] = None
            if value['kind'] == 'assets':
                value['entries'] = [a for a in value['entries'] if a['id'].startswith('AU-L01-')]
                for asset in value['entries']:
                    destination = self.root / 'public' / asset['path']
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(b'isolated media fixture')
            destination = self.root / 'content' / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            L.write(destination, value)
        (self.root / 'content/schemas').mkdir()
        shutil.copyfile(actual / 'content/schemas/content.schema.json', self.root / 'content/schemas/content.schema.json')
        shutil.copyfile(actual / 'docs/localization-state.json', self.root / 'docs/localization-state.json')
        (self.root / 'src').mkdir()
        for name in ['style.css', 'i18n.js', 'app.js', 'engine.js']:
            (self.root / 'src' / name).write_text('/* fixture */', encoding='utf-8')
        shutil.copyfile(actual / 'index.html', self.root / 'index.html')
        buffer = StringIO()
        with redirect_stdout(buffer):
            build(self.root)
        self.assertIn('WARNING uk/missing', buffer.getvalue())
        text = (self.root / 'src/content-data.js').read_text(encoding='utf-8')
        data = json.loads(text.removeprefix('window.ER_CONTENT = ').rstrip(';\n'))
        value = data['lesson']['sections'][0]['exercises'][0]['instruction']
        self.assertNotIn('uk', value['$available'])
        self.assertIn('en', value['$available'])
        self.assertTrue((self.root / 'standalone.html').is_file())
        previous = (self.root / 'src/content-data.js').read_bytes()
        unregistered = L.load(self.root / 'content/modules/M01/lessons/L01.json')
        unregistered['id'] = 'ER-M01-L02'
        L.write(self.root / 'content/modules/M01/lessons/L02.json', unregistered)
        with self.assertRaisesRegex(AssertionError, 'Unregistered lesson'), redirect_stdout(StringIO()):
            build(self.root)
        self.assertEqual((self.root / 'src/content-data.js').read_bytes(), previous)

    def test_reviewed_course_translations_preserve_english_fragments(self):
        import re
        root = Path(__file__).resolve().parents[1]
        records = L.all_fields(L.documents(root), root)
        state = L.registry(root)
        seen = set()
        for field in records:
            value = field.value
            if not L.localized(value):
                continue  # Incomplete future content is allowed to build with warnings.
            signature = (value['ru'], value['en'], value['uk'])
            if signature in seen:
                continue
            seen.add(signature)
            for fragment in re.findall(r"[A-Za-z][A-Za-z0-9’'–-]*(?:[ \t]+[A-Za-z][A-Za-z0-9’'–-]*)*", value['ru']):
                if len(fragment) < 2:
                    continue
                for language in L.LANGUAGES:
                    if L.status(field, language, state) == 'ready':
                        self.assertIn(fragment, value[language], (field.key, language, fragment))


if __name__ == '__main__':
    unittest.main()
