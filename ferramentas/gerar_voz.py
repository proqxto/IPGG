"""Gera a voz do mascote (MP3) e as legendas (assets/falas.json) a partir de assets/textos.json.

Roda sozinho no GitHub (GitHub Actions) toda vez que o admin salva os textos.
Também pode ser rodado no PC:
   Requisitos: Python 3, ffmpeg no PATH e   pip install piper-tts
   Voz: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-pt_BR-cadu-medium.tar.bz2
        (extraia e copie pt_BR-cadu-medium.onnx e pt_BR-cadu-medium.onnx.json para ferramentas/voz/)
   Uso (na pasta do site):   python ferramentas/gerar_voz.py            (só os andares que mudaram)
                             python ferramentas/gerar_voz.py --tudo     (todos)
Variáveis opcionais: VOZ_MODELO=caminho/do/modelo.onnx
"""
import json, subprocess, re, wave, os, sys, hashlib, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELO = os.environ.get('VOZ_MODELO') or os.path.join(BASE, 'ferramentas', 'voz', 'pt_BR-cadu-medium.onnx')
ARQ_TEXTOS = os.path.join(BASE, 'assets', 'textos.json')
ARQ_FALAS = os.path.join(BASE, 'assets', 'falas.json')
PARAMS = ['--length-scale', '1.25', '--noise-scale', '0.6', '--volume', '0.75', '--sentence-silence', '0']
FILTRO = 'highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=120:makeup=2,' \
         'equalizer=f=3000:t=q:w=1.2:g=2,alimiter=limit=0.79:level=0'
PAUSA = 0.35   # segundos entre frases


def aplicar_pronuncia(texto, pronuncia):
    """Troca palavras pela forma falada (ex.: IPGG -> "I P G G"), só para a voz."""
    for palavra, falar in (pronuncia or {}).items():
        palavra = palavra.strip()
        if not palavra or not falar.strip():
            continue
        texto = re.sub(r'(?<![\w])' + re.escape(palavra) + r'(?![\w])', falar, texto)
    return texto


def assinatura(andar, pronuncia):
    dados = json.dumps([andar.get('titulo'), andar.get('fala'), pronuncia, PARAMS, FILTRO], ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(dados.encode('utf-8')).hexdigest()[:12]


def gerar_andar(chave, fala, pronuncia):
    frases = [s.strip() for s in re.split(r'(?<=[.!?])\s+', fala.strip()) if s.strip()]
    if not frases:
        raise SystemExit(f'O texto do andar "{chave}" está vazio.')
    t, arquivos, legendas = 0.0, [], []
    for i, f in enumerate(frases):
        fn = os.path.join(BASE, f'_tmp_{chave}_{i}.wav')
        subprocess.run([sys.executable, '-m', 'piper', '-m', MODELO, '-f', fn, *PARAMS],
                       input=aplicar_pronuncia(f, pronuncia).encode('utf-8'), check=True, capture_output=True)
        w = wave.open(fn); dur = w.getnframes() / w.getframerate(); w.close()
        legendas.append({'ini': round(t, 2), 'fim': round(t + dur, 2), 'texto': f})
        t += dur + PAUSA; arquivos.append(fn)
    entradas = sum((['-i', a] for a in arquivos), [])
    filtro = ''.join(f'[{i}:a]apad=pad_dur={PAUSA}[a{i}];' for i in range(len(arquivos))) + \
             ''.join(f'[a{i}]' for i in range(len(arquivos))) + f'concat=n={len(arquivos)}:v=0:a=1,{FILTRO}[o]'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *entradas, '-filter_complex', filtro, '-map', '[o]',
                    '-ar', '44100', '-ac', '1', '-b:a', '128k', os.path.join(BASE, 'assets', 'audio', f'{chave}.mp3')], check=True)
    for a in arquivos:
        os.remove(a)
    return legendas, t


def main():
    tudo = '--tudo' in sys.argv
    textos = json.load(open(ARQ_TEXTOS, encoding='utf-8'))
    pronuncia = textos.get('pronuncia', {})
    falas = json.load(open(ARQ_FALAS, encoding='utf-8')) if os.path.exists(ARQ_FALAS) else {}
    mudou = False
    for chave, andar in textos['andares'].items():
        ass = assinatura(andar, pronuncia)
        atual = falas.get(chave, {})
        mp3 = os.path.join(BASE, 'assets', 'audio', f'{chave}.mp3')
        if not tudo and atual.get('assinatura') == ass and os.path.exists(mp3):
            print('igual  ', chave)
            continue
        legendas, dur = gerar_andar(chave, andar['fala'], pronuncia)
        falas[chave] = {'titulo': andar['titulo'], 'audio': f'assets/audio/{chave}.mp3', 'legendas': legendas,
                        'assinatura': ass, 'versao': time.strftime('%Y%m%d%H%M%S')}
        mudou = True
        print('gerado ', chave, round(dur, 1), 's')
    # remove andares que não existem mais nos textos
    for chave in [c for c in falas if c not in textos['andares']]:
        del falas[chave]; mudou = True
    if mudou:
        json.dump(falas, open(ARQ_FALAS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('pronto' if mudou else 'nada mudou')


if __name__ == '__main__':
    main()
