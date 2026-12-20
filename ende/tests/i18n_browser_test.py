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
    browser=p.chromium.launch(executable_path=browser_executable(),headless=True,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    context=browser.new_context(viewport={'width':1440,'height':1000},permissions=['microphone'])
    page=context.new_page();page.set_default_timeout(10000);errors=[];untranslated=set()
    page.on('pageerror',lambda e:errors.append(str(e)))
    def go(route):
        page.goto(origin+'/?screen='+route+'#/'+route)
        page.locator('main h1').first.wait_for()
    def choose(language):
        page.locator('#ui-language').select_option(language)
        expect(page.locator('html')).to_have_attribute('lang',language)
    def click(action):page.locator('main [data-action="'+action+'"]').first.click()
    def scan():
        for value in page.evaluate("""()=>{const result=[],w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);for(let n=w.nextNode();n;n=w.nextNode()){if(n.parentElement.closest('script,style,textarea,.course-content,[lang="en"]:not(html),[data-i18n-ignore]'))continue;if(/[а-яё]/i.test(n.nodeValue))result.push(n.nodeValue.trim())}return result}"""):
            if value:untranslated.add(value)
    go('home');choose('en')
    expect(page.locator('[data-action=continue]')).to_have_text('Start the first lesson →')
    expect(page.locator('#menu')).to_have_attribute('aria-label','Contents')
    assert page.title()=='My course · English Reactivation'
    assert page.evaluate('UI.text("Карточка 2 / 6")')=='Card 2 / 6'
    choose('uk');expect(page.locator('[data-action=continue]')).to_have_text('Почати перший урок →')
    choose('ru');expect(page.locator('[data-action=continue]')).to_have_text('Начать первый урок →')
    choose('en');page.reload();page.locator('.hero').wait_for()
    assert page.locator('#ui-language').input_value()=='en'
    lessons=[json.loads(path.read_text(encoding='utf-8')) for path in sorted((root/'content/modules').glob('*/lessons/*.json'))]
    examples={}
    for lesson in lessons:
        for section in lesson['sections']:
            for e in section['exercises']:examples.setdefault(e['component'],e)
    for route in ['home','catalog','review','progress','recordings','settings','complete/ER-M01-L01']:
        go(route);scan()
    for e in examples.values():
        go('lesson/'+e['id']);scan()
        assert page.locator('.practice-card > p.instruction').first.inner_text()==(e['instruction']['en'] if isinstance(e['instruction'],dict) else e['instruction'])
        choose('uk');assert page.locator('.practice-card > p.instruction').first.inner_text()==(e['instruction']['uk'] if isinstance(e['instruction'],dict) else e['instruction'])
        choose('en')
    go('lesson/ER-M00-L00-S01-E01');choose('en')
    expect(page.locator('.practice-card > p.instruction').first).to_have_text('This is a self-description, not an English test. You may answer in Russian; recording anything is optional.')
    choose('uk');expect(page.locator('.practice-card > p.instruction').first).to_have_text('Це самоопис, а не перевірка англійської. Можна відповідати російською, записувати нічого не обов’язково.')
    choose('ru');expect(page.locator('.practice-card > p.instruction').first).to_have_text('Это самоописание, не проверка английского. Можно отвечать по-русски, записывать ничего не обязательно.')
    # The independent recall stimulus and stored progress survive live switching.
    e=next(e for section in lessons[1]['sections'] for e in section['exercises'] if e['component']=='EX02')
    go('lesson/'+e['id']);click('hint');page.locator('.hint').wait_for()
    before=page.evaluate('(async()=>JSON.stringify(await ER.open()))()');url=page.url
    prompt=page.locator('.stimulus').inner_text()
    choose('uk');choose('en');choose('ru')
    assert page.url==url and page.locator('.stimulus').inner_text()==(e['payload']['items'][0]['stimulus']['text']['ru'] if isinstance(e['payload']['items'][0]['stimulus']['text'],dict) else prompt)
    assert page.evaluate('(async()=>JSON.stringify(await ER.open()))()')==before
    choose('en');click('check');page.locator('.answer').wait_for();scan()
    choose('uk');expect(page.locator('[data-action=recall-result]').first).to_have_text('Упевнено пригадав цільову модель')
    # A running audio element and timer are not recreated by language changes.
    go('lesson/ER-M01-L01-S03-E01')
    page.locator('audio').evaluate('(a)=>{window.savedAudio=a;return a.play()}')
    page.wait_for_function('savedAudio.currentTime>0')
    choose('en');choose('uk');assert page.evaluate('savedAudio===document.querySelector("audio")&&!savedAudio.paused')
    go('lesson/ER-M01-L01-S06-E01');click('timer-start')
    page.wait_for_function('document.querySelector("#clock").textContent!=="00:00"')
    choose('en');assert page.locator('#clock').inner_text()!='00:00'
    go('lesson/ER-M01-L01-S01-E01');click('record');page.locator('.recstatus').wait_for()
    choose('uk');expect(page.locator('.recstatus')).to_have_text('● Триває запис')
    choose('en');expect(page.locator('.recstatus')).to_have_text('● Recording')
    click('stop-record');page.locator('[data-action=save-record]').wait_for()
    choose('uk');expect(page.locator('[data-action=save-record]')).to_have_text('Зберегти запис')
    # Confirmation dialog follows the selected UI language.
    dialogs=[]
    def dismiss(dialog):dialogs.append(dialog.message);dialog.dismiss()
    page.on('dialog',dismiss);click('skip');assert dialogs[-1]=='Пропустити завдання? Це не вважається помилкою.'
    go('lesson/ER-M01-L01-S08-E01')
    score=page.locator('[data-action=rubric][data-value="scores|K01|true"]')
    score.click();expect(score).to_have_attribute('aria-pressed','true')
    choose('en');choose('uk');choose('ru');expect(score).to_have_attribute('aria-pressed','true')
    # All page shells and components fit phones and tablets in each language.
    for width in [320,390,768,1440]:
        page.set_viewport_size({'width':width,'height':900})
        for language in ['ru','en','uk']:
            choose(language)
            for route in ['home','catalog','settings','lesson/ER-M01-L01-S03-E01']:
                go(route)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,language,route)
            if width==390:
                page.screenshot(path=str(output/('language-'+language+'-mobile.png')),full_page=True)
    # The standalone build contains the switcher and translations too.
    offline=context.new_page();offline.goto((root/'standalone.html').as_uri());offline.locator('.hero').wait_for()
    offline.locator('#ui-language').select_option('uk')
    expect(offline.locator('[data-action=continue]')).to_have_text('Почати перший урок →')
    offline.reload();offline.locator('.hero').wait_for();assert offline.locator('html').get_attribute('lang')=='uk'
    # A missing/stale translation uses the actual RU source with a visible warning.
    choose('en')
    page.evaluate('''()=>{const p=document.createElement('p');p.id='fallback-fixture';p.innerHTML=UI.courseHTML({ru:'Настройки',en:'Stale English.',uk:null,$key:'test/fallback',$available:['ru']});document.querySelector('main').append(p);UI.apply()}''')
    expect(page.locator('#fallback-fixture span')).to_have_text('Настройки')
    expect(page.locator('#fallback-fixture span')).to_have_attribute('lang','ru')
    expect(page.locator('#fallback-fixture span')).to_have_attribute('title','Translation missing or outdated. Russian text is shown.')
    assert page.locator('#course-l10n-warning').is_visible()
    choose('ru');assert not page.locator('#course-l10n-warning').is_visible()
    # Storage restrictions still allow a session language choice.
    blocked=browser.new_context()
    blocked.add_init_script("Storage.prototype.getItem=()=>{throw new Error('blocked')};Storage.prototype.setItem=()=>{throw new Error('blocked')}")
    b=blocked.new_page();b.goto(origin);b.locator('.hero').wait_for();b.locator('#ui-language').select_option('en')
    expect(b.locator('[data-action=continue]')).to_have_text('Start the first lesson →')
    assert not errors,errors
    print('UNTRANSLATED_UI:',json.dumps(sorted(untranslated),ensure_ascii=False))
    assert not untranslated,untranslated
    browser.close()
    print('PASS: RU/EN/UK pages and 13 component types; persistence, inline course text/progress and fallback, live audio/timer/recording, confirmation, 320–1440px, standalone and blocked localStorage.')
