"""Run python reel.py --help for commands."""
import argparse
import asyncio
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from visuals import frame

ROOT = Path(__file__).resolve().parent
STYLE = ROOT/'style.json'

def draft(topic):
    topic = ' '.join(topic.split())
    if not 1 <= len(topic) <= 36:
        raise ValueError('Use a topic of 1 to 36 characters.')
    steps = [
        ('A quick test', f'Curious about {topic}? Try this five minute experiment.', topic),
        ('Set a goal', f'Pick one small task where {topic} could help.', 'ONE TASK'),
        ('Go first', 'Do it your usual way. Time it and save the result.', 'BASELINE'),
        ('Change one thing', f'Now try {topic} on exactly the same task.', topic),
        ('Compare', 'Which attempt took less time? Which needed more corrections?', 'TIME + ERRORS'),
        ('Your verdict', 'Repeat tomorrow with a harder example. Does your verdict change?', 'TRY AGAIN')]
    return dict(topic=topic, scenes=[dict(start=i*5,end=i*5+5,title=t,line=l,keyword=k)
                                   for i,(t,l,k) in enumerate(steps)])

def validate(p):
    if len(p['scenes'])!=6:
        raise ValueError('Use six scenes.')
    for i,row in enumerate(p['scenes']):
        if (row['start'],row['end'])!=(5*i,5*i+5):
            raise ValueError('Each scene needs its own consecutive 5 second slot.')
        for key,limit in [('title',26),('line',90),('keyword',36)]:
            value=row.get(key,'X' if key=='keyword' else '')
            if not value.strip() or len(value)>limit or '\n' in value:
                raise ValueError(f'Scene {i+1}: use 1 to {limit} characters for {key}.')

def captions(p):
    def stamp(t):
        return f'00:00:{t:02},000'
    return ''.join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['line']}\n\n"
                   for i,r in enumerate(p['scenes'],1))

def ff(*args):
    subprocess.run(['ffmpeg','-v','error','-y',*args],check=True)

def narrate(p,engine,voice,out):
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        with wave.open(str(folder/'mix.wav'),'wb') as mix:
            mix.setparams((1,2,24000,0,'NONE','NONE'))
            for i,row in enumerate(p['scenes']):
                src=folder/'source.wav'
                if engine=='edge':
                    import edge_tts
                    src=folder/'source.mp3'
                    asyncio.run(edge_tts.Communicate(row['line'],voice).save(str(src)))
                else:
                    import os
                    env=dict(os.environ,REEL_LINE=row['line'],REEL_WAV=str(src))
                    script="""$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$v=New-Object System.Speech.Synthesis.SpeechSynthesizer
$v.SetOutputToWaveFile($env:REEL_WAV)
$v.Speak($env:REEL_LINE)
$v.Dispose()"""
                    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],
                                   env=env,check=True)
                raw=folder/'raw.wav'
                ff('-i',src,'-ac','1','-ar','24000',raw)
                with wave.open(str(raw)) as f:
                    speed=max(1,f.getnframes()/24000/4.65)
                if speed>1.55:
                    raise ValueError(f'Shorten narration for scene {i+1}.')
                slot=folder/'slot.wav'
                ff('-i',raw,'-af',f'atempo={speed},adelay=120,apad','-t','5',slot)
                with wave.open(str(slot)) as f:
                    mix.writeframes(f.readframes(120000))
        shutil.copyfile(folder/'mix.wav',out)

def encode(p,style,audio,out,preview):
    width,fps=(360,12) if preview else (1080,30)
    tmp=out.with_suffix('.part.mp4')
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{width}x{width*16//9}','-r',str(fps),'-i','-','-i',str(audio),
         '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
         '-c:a','aac','-b:a','128k','-movflags','+faststart','-t','30',str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i,row in enumerate(p['scenes']):
            print(f"Scene {i+1}/6: {row['title']}",flush=True)
            for j in range(5*fps):
                proc.stdin.write(frame(row,i,j/(5*fps),style,width).tobytes())
    if proc.returncode:
        raise RuntimeError('FFmpeg encoding failed. Check libx264 and AAC.')
    tmp.replace(out)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['new','preview','render','whisper','doctor'])
    parser.add_argument('folder',nargs='?',type=Path,default=Path('work'))
    parser.add_argument('--topic')
    parser.add_argument('--model',help='Optional installed Ollama model')
    parser.add_argument('--engine',choices=['windows','edge','recorded'],default='windows')
    parser.add_argument('--voice',default='en-IN-NeerjaNeural')
    args=parser.parse_args()
    folder=args.folder
    project=folder/'project.json'
    if args.action=='doctor':
        for tool in ['ffmpeg','ffprobe','powershell.exe','node','npx','whisper','edge-tts']:
            print(tool,shutil.which(tool) or 'missing')
        return
    if args.action=='new':
        plan=draft(args.topic or input('Short technology topic: '))
        if args.model:
            from writer import generate
            plan['scenes']=generate(plan['topic'],args.model)
        validate(plan)
        folder.mkdir(parents=True,exist_ok=True)
        with project.open('x',encoding='utf8') as f:
            json.dump(plan,f,indent=2,ensure_ascii=False)
        print('Review and edit',project)
        return
    plan=json.loads(project.read_text(encoding='utf-8-sig'))
    validate(plan)
    dest=folder/'export'
    dest.mkdir(exist_ok=True)
    audio=dest/'narration.wav'
    receipt=dest/'.preview'
    def fingerprint():
        return hashlib.sha256(project.read_bytes()+STYLE.read_bytes()+audio.read_bytes()).hexdigest()
    if args.action=='whisper':
        subprocess.run([sys.executable,'-m','whisper',str(audio),'--model','tiny.en',
                        '--fp16','False','--output_format','srt','--output_dir',str(dest)],check=True)
        return
    preview=args.action=='preview'
    if preview:
        receipt.unlink(missing_ok=True)
        if args.engine=='recorded':
            source=folder/'voice.wav'
            with wave.open(str(source)) as f:
                if abs(f.getnframes()/f.getframerate()-30)>.01:
                    raise ValueError('Provide a 30 second PCM WAV.')
            shutil.copyfile(source,audio)
        else:
            narrate(plan,args.engine,args.voice,audio)
    elif not receipt.exists() or receipt.read_text()!=fingerprint():
        raise ValueError('Generate and review a fresh preview first.')
    (dest/'captions.srt').write_text(captions(plan),encoding='utf8')
    out=dest/('preview.mp4' if preview else 'reel.mp4')
    encode(plan,json.loads(STYLE.read_text(encoding='utf-8-sig')),audio,out,preview)
    if preview:
        receipt.write_text(fingerprint())
    print('Ready:',out)

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        sys.exit(f'{type(error).__name__}: {error}')
