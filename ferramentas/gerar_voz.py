"""Gera os MP3 e as legendas (assets/falas.json) a partir de ferramentas/textos_falas.json.
Requisitos (opcional, só para regenerar a voz): Python 3, ffmpeg no PATH e
   pip install piper-tts
   voz: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-pt_BR-cadu-medium.tar.bz2
        (extraia e copie pt_BR-cadu-medium.onnx e pt_BR-cadu-medium.onnx.json para ferramentas/voz/)
   Outras vozes masculinas: troque "cadu" por "faber" ou "jeff" no link e em VOZ abaixo.
Uso (na pasta ar-ipgg):  python ferramentas/gerar_voz.py
"""
import json, subprocess, re, wave, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOZ = os.environ.get("VOZ", "cadu")
MODELO = os.path.join(BASE, 'ferramentas', 'voz', f'pt_BR-{VOZ}-medium.onnx')
textos = json.load(open(os.path.join(BASE, 'ferramentas', 'textos_falas.json'), encoding='utf-8'))
saida = {}
for chave, v in textos.items():
    frases = [s.strip() for s in re.split(r'(?<=[.!?])\s+', v['fala']) if s.strip()]
    t, arquivos, legendas = 0.0, [], []
    for i, f in enumerate(frases):
        fn = os.path.join(BASE, f'_tmp_{chave}_{i}.wav')
        falado = f   # escreva siglas com letras separadas e sem acento, ex.: "I P G G"
        subprocess.run([sys.executable, '-m', 'piper', '-m', MODELO, '-f', fn, '--length-scale', '1.25', '--noise-scale', '0.6', '--volume', '0.75', '--sentence-silence', '0'],
                       input=falado.encode('utf-8'), check=True, capture_output=True)
        w = wave.open(fn); dur = w.getnframes() / w.getframerate(); w.close()
        legendas.append({'ini': round(t, 2), 'fim': round(t + dur, 2), 'texto': f.replace('I P G G', 'IPGG')})
        t += dur + 0.35; arquivos.append(fn)
    entradas = sum((['-i', a] for a in arquivos), [])
    filtro = ''.join(f'[{i}:a]apad=pad_dur=0.35[a{i}];' for i in range(len(arquivos))) + \
             ''.join(f'[a{i}]' for i in range(len(arquivos))) + f'concat=n={len(arquivos)}:v=0:a=1,highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=120:makeup=2,equalizer=f=3000:t=q:w=1.2:g=2,alimiter=limit=0.79:level=0[o]'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *entradas, '-filter_complex', filtro, '-map', '[o]',
                    '-ar', '44100', '-ac', '1', '-b:a', '128k', os.path.join(BASE, 'assets', 'audio', f'{chave}.mp3')], check=True)
    for a in arquivos: os.remove(a)
    saida[chave] = {'titulo': v['titulo'], 'audio': f'assets/audio/{chave}.mp3', 'legendas': legendas}
    print('ok', chave, round(t, 1), 's')
json.dump(saida, open(os.path.join(BASE, 'assets', 'falas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
