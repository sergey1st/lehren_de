"""Exercise the real static app in an isolated Chromium profile.

Run with `python -X utf8 tests/browser_test.py` after build.py.
Uses installed Chrome/Edge/Chromium, or ER_BROWSER_EXECUTABLE.
Screenshots are saved outside the project in the system temp directory.
"""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os
import shutil
import tempfile

from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
output = Path(tempfile.gettempdir()) / 'english-reactivation-ui'
output.mkdir(exist_ok=True)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


@contextmanager
def static_site():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(root)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}'
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def browser_executable():
    candidates = [os.environ.get('ER_BROWSER_EXECUTABLE'), shutil.which('chromium'),
                  shutil.which('google-chrome'),
                  r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                  r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
    return next((x for x in candidates if x and Path(x).is_file()), None)


with static_site() as origin, sync_playwright() as p:
    executable = browser_executable()
    browser = p.chromium.launch(
        **({'executable_path': executable} if executable else {}), headless=True,
        args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'])
    context = browser.new_context(viewport={'width': 1440, 'height': 1000},
                                  permissions=['microphone'], accept_downloads=True)
    page = context.new_page()
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def navigate(route):
        page.goto(origin + '/?screen=' + route + '#/' + route)
        page.locator('main h1').wait_for()

    def click(action, value=None):
        selector = f'main [data-action="{action}"]'
        if value is not None:
            selector += f'[data-value="{value}"]'
        page.locator(selector).first.click()

    def fits(target=page):
        assert target.evaluate('document.documentElement.scrollWidth <= innerWidth'), target.url

    navigate('home')
    page.get_by_role('button', name='Начать первый урок →').wait_for()
    assert page.locator('#sidebar').is_visible()
    assert not page.locator('#sidebar .course-outline').get_attribute('open')
    page.screenshot(path=str(output / 'home-desktop.png'), full_page=True)
    click('continue')
    page.locator('main [data-action=record]').wait_for()
    assert page.locator('body').get_attribute('class') == 'is-focus'
    assert not page.locator('#sidebar').is_visible()
    assert not page.locator('main .answer').count()  # No model before the cold attempt.
    page.screenshot(path=str(output / 'practice-desktop.png'), full_page=True)

    # Fake audio only: no user microphone or existing browser profile is used.
    click('record')
    page.locator('.recstatus').wait_for()
    page.wait_for_timeout(300)
    click('stop-record')
    page.locator('[data-action=save-record]').wait_for()
    click('save-record')
    page.get_by_role('button', name='Записать ещё', exact=True).wait_for()
    click('open-rubric')
    click('rubric', 'scores|K01|true')
    click('finish')

    # Six cold cards. Models appear only after the learner's attempt.
    print('S02: cold recall', flush=True)
    click('giveup')
    click('recall-result', 'failed|yes')
    for _ in range(5):
        click('check')
        click('recall-result', 'target|yes')

    page.locator('[data-action=retell-check]').wait_for()
    audio = page.locator('audio').first
    audio.evaluate('(a)=>a.play()')
    page.wait_for_function("document.querySelector('audio').currentTime > 0")
    assert audio.evaluate('(a)=>a.currentTime') > 0
    page.locator('[data-change=speed]').select_option('0.75')
    assert audio.evaluate('(a)=>a.playbackRate') == 0.75
    page.screenshot(path=str(output / 'listening-desktop.png'), full_page=True)
    click('transcript')
    assert "Hi, I'm Alex" in page.locator('.transcript').inner_text()
    click('retell-check')
    click('rubric', 'scores|K01|true')
    click('retell-retry')
    expect(page.locator('.transcript')).to_have_count(0)
    click('retell-transfer')
    click('finish')

    # Resume in IndexedDB after a real reload, retaining the requested hint.
    click('hint')
    hint_route = page.url
    page.reload()
    page.locator('main .hint').wait_for()
    assert page.locator('main .hint').count() == 1
    assert page.url == hint_route
    assert page.locator('#storage-status').inner_text().strip() == 'Прогресс сохранён на устройстве'
    print('S04: hint, retry, transfer, persisted resume', flush=True)
    click('check')
    click('recall-result', 'hard|yes')
    click('retry-result', 'target')
    click('transfer-result', 'target')
    for _ in range(9):
        click('check')
        click('recall-result', 'target|yes')
        click('retry-result', 'target')
        click('transfer-result', 'target')

    print('S05: selected R1 items', flush=True)
    for _ in range(3):
        click('check')
        click('recall-result', 'target|yes')
        click('retry-result', 'target')
    for _ in range(2):
        click('check')
        click('recall-result', 'target|yes')
        click('retry-result', 'target')
        click('transfer-result', 'target')

    print('S06: timer and hidden second-round plan', flush=True)
    click('timer-start')
    page.wait_for_function("document.querySelector('#clock').textContent!=='00:00'")
    click('timer-pause')
    paused = page.locator('#clock').inner_text()
    page.wait_for_timeout(300)
    assert page.locator('#clock').inner_text() == paused
    click('round-next')
    expect(page.locator('main .stimulus')).not_to_contain_text('First-round plan')
    click('round-next')
    click('finish')

    print('S07–S09: audio questions, situation, reflection, final speech', flush=True)
    for question in range(5):
        expect(page.locator('.pill')).to_have_text(f'Вопрос {question + 1} из 5')
        page.locator('audio').first.evaluate('(a)=>a.play()')
        page.wait_for_function("document.querySelector('audio').currentTime > 0")
        click('audio-check')
        click('audio-next')
    click('open-rubric')
    click('finish')
    page.locator('#prompt').wait_for()
    click('finish')
    page.locator('main .checklist').wait_for()
    click('finish')
    click('open-rubric')
    click('finish')
    page.wait_for_url(lambda url: url.endswith('#/complete/ER-M01-L01'))
    assert 'Lesson 01 completed' in page.locator('main').inner_text()
    page.screenshot(path=str(output / 'complete-desktop.png'), full_page=True)

    navigate('progress')
    assert '20/20' in page.locator('main').inner_text()
    page.screenshot(path=str(output / 'progress-desktop.png'), full_page=True)
    navigate('recordings')
    page.locator('.record-row audio').wait_for()
    recording = page.locator('.record-row audio').first
    recording.evaluate('(a)=>a.play()')
    page.wait_for_timeout(200)
    assert recording.evaluate('(a)=>a.currentTime') > 0
    with page.expect_download() as downloaded:
        page.get_by_role('link', name='Скачать', exact=True).click()
    assert downloaded.value.suggested_filename.startswith('recording-')

    # Export/import round trip in the disposable test context.
    navigate('settings')
    with page.expect_download() as downloaded:
        click('export')
    backup_path = output / 'test-progress.json'
    downloaded.value.save_as(str(backup_path))
    backup = json.loads(backup_path.read_text(encoding='utf-8'))
    assert backup['format'] == 'english-reactivation-backup'
    assert len(backup['data']['attempts']) > 0
    click('default-route', 'R3')
    expect(page.get_by_role('button', name='R3', exact=True)).to_have_attribute('aria-pressed', 'true')
    page.once('dialog', lambda d: d.accept())
    page.locator('#importfile').set_input_files(str(backup_path))
    page.wait_for_function("document.querySelector('[data-action=default-route][data-value=R1]').getAttribute('aria-pressed')==='true'")
    page.reload()
    page.locator('[data-action=export]').wait_for()
    assert page.locator('[data-action=default-route][data-value=R1]').get_attribute('aria-pressed') == 'true'
    page.screenshot(path=str(output / 'settings-desktop.png'), full_page=True)

    # Every page and component at phone, tablet and desktop widths.
    lesson = json.loads((root / 'content/modules/M01/lessons/L01.json').read_text(encoding='utf-8'))
    components = {}
    for section in lesson['sections']:
        for exercise in section['exercises']:
            components.setdefault(exercise['component'], exercise['id'])
    for width in [320, 390, 768, 1024, 1440]:
        responsive = browser.new_context(viewport={'width': width, 'height': 900})
        screen = responsive.new_page()
        screen.on('pageerror', lambda e: errors.append(str(e)))
        for route in ['home', 'review', 'progress', 'recordings', 'settings', 'complete',
                      *('lesson/' + x for x in components.values())]:
            screen.goto(origin + '/?screen=' + route + '#/' + route)
            screen.locator('main h1').wait_for()
            fits(screen)
            assert screen.locator('main').is_visible()
        screen.goto(origin + '/#/home')
        screen.locator('main .hero').wait_for()
        if width in [390, 768]:
            screen.screenshot(path=str(output / f'home-{width}.png'), full_page=True)
        if width <= 960:
            screen.locator('#menu').click()
            assert screen.locator('#sidebar').is_visible()
            assert screen.locator('main').evaluate('(m)=>m.inert')
            screen.keyboard.press('Escape')
            assert not screen.locator('#sidebar').is_visible()
            assert screen.locator('#menu').evaluate('(b)=>b===document.activeElement')
            screen.locator('#menu').click()
            screen.locator('#sidebar [data-action=section]').first.click()
            screen.locator('main .stimulus').wait_for()
            assert not screen.locator('#sidebar').is_visible()
            screen.locator('#menu').click()
            screen.locator('#nav-scrim').click(position={'x': width - 10, 'y': 20})
            assert not screen.locator('#sidebar').is_visible()
            fits(screen)
            if width == 390:
                screen.screenshot(path=str(output / 'practice-mobile.png'), full_page=True)
                screen.goto(origin + '/#/lesson/' + components['EX07'])
                screen.locator('.audio').wait_for()
                screen.screenshot(path=str(output / 'listening-mobile.png'), full_page=True)
        responsive.close()

    # Standalone file has the same UI and embedded audio, without a server.
    standalone = context.new_page()
    standalone.goto((root / 'standalone.html').as_uri())
    standalone.locator('main .hero').wait_for()
    standalone.get_by_role('button', name='Начать первый урок →').wait_for()
    standalone.goto((root / 'standalone.html').as_uri() + '#/lesson/' + components['EX07'])
    standalone.locator('audio').wait_for()
    assert standalone.locator('audio').first.get_attribute('src').startswith('data:audio/mpeg;base64,')
    assert not errors, errors
    browser.close()
    print('PASS: full R1 lesson (20/20), fake recording/playback/download, all six audio assets, '
          'speed, transcript, hints, retry/transfer, timer, optional prompt, IndexedDB reload, '
          'backup round trip, 10 component types and all pages at 320/390/768/1024/1440 px, '
          'keyboard/drawer navigation, standalone, no page errors.')
    print('Screenshots:', output)
