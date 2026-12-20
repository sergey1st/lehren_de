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
import sys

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
    browser=p.chromium.launch(executable_path=browser_executable(),headless=True)
    context=browser.new_context(viewport={'width':390,'height':844})
    page=context.new_page();page.set_default_timeout(10000);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    lessons=[json.loads(path.read_text(encoding='utf-8')) for path in sorted((root/'content/modules').glob('*/lessons/*.json'))]
    page.goto(origin)
    page.locator('.hero').wait_for()
    assert page.locator('.module-group').count()==9
    def route(e):
        page.evaluate('(id)=>location.hash="/lesson/"+id',e['id'])
        page.locator('[data-exercise-id="'+e['id']+'"]').wait_for()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),e['id']
    def click(action):
        page.locator('main [data-action="'+action+'"]').first.click()
    examples={}
    for l in lessons:
        if '--interactions-only' not in sys.argv:
            page.goto(origin+'/?lesson='+l['id']+'#/home/'+l['id'])
            page.locator('.current-lesson h2').wait_for()
            assert page.locator('.current-lesson h2').inner_text()==l['title']
        for section in l['sections']:
            for e in section['exercises']:
                examples.setdefault(e['component'],e)
                if '--interactions-only' not in sys.argv:route(e)
        if '--interactions-only' not in sys.argv:print(l['id']+' render PASS',flush=True)
    page.goto(origin+'/?fresh=1#/home/ER-M01-L02')
    page.locator('.hero').wait_for()
    page.screenshot(path=str(output/'course-mobile.png'),full_page=True)
    route(examples['EX06']);page.locator('.practice-image img').wait_for()
    assert page.locator('.practice-image img').evaluate('(i)=>i.complete&&i.naturalWidth>0')
    click('image-alt');page.locator('.practice-image .transcript').wait_for()
    page.screenshot(path=str(output/'image-mobile.png'),full_page=True)
    click('open-rubric');click('finish');page.wait_for_url(lambda u:not u.endswith(examples['EX06']['id']))
    route(examples['EX09'])
    assert not page.locator('[data-action=dialogue-next]').count()
    click('dialogue-answer');page.locator('[data-action=dialogue-next]').first.click()
    page.wait_for_function("document.querySelector('audio').dataset.audio.endsWith('11')")
    click('dialogue-answer');page.locator('[data-action=dialogue-next]').first.click()
    page.wait_for_function("document.querySelector('audio').dataset.audio.endsWith('13')")
    click('dialogue-answer');page.locator('[data-action=dialogue-next]').first.click()
    page.locator('.rubric').wait_for();click('finish');page.wait_for_url(lambda u:not u.endswith(examples['EX09']['id']))
    route(examples['EX11']);wrong=page.locator('.stimulus').inner_text();click('interference-check')
    page.locator('.answer').wait_for();assert wrong not in page.locator('main').inner_text()
    page.locator('[data-action=recall-result]').first.click()
    page.locator('[data-action=retry-result]').first.click()
    page.locator('[data-action=transfer-result]').first.click();expect(page.locator('.pill')).to_contain_text('2 / 2')
    l00=lessons[0];probe=l00['sections'][2]['exercises'][0];route(probe)
    before=page.evaluate('(async()=>Object.keys((await ER.open()).lexical).length)()')
    click('check');expect(page.locator('.pill')).to_contain_text('2 / 30')
    assert not page.locator('.answer').count()
    page.reload();page.locator('.pill').wait_for();expect(page.locator('.pill')).to_contain_text('2 / 30')
    assert page.evaluate('(async()=>Object.keys((await ER.open()).lexical).length)()')==before
    final=lessons[-1];route(final['sections'][2]['exercises'][0]);click('retell-check')
    page.locator('.rubric').wait_for();assert not page.locator('.transcript,.answer').count()
    # Finish L40 in a disposable fixture, leaving old L01 history intact.
    page.evaluate("""async (lesson)=>{const s=await ER.open();for(const section of lesson.sections)for(const e of section.exercises)s.exercises[e.id]={status:'completed'};const last=lesson.sections.at(-1).exercises[0];delete s.exercises[last.id];s.reviews.TEST={targetId:'TEST',dueAt:'2000-01-01',immediateAt:0};await ER.save(s)}""",final)
    page.goto(origin+'/?finalfixture=1#/lesson/'+final['sections'][-1]['exercises'][0]['id']);page.locator('[data-action=open-rubric]').wait_for()
    click('open-rubric');click('finish');page.get_by_text('Курс завершён',exact=True).wait_for()
    assert page.evaluate('ER.due({courseCompletedAt:"done",reviews:{}}).length')==0
    assert page.evaluate('(async()=>Boolean((await ER.open()).courseCompletedAt))()')
    # All optional prompts resolve to their own lesson.
    for l in lessons:
        for section in l['sections']:
            for e in section['exercises']:
                if e['component']=='EX13':
                    route(e);expected=json.loads((root/'content/prompts'/(e['payload']['promptId']+'.json')).read_text(encoding='utf-8'));assert page.locator('#prompt').input_value()==expected['text']
    page.goto(origin+'/?catalog=1#/catalog');page.locator('#course-catalog').wait_for();assert page.locator('.module-group').count()==9
    assert not errors,errors
    browser.close()
    print('PASS: '+('focused interactions; ' if '--interactions-only' in sys.argv else 'all 41 lesson overviews and 782 exercise screens at 390px; ')+'images, branching, correction, assessment deferral, reload, per-lesson prompts and final queue stop.')
