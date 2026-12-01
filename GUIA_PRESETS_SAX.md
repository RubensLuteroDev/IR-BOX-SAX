# Presets de sax alto para o M-VAVE IR BOX (captação com Shure SM57)

Arquivos em `IRs_SAX\` (WAV mono, 44.1 kHz, 24-bit, 2048 amostras, o formato do pedal).
Gerados por `make_sax_irs.py`. A EQ de sax já está dentro de cada IR, então deixe a EQ do app **desligada** nesses slots.

| Slot | Nome no pedal | Som |
|---|---|---|
| | **Microfones** | |
| 1 | U87 Studio | Neumann U87: neutro, brilho suave em 8-12 kHz |
| 2 | R121 Fita | Royer R-121 (fita): quente, agudos macios |
| 3 | U47 Vintage | Neumann U47 (valvula): corpo nos medios-graves, classico |
| 4 | MD421 Rock | Sennheiser MD421: medio com ataque, corta na banda |
| 5 | RE20 Radio | Electro-Voice RE20: plano, grave controlado |
| 6 | Coles4038 Jazz | Coles 4038 (fita BBC): escuro e aveludado |
| 7 | SM57 Natural | SM57 so com a EQ de sax (sem emulacao) |
| | **Palco** | |
| 8 | Sax Ao Vivo | Palco: menos grave e menos agudo, reduz microfonia |
| | **Ambiente** | |
| 9 | U87 Sala Curta | U87 + reflexoes iniciais de sala pequena (46 ms) |
| | **Saxofonistas** | |
| 10 | Sanborn Solo | Inspirado em David Sanborn: U87 com presenca forte em 2.5 kHz |
| 11 | Kenny G Smooth | Inspirado em Kenny G: R-121, medios redondos, topo macio |
| 12 | Andre Paganelli | Inspirado em André Paganelli (smooth jazz/gospel): doce e cantado, corpo quente, brilho aveludado |
| 13 | Grover Wash Jr | Inspirado em Grover Washington Jr.: soul suave e encorpado |
| 14 | Desmond Cool | Inspirado em Paul Desmond: Coles 4038, seco e aveludado |
| 15 | Cannonball | Inspirado em Cannonball Adderley: U47 encorpado e brilhante |
| 16 | Coltrane | Inspirado em John Coltrane: escuro, denso, medios cheios |
| 17 | Phil Woods | Inspirado em Phil Woods: bebop claro e cortante |
| 18 | Art Pepper | Inspirado em Art Pepper: west coast, quente e lirico |
| 19 | Kenny Garrett | Inspirado em Kenny Garrett: moderno, intenso, com borda |
| 20 | Dulfer Funk | Inspirado em Candy Dulfer: MD421, ataque e presenca para funk |
| 21 | Maceo Parker | Inspirado em Maceo Parker (James Brown): funk nasal e brilhante |
| 22 | LeRoi Moore | Inspirado em LeRoi Moore (DMB): corpo e medio marcado, funk |
| 23 | Jeff Coffin | Inspirado em Jeff Coffin (DMB): grande, moderno, com borda |
| 24 | Clemons Rock | Inspirado em Clarence Clemons (E Street Band): grande e roqueiro |
| | **Mesas, pré e fita** | |
| 25 | SSL E Sax | Canal SSL 4000 E: HPF 100, corte 300, HMF +3 dB 3 kHz, HF +2 dB 12 kHz |
| 26 | SSL G Punch | Canal SSL G: corpo em 200 Hz, medio-agudo para frente, topo aberto |
| 27 | Neve 1073 | Pre/EQ Neve 1073: medios-graves gordos, 1.6 kHz para frente, topo sedoso |
| 28 | API 550 Punch | EQ API 550: medio agressivo em 2.5 kHz, ataque firme |
| 29 | Helios 69 | Console Helios (anos 60/70): medio-grave redondo, agudo vintage |
| 30 | Studer A80 Tape | Fita Studer A80: reforco de grave (head bump) e topo arredondado |
| | **FX** | |
| 31 | Gopalnath Raga | Inspirado em Kadri Gopalnath (sax carnatico): FX com vogal 'ah', ressonador tipo citara em Eb e swell ao contrario |
| 32 | LoFi Radio | Efeito radio antigo |

Backup dos presets de fábrica 23 a 32: `backups\antes_sax_20261129-112143`.
Backup de fábrica completo (antes de tudo): `backups\antes_sax_20261129-110338`.
Para voltar tudo ao original: `tools\.venv\Scripts\python tools\scripts\irbox_tool.py restore "backups\antes_sax_20261129-110338" --yes`

## Limites

- **Microfones:** cada IR transforma a curva de frequência do SM57 na curva publicada do microfone-alvo. Isso aproxima o timbre, mas não copia o microfone: transientes, captação fora do eixo e a válvula do U47 não entram.
- **SSL:** só a curva de EQ. A saturação e o compressor de um canal SSL não podem ser feitos por IR.
- **Salas de estúdio famosas:** o pedal só aceita 46 ms de IR. Uma sala de estúdio precisa de 0,5 a 3 s, então só cabem reflexões iniciais (slot 09). Reverb de verdade tem que vir da mesa ou de um pedal de reverb.
- **Saxofonistas:** são timbres inspirados no som gravado deles, não o som deles. Boa parte do som vem do instrumento, da boquilha e de quem toca.
- **Oitavador e harmonizador:** impossível no IR BOX. Um IR só filtra o som, não muda a altura das notas. É preciso um pedal à parte, ligado antes do IR BOX.
- **FX do slot 31:** o IR é fixo e dura 46 ms. Cabem o ressonador e o swell curto, mas não modulação (phaser, flanger, wah que varre) nem delay longo.

## Instalar

1. Feche o CubeSuite.
2. No PowerShell, na pasta `E:\IR BOX`: `powershell -ExecutionPolicy Bypass -File .\instalar_presets.ps1`
3. O script faz backup dos 32 slots em `backups\` antes de gravar.

Alternativa pelo CubeSuite: carregue cada WAV de `IRs_SAX\` no slot desejado e renomeie com o nome da tabela.

## Ajuste no pedal

- LOW CUT e HI CUT todos para a esquerda (os IRs já fazem os cortes).
- Volume do preset igual em todos (100). Ajuste o VOL geral no botão.
