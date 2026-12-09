# Mascote do IPGG em Realidade Aumentada

O paciente lê o QR Code da placa, toca em **"Toque para começar"** e aponta a câmera para a placa
colorida do andar. A câmera reconhece qual andar é, e o mascote aparece **fixo na tela, sobre a imagem
da câmera**, falando sobre o andar com legenda. Ele respira, balança a cabeça, gesticula com o braço,
pisca e mexe a boca junto com a voz. Depois disso o celular pode se mexer à vontade; para trocar de
andar, basta apontar para outra placa.

Site **100% estático** (HTML + JS): não usa PHP nem MySQL.

## Publicação (HTTPS sem precisar instalar certificado)

O navegador só libera a câmera em `https://`. A forma mais simples, que funciona **fora da rede do
instituto** (4G ou qualquer Wi-Fi), é publicar num serviço de site estático gratuito, que já entrega
o HTTPS pronto:

**Netlify Drop**
1. Descompacte o zip.
2. Abra https://app.netlify.com/drop e arraste a **pasta `ar-ipgg`** para a página.
3. Em segundos você recebe um endereço `https://nome-aleatorio.netlify.app`. Crie uma conta gratuita
   para manter o site e trocar o nome (ex.: `mascote-ipgg`).
4. Para atualizar, arraste a pasta de novo na página do site (aba **Deploys**).

(O GitHub Pages também serve: crie um repositório público, envie os arquivos e ative o Pages.)

**Sem HTTPS (servidor interno em http://):** a página continua funcionando, mas sem câmera: o paciente
toca em "Toque para começar" e escolhe o andar em botões coloridos. O mascote fala do mesmo jeito.

## Placas

1. Abra `https://SEU-SITE/placas.html` (assim o QR já sai com o endereço certo,
   ou digite o endereço na barra azul e clique em **Atualizar QR Code**).
2. Clique em **Imprimir**: são 4 folhas A4 (Térreo azul, 1º verde, 2º vermelho, 3º amarelo).
3. Imprima em **papel fosco** (brilho atrapalha a câmera), sem "ajustar à página" e sem cortar a imagem colorida.
4. Fixe na altura dos olhos, em local bem iluminado, sem reflexo de lâmpada.

> A imagem colorida é o "alvo" que a câmera reconhece. **Não altere** a imagem impressa.
> Se mudar a arte, rode o `compilar.html` de novo.

## Estrutura

```
ar-ipgg/
├── index.html            ← página do mascote (é o endereço do QR Code)
├── placas.html           ← placas A4 para imprimir, com o QR Code
├── compilar.html         ← gera o targets.mind de novo (só se a arte das placas mudar)
├── admin/index.html      ← tela de admin para trocar as falas
├── .github/workflows/    ← automação do GitHub que gera a voz
├── assets/
│   ├── alvos/            ← terreo/andar1/andar2/andar3.png (placas), *_fundo.png (estampas) e targets.mind
│   ├── mascote/          ← camadas: corpo, cabeca, braco, boca, olhos
│   ├── audio/            ← terreo.mp3, andar1.mp3, andar2.mp3, andar3.mp3
│   ├── textos.json       ← textos e tabela de pronúncia (editados pelo admin)
│   ├── falas.json        ← gerado: título, áudio e legendas (com tempo) de cada andar
│   ├── lib/              ← A-Frame 1.5, MindAR 1.2.5, gerador de QR (tudo local, sem CDN)
│   └── compilador/       ← compilador do MindAR (usado só pelo compilar.html)
└── ferramentas/          ← scripts opcionais (Python) para regenerar placas e voz
```

## Tela de admin (trocar as falas)

Endereço: `https://SEU-SITE/admin/`

1. Edite o **nome do andar** e o **texto que o mascote fala**. O botão **🔈 Prévia rápida** lê o texto com a voz
   do próprio navegador, só para conferir (não é a voz do Cadu).
2. Na tabela **Pronúncia**, cadastre siglas que a voz fala errado (ex.: `IPGG` → `I P G G`). Nos textos você
   escreve normal, e a legenda mostra o texto original.
3. Clique em **💾 Salvar e gerar a voz**. O admin salva o `assets/textos.json` no GitHub e uma automação
   gratuita do GitHub (GitHub Actions) gera a voz do Cadu, com o mesmo tratamento de áudio, e publica no site.
   Leva de 1 a 3 minutos; quando termina, o admin toca o áudio novo. O site público atualiza 1 a 2 minutos depois.

### Configuração (uma vez só)

1. **A pasta `.github` precisa ficar na raiz do repositório.** Se você enviou o conteúdo de `ar-ipgg` direto
   na raiz, já está certo. Se o site está numa subpasta do repositório, mova `.github` para a raiz
   (o admin e a automação acham a pasta do site sozinhos).
2. No repositório, abra a aba **Actions** e, se aparecer um aviso, clique para **habilitar os workflows**.
3. Crie um **token** (o passo a passo está no próprio admin, em "Como criar o token"):
   *Fine-grained token* → só este repositório → permissão **Contents: Read and write**.
4. No admin, confira o repositório (ele detecta sozinho pelo endereço), cole o token e clique em **Conectar**.

A página de admin é pública, mas sem o token ninguém consegue salvar nada. Não marque "lembrar o token"
em computador compartilhado.

Se a voz não ficar pronta, veja a aba **Actions** do repositório: lá aparece o log de cada execução
("Gerar voz do mascote"). Também dá para rodar na mão por lá (**Run workflow**).

## Como trocar a fala sem o admin

**Gravar uma voz humana:** substitua `assets/audio/andarX.mp3` (mesmo nome) e ajuste as legendas em
`assets/falas.json` (cada frase tem `ini` e `fim` em segundos). Atenção: se depois alguém salvar pelo admin um
texto daquele andar, a voz sintética substitui a gravação.

**Gerar no PC:** edite `assets/textos.json` e rode `python ferramentas/gerar_voz.py`
(requisitos no começo do script). Só os andares que mudaram são gerados de novo; use `--tudo` para todos.

## Como trocar a arte das placas

1. Edite `ferramentas/gerar_alvos.py` e rode `python ferramentas/gerar_alvos.py`.
2. Abra `compilar.html` pelo servidor, clique em **Compilar** e salve o `targets.mind` em `assets/alvos/`.

As placas precisam de muitos detalhes e contraste, e devem ser bem diferentes entre si.

## Ajustes rápidos (no `index.html`)

| Ajuste | Onde |
|---|---|
| Cores dos andares | `const CORES = {...}` |
| Tamanho do mascote | em `desenhar()`: `innerWidth * 0.95` e `const topo = 44` |
| Tempo para trocar de andar | `setTimeout(..., 700)` em `aoEncontrar` |
| Velocidade do aceno do braço | `Math.sin(s * 4.2) * 11` em `desenhar()` |

Voz sintética gerada com Piper TTS (voz pt-BR "cadu", qualidade média, 44,1 kHz).
Bibliotecas: A-Frame (MIT), MindAR (MIT), qrcode-generator (MIT).
