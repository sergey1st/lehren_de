"""Validate and bundle the static course, with visible RU translation fallback."""
import base64
from copy import deepcopy
import json
from pathlib import Path
from tools import localize
from validate import validate


def build(root=Path(__file__).resolve().parent):
    root=Path(root)
    validate(root)
    source=localize.documents(root)
    state=localize.registry(root)
    localize.report(localize.issues(localize.all_fields(source,root),state))
    compiled={path:localize.compile_document(doc,state,str(path.relative_to(root))) for path,doc in source.items()}
    read=lambda p:compiled[root/p]
    course=read('content/course.json')
    modules=[read('content/modules/'+mid.removeprefix('ER-')+'/module.json') for mid in course['moduleIds']]
    lessons=[read('content/modules/'+m['id'].removeprefix('ER-')+'/lessons/'+lid.split('-')[-1]+'.json') for m in modules for lid in m['lessonIds']]
    prompts=[compiled[p] for p in sorted(compiled) if p.parent==root/'content/prompts']
    initial=next((l for l in lessons if l['id']=='ER-M01-L01'),lessons[0])
    data=dict(course=course,modules=modules,lessons=lessons,prompts=prompts,
              module=next(m for m in modules if m['id']==initial['moduleId']),lesson=initial,
              prompt=next((p for p in prompts if p['id']=='P01-A'),prompts[0] if prompts else None),
              lexicon=read('content/lexicon/core.json'),assets=read('content/assets/manifest.json'))
    def script(value):
        return 'window.ER_CONTENT = '+json.dumps(value,ensure_ascii=False).replace('</','<\\/')+';\n'
    bundle=script(data)
    offline=deepcopy(data)
    for asset in offline['assets']['entries']:
        path=root/'public'/asset['path']
        mime='audio/mpeg' if asset['kind']=='audio' else 'image/svg+xml'
        asset['embedded']='data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
    html=(root/'index.html').read_text(encoding='utf-8')
    html=html.replace('<link rel="stylesheet" href="src/style.css">','<style>'+(root/'src/style.css').read_text(encoding='utf-8')+'</style>')
    for name in ['i18n.js','content-data.js','engine.js','app.js']:
        src=script(offline) if name=='content-data.js' else (root/'src'/name).read_text(encoding='utf-8')
        html=html.replace('<script src="src/'+name+'"></script>','<script>'+src+'</script>')
    # Prepare both outputs completely before replacing either published artifact.
    outputs=[(root/'src/content-data.js',bundle),(root/'standalone.html',html)]
    temporary=[]
    try:
        for path,text in outputs:
            temp=path.with_suffix(path.suffix+'.tmp');temporary.append((temp,path))
            temp.write_text(text,encoding='utf-8')
        for temp,path in temporary:temp.replace(path)
    finally:
        for temp,_ in temporary:
            if temp.exists():temp.unlink()
    print(f'Built {len(modules)} modules, {len(lessons)} lessons, {len(prompts)} prompts, {len(data["assets"]["entries"])} assets.')


if __name__=='__main__':
    build()
