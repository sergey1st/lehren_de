"""Offline integration tests: fake speech source, real FFmpeg, no live TTS call."""
import argparse,asyncio,json,tempfile,unittest,shutil
from pathlib import Path
from unittest.mock import patch,AsyncMock
import regenerate_audio as app
import make_audio as audio

class AudioTest(unittest.TestCase):
 def test_resume_and_preserve(self):
  import imageio_ffmpeg
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);(root/'content/assets').mkdir(parents=True);(root/'tools').mkdir()
   mp=root/'content/assets/manifest.json';a={'id':'AU-L01-01','kind':'audio','path':'media/audio/M01/L01/au-l01-01.mp3','locale':'en-GB','transcript':'A sample sentence.','rights':'pending Edge'};mp.write_text(json.dumps({'revision':1,'entries':[a]}));(root/'tools/audio-production.json').write_text(json.dumps({'multiVoice':{}}))
   sample=root/'tone.mp3';audio.run_ffmpeg(imageio_ffmpeg.get_ffmpeg_exe(),'-f','lavfi','-i','sine=frequency=440:duration=0.25','-ar','24000','-ac','1','-c:a','libmp3lame',str(sample))
   async def fake(text,target,voice,rate): shutil.copy2(sample,target)
   args=argparse.Namespace(lesson=['L01'],voice='ryan',rate='-7%',force=False,dry_run=False,single_voice=False)
   with patch.object(audio,'synthesize',side_effect=fake) as mock:
    asyncio.run(app.generate(args,root));self.assertEqual(mock.call_count,1)
    dest=root/'public'/a['path'];before=dest.read_bytes();self.assertGreater(len(before),1000)
    asyncio.run(app.generate(args,root));self.assertEqual(mock.call_count,1)
   args.force=True
   with patch.object(audio,'synthesize',AsyncMock(side_effect=RuntimeError('network unavailable'))):
    with self.assertRaises(RuntimeError):asyncio.run(app.generate(args,root))
   self.assertEqual(dest.read_bytes(),before)
   self.assertIn('Microsoft Edge',json.loads(mp.read_text())['entries'][0]['rights'])
if __name__=='__main__':unittest.main()
