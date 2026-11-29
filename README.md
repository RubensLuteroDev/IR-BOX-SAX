# IR-BOX-SAX

32 presets de IR para usar o **M-VAVE IR BOX** com **sax alto** captado por um **Shure SM57**.

O IR BOX foi feito para simular caixas de guitarra e baixo. Aqui ele vira um processador de timbre para sax: cada IR leva a equalização de sax já embutida e aproxima o timbre de microfones de estúdio, de canais de mesa clássicos e do som gravado de saxofonistas conhecidos.

Lista completa: [LISTA_PRESETS_SAX.txt](LISTA_PRESETS_SAX.txt) · Detalhes e limites: [GUIA_PRESETS_SAX.md](GUIA_PRESETS_SAX.md)

## Baixar os presets

**[Baixar IR-BOX-SAX-presets.zip](https://github.com/RubensLuteroDev/IR-BOX-SAX/releases/latest/download/IR-BOX-SAX-presets.zip)**: os 32 arquivos WAV, a lista e o `presets.json`.

Também dá para baixar um WAV por vez na pasta [IRs_SAX](IRs_SAX), ou o projeto inteiro em **Code > Download ZIP**.
## Ligação

```
SM57 > pré de microfone / mixer (phantom desligado) > IR BOX (entrada P10) > saída XLR > mesa / PA
```

O IR BOX não tem pré de microfone; a entrada é de instrumento (P10, 1 MΩ). Use um pré de microfone ou um mixer pequeno antes dele. Comece com o ganho do pré baixo.

## Conteúdo

| Caminho | O que é |
|---|---|
| `IRs_SAX/*.wav` | Os 32 IRs (mono, 44.1 kHz, 24-bit, 2048 amostras, o formato do pedal) |
| `IRs_SAX/presets.json` | Nome no pedal, descrição e resposta medida de cada IR |
| `make_sax_irs.py` | Gera os IRs a partir das curvas de microfone e das EQs |
| `instalar_presets.ps1` | Grava os IRs no pedal via USB, com backup automático |

## Instalar no pedal

**Opção 1: pelo app oficial (CubeSuite).** Carregue cada WAV de `IRs_SAX/` no slot com o mesmo número e renomeie conforme a lista.

**Opção 2: script (Windows).** Usa o editor open-source [mvave-irbox-tools](https://github.com/marco-jardim/mvave-irbox-tools) (MIT, não oficial).

```powershell
git clone https://github.com/marco-jardim/mvave-irbox-tools.git tools
python -m venv tools\.venv
tools\.venv\Scripts\python -m pip install numpy python-rtmidi bleak
# feche o CubeSuite e ligue o IR BOX no USB
powershell -ExecutionPolicy Bypass -File .\instalar_presets.ps1          # slots 1-32
powershell -ExecutionPolicy Bypass -File .\instalar_presets.ps1 -De 23   # só 23-32
```

O script faz backup dos 32 slots em `backups/` antes de gravar e mostra o comando para desfazer. Guarde esse backup: ele tem os presets de fábrica do seu pedal (não publique, o conteúdo é da M-VAVE).

## Gerar os IRs de novo

```powershell
tools\.venv\Scripts\python -m pip install numpy
tools\.venv\Scripts\python make_sax_irs.py
```

Para mudar um timbre, edite a lista `PRESETS` em `make_sax_irs.py`. Os nomes no pedal têm no máximo 16 caracteres ASCII.

## Ajuste no pedal

- LOW CUT e HI CUT todos para a esquerda.
- EQ do app desligada nesses slots (a EQ já está no IR).
- Volume do preset em 100 em todos; ajuste o VOL geral no botão.

## Limites

- **Microfones:** cada IR troca a curva de frequência do SM57 pela curva publicada do microfone-alvo. Aproxima o timbre; não reproduz transientes, captação fora do eixo nem válvula.
- **Mesas, pré e fita (SSL, Neve, API, Helios, Studer):** só a curva de EQ típica. Saturação e compressão não são possíveis com IR.
- **Salas:** o pedal aceita só 46 ms de IR, então cabem apenas reflexões iniciais. Reverb deve vir da mesa ou de um pedal.
- **Saxofonistas:** timbre inspirado no som gravado, não o som deles.
- **Oitavador / harmonizador:** impossível com IR; use um pedal à parte antes do IR BOX.

Os nomes de microfones, mesas e artistas são usados só como referência de timbre. Este projeto não tem relação com essas marcas, com a M-VAVE nem com os artistas citados.
