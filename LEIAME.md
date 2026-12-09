# AR IPGG — Mascote em Realidade Aumentada

O paciente lê o QR Code, toca em **"Toque para começar"** e aponta a câmera para a placa do andar.
Quando a placa é reconhecida, o mascote aparece **fixo na tela**, grande, e fala sobre o andar com legenda.
Ele se mexe: respira, balança a cabeça, gesticula com o braço, pisca e mexe a boca junto com a voz.
Depois disso o celular pode se mexer à vontade: o mascote e a fala continuam. Para trocar de andar,
basta apontar para outra placa.

Funciona no navegador (Chrome, Safari, Edge, Samsung Internet) em celular, tablet e PC com câmera.
Não precisa instalar app. O site é **100% estático** (HTML + JS): não usa PHP nem MySQL.

## Estrutura

```
ar-ipgg/
├── index.html            ← página da realidade aumentada (é o endereço do QR Code)
├── placas.html           ← placas A4 para imprimir, com o QR Code gerado automaticamente
├── compilar.html         ← gera o targets.mind de novo (só se a arte das placas mudar)
├── .htaccess             ← tipos MIME para Apache
├── assets/
│   ├── alvos/            ← terreo.png, andar1.png, andar2.png, andar3.png + targets.mind
│   ├── mascote/          ← camadas: corpo, cabeca, braco, boca, olhos (PNG)
│   ├── audio/            ← terreo.mp3, andar1.mp3, andar2.mp3, andar3.mp3
│   ├── falas.json        ← título, áudio e legendas (com tempo) de cada andar
│   ├── lib/              ← A-Frame 1.5, MindAR 1.2.5, gerador de QR (tudo local, sem CDN)
│   └── compilador/       ← compilador do MindAR (usado só pelo compilar.html)
└── ferramentas/          ← scripts opcionais (Python) para regenerar placas e voz
```

## Publicação: HTTPS é obrigatório

O navegador **só libera a câmera em endereço `https://`** (ou em `localhost`).

- **OneDrive/SharePoint não serve**: eles baixam o arquivo em vez de abrir a página como site.
- **Opção recomendada (dentro e fora do instituto):** hospedar num endereço público com HTTPS.
  - No Apache de vocês: um subdomínio apontado para o servidor + certificado gratuito Let's Encrypt
    (no Windows, use o *win-acme*). Basta copiar a pasta `ar-ipgg` para o `htdocs`.
  - Ou num serviço gratuito de site estático (GitHub Pages, Netlify, Cloudflare Pages): é só enviar a pasta.
- **Somente rede interna:** o certificado precisa ser **confiável para o celular do paciente**.
  Certificado autoassinado ou da CA do AD funciona nos PCs do domínio, mas não nos celulares.

Teste local no PC: `http://localhost/ar-ipgg/` no Laragon funciona com a webcam, porque localhost é considerado seguro.

## Placas

1. Abra `https://SEU-ENDERECO/ar-ipgg/placas.html` (assim o QR já sai com o endereço certo,
   ou digite o endereço na barra azul e clique em **Atualizar QR Code**).
2. Clique em **Imprimir**: são 4 folhas A4 (Térreo, 1º, 2º e 3º).
3. Imprima em **papel fosco** (brilho atrapalha a câmera), sem "ajustar à página" e sem cortar a imagem colorida.
4. Fixe na altura dos olhos, em local bem iluminado, sem reflexo de lâmpada.

> A imagem colorida é o "alvo" que a câmera reconhece. **Não altere** a imagem impressa
> (nem cubra com adesivo ou fita). Se mudar a arte, rode o `compilar.html` de novo.

## Como trocar a fala de um andar

**Opção A: gravar uma voz humana (recomendado para ficar mais natural)**
1. Grave o MP3 e substitua `assets/audio/andarX.mp3` (mantenha o nome).
2. Em `assets/falas.json`, ajuste as legendas: cada frase tem `ini` e `fim` em segundos.

**Opção B: gerar a voz sintética de novo**
1. Edite o texto em `ferramentas/textos_falas.json` (escreva siglas com letras separadas e sem acento, ex.: "I P G G"; na legenda aparece "IPGG").
2. Rode `python ferramentas/gerar_voz.py` (veja os requisitos no começo do script).
   Ele recria os MP3 e o `assets/falas.json` com as legendas já sincronizadas.

## Como trocar a arte das placas

1. Edite `ferramentas/gerar_alvos.py` (cores, textos, posição do logo) e rode `python ferramentas/gerar_alvos.py`,
   ou substitua os PNG em `assets/alvos/` por artes próprias (quadradas, cheias de detalhes e diferentes entre si).
2. Abra `compilar.html` pelo servidor, clique em **Compilar** e salve o `targets.mind` baixado em `assets/alvos/`.

Dica: o alvo precisa de **muitos detalhes e contraste**. Fundo liso ou só o logo não é reconhecido bem.
Também evite repetir o mesmo desenho grande em placas diferentes, para a câmera não confundir os andares.

## Ajustes rápidos (no `index.html`, no início do script)

| Ajuste | Onde |
|---|---|
| Tamanho do mascote | em `desenhar()`: `innerWidth * 0.95` (largura máxima) e `const topo = 44` (espaço no alto) |
| Tempo para trocar de andar | `setTimeout(..., 700)` em `aoEncontrar` |
| Velocidade do aceno do braço | `Math.sin(s * 4.2) * 11` no `tick` |

## Como funciona

- **MindAR** reconhece as 4 placas (um único `targets.mind`) e diz qual delas está na câmera.
- O mascote é desenhado num **canvas fixo sobre a câmera**, montado em camadas com pontos de giro
  (cotovelo, pescoço, boca) e animado por código: respiração, cabeça, braço, piscadas e boca.
  A placa serve só para identificar o andar.
- A boca abre de acordo com o **volume real do áudio** (Web Audio API), então acompanha a fala.
- Se a câmera perder a placa, o mascote e a fala continuam. Só troca de andar se outra placa
  ficar na câmera por 0,7 s, para evitar trocas por engano.

Voz sintética gerada com Piper TTS (voz pt-BR "cadu", qualidade média, 44,1 kHz). Para trocar de voz, rode por exemplo `VOZ=faber python ferramentas/gerar_voz.py`.
Bibliotecas: A-Frame (MIT), MindAR (MIT), qrcode-generator (MIT).
