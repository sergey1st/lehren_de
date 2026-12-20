"""Validate every course document and all cross-document references."""
from pathlib import Path
import json
from jsonschema import Draft202012Validator
def validate(root=Path(__file__).parent):
    R=Path(root)
    C=R/'content'
    schema=json.loads((C/'schemas/content.schema.json').read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    v=Draft202012Validator(schema)
    docs=[json.loads(p.read_text(encoding='utf-8')) for p in C.rglob('*.json') if p.name!='content.schema.json']
    for d in docs:v.validate(d)
    byid={d['id']:d for d in docs if 'id' in d}
    course=next(d for d in docs if d['kind']=='course')
    modules=[byid[x] for x in course['moduleIds']]
    lessons=[byid[x] for m in modules for x in m['lessonIds']]
    assert modules and lessons, 'Course must declare modules and lessons'
    assert {d['id'] for d in docs if d['kind']=='module'}==set(course['moduleIds']), 'Unregistered module: add it to course.moduleIds'
    assert {d['id'] for d in docs if d['kind']=='lesson'}=={l['id'] for l in lessons}, 'Unregistered lesson: add it to its module.lessonIds'
    lex=next(d for d in docs if d['kind']=='lexicon')['entries']
    assets=next(d for d in docs if d['kind']=='assets')['entries']
    lexids={x['id'] for x in lex}; amap={x['id']:x for x in assets}
    exercises={e['id']:e for l in lessons for s in l['sections'] for e in s['exercises']}
    ids=[d['id'] for d in docs if 'id' in d]+[s['id'] for l in lessons for s in l['sections']]+[e['id'] for l in lessons for s in l['sections'] for e in s['exercises']]+list(lexids)+list(amap)
    assert len(ids)==len(set(ids)), 'Duplicate global IDs'
    for m in modules:
     for lid in m['lessonIds']:assert byid[lid]['moduleId']==m['id']
    for l in lessons:
     assert sum(s['durationMinutes'] for s in l['sections'])==l['durationMinutes']
     for s in l['sections']:
      for e in s['exercises']:
       assert e['id'].startswith(s['id']+'-E')
       for route in e.get('routes',{}).values():
        if 'itemIds' in route:assert set(route['itemIds'])<={i['id'] for i in e['payload'].get('items',[])}
       if e['component']=='EX09':
        nodes={n['id'] for n in e['payload']['nodes']};assert e['payload']['startNodeId'] in nodes
        for n in e['payload']['nodes']:
         for choice in n.get('choices',[]):assert choice['nextId'] in nodes
         if 'nextId' in n:assert n['nextId'] in nodes
    refs=set()
    def visit(x):
     if isinstance(x,dict):
      for k,a in x.items():
       if k=='targetIds':assert set(a)<=lexids,(k,a)
       if k in ('audioId','imageId','assetId'):
        assert a in amap,a;refs.add(a)
       if k=='promptId':assert a in byid and byid[a]['kind']=='prompt'
       if k in ('assessedExerciseIds','coversExerciseIds','fallbackExerciseIds','returnExerciseIds'):assert set(a)<=set(exercises),(k,a)
       visit(a)
     elif isinstance(x,list):
      for a in x:visit(a)
    for d in docs:visit(d)
    for a in assets:
     p=(R/'public'/a['path']).resolve();assert p.is_relative_to((R/'public').resolve()) and p.is_file(),a['id']
    for prompt in [d for d in docs if d['kind']=='prompt']:
     assert set(prompt['coversExerciseIds'])==set(prompt['fallbackExerciseIds'])
     assert all(exercises[x]['mode']!='assessment' for x in prompt['coversExerciseIds'])
    print(f'PASS: {len(modules)} modules, {len(lessons)} lessons, {len(exercises)} exercises, {len(lex)} lexical entries, {len(assets)} assets; schema, IDs, references, routes, dialogues and prompt boundaries.')

if __name__=='__main__':
    validate()
