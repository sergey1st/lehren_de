"""Produce course MP3s using the same Edge Neural TTS + FFmpeg pipeline as TextLernen.
Each completed asset is saved independently; --force replaces existing files only after successful decoding.
"""
from __future__ import annotations
import argparse,asyncio,json,os,tempfile,sys,shutil,re
from pathlib import Path
import make_audio as audio
ROOT=Path(__file__).resolve().parents[1]

def atomic_json(path,obj):
 with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
  temp=Path(f.name); json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
 try: os.replace(temp,path)
 finally: temp.unlink(missing_ok=True)

def select_assets(root,lessons):
 manifest_path=root/'content/assets/manifest.json'; manifest=json.loads(manifest_path.read_text(encoding='utf-8')); seen=set(); selected=[]
 for a in manifest['entries']:
  if a['kind']!='audio':continue
  dest=(root/'public'/a['path']).resolve()
  if not dest.is_relative_to((root/'public').resolve()) or dest.suffix.lower()!='.mp3' or dest in seen:raise ValueError(f'Bad audio path: {dest}')
  seen.add(dest)
  if not lessons or a['id'].split('-')[1] in lessons:selected.append((a,dest))
 if not selected:raise ValueError('No matching assets.')
 return manifest_path,manifest,selected

async def generate(args,root=ROOT):
 root=root.resolve(); lessons={('L'+str(int(t.lstrip('Ll'))).zfill(2)) for t in args.lesson} if args.lesson else set()
 mp,manifest,selected=select_assets(root,lessons)
 plan=json.loads((root/'tools/audio-production.json').read_text(encoding='utf-8'))
 voice=audio.VOICES.get(args.voice.lower(),args.voice)
 if not voice.startswith(('en-GB-','en-US-')):raise ValueError('Choose an English British or US voice.')
 todo=[(a,p) for a,p in selected if args.force or not p.is_file() or p.stat().st_size<1000 or 'pending Edge' in a['rights']]
 print(f'Selected: {len(selected)}; to generate: {len(todo)}; default voice: {voice}; rate: {args.rate}')
 if args.dry_run:
  for a,p in todo:print(a['id'],a['transcript'])
  return
 if not todo:return
 import imageio_ffmpeg
 ff= imageio_ffmpeg.get_ffmpeg_exe()
 for i,(a,dest) in enumerate(todo,1):
  print(f'[{i}/{len(todo)}] {a["id"]}',flush=True)
  dest.parent.mkdir(parents=True,exist_ok=True)
  # Stage in the destination filesystem for atomic replacement. Prior assets remain available on a failure.
  with tempfile.TemporaryDirectory(prefix='.edge-',dir=dest.parent) as tmp:
   t=Path(tmp); pcm=t/'all.pcm'; out=t/'result.mp3'; turns=plan['multiVoice'].get(a['id'])
   if turns and args.single_voice:turns=[{'voice':voice,'text':t['text']} for t in turns]
   if not turns:turns=[{'voice':voice,'text':a['transcript']}]
   voice_ids=[]
   with pcm.open('wb') as stream:
    for j,turn in enumerate(turns):
     v=audio.VOICES.get(turn['voice'].lower(),turn['voice']);voice_ids.append(v)
     raw=t/f'{j}.raw.mp3'; dec=t/f'{j}.pcm'
     await audio.synthesize(turn['text'],raw,v,args.rate)
     audio.run_ffmpeg(ff,'-i',str(raw),'-f','s16le','-acodec','pcm_s16le','-ar',str(audio.SAMPLE_RATE),'-ac','1',str(dec))
     if dec.stat().st_size<2400:raise RuntimeError('Empty speech: '+a['id'])
     with dec.open('rb') as f:shutil.copyfileobj(f,stream)
     if j<len(turns)-1:audio.append_silence(stream,0.2)
   audio.run_ffmpeg(ff,'-f','s16le','-ar',str(audio.SAMPLE_RATE),'-ac','1','-i',str(pcm),'-c:a','libmp3lame','-b:a','96k',str(out))
   if out.stat().st_size<1000:raise RuntimeError('Empty MP3: '+a['id'])
   audio.run_ffmpeg(ff,'-i',str(out),'-f','null','-')
   # Update metadata and output together; if metadata write fails, restore previous MP3.
   backup=t/'old.mp3'
   if dest.exists():shutil.copy2(dest,backup)
   old=dict(a);oldrev=manifest['revision']
   try:
    os.replace(out,dest);a['locale']='-'.join(voice_ids[0].split('-')[:2]);a['rights']='Original course script; synthetic speech via Microsoft Edge Neural TTS ('+', '.join(dict.fromkeys(voice_ids))+', rate '+args.rate+'). Verify service terms before publication.';manifest['revision']+=1;atomic_json(mp,manifest)
   except BaseException:
    a.clear();a.update(old);manifest['revision']=oldrev
    if backup.exists():os.replace(backup,dest)
    else:dest.unlink(missing_ok=True)
    raise
 print('SUCCESS. All selected files generated or already present. Run validate.py --release before publication.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--lesson',action='append',default=[],help='L00–L40; repeat for several lessons');p.add_argument('--voice',default='ryan');p.add_argument('--rate',type=audio.speech_rate,default='-7%');p.add_argument('--single-voice',action='store_true',help='Use one voice even for L05.');p.add_argument('--force',action='store_true');p.add_argument('--dry-run',action='store_true');args=p.parse_args()
 try:asyncio.run(generate(args))
 except KeyboardInterrupt:sys.exit(130)
 except Exception as e:print('ERROR:',e,file=sys.stderr);sys.exit(1)
