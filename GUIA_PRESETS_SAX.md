# Presets de sax alto para o M-VAVE IR BOX (captação com Shure SM57)

Arquivos em `IRs_SAX\` (WAV mono, 44.1 kHz, 24-bit, 2048 amostras, o formato do pedal).
Gerados por `make_sax_irs.py`. A EQ de sax já está dentro de cada IR, então deixe a EQ do app **desligada** nesses slots.

| Slot | Nome no pedal | Som |
|---|---|---|
| 1 | U87 Studio | Neumann U87: neutro, brilho suave |
| 2 | C414 Brilho | AKG C414 XLII: presença e brilho |
| 3 | R121 Fita | Royer R-121: quente, agudos macios |
| 4 | U47 Vintage | Neumann U47: corpo nos médios-graves |
| 5 | MD421 Rock | Sennheiser MD421: ataque, corta na banda |
| 6 | RE20 Radio | Electro-Voice RE20: plano, grave controlado |
| 7 | Coles4038 Jazz | Coles 4038: escuro e aveludado |
| 8 | SM57 Natural | SM57 só com a EQ de sax |
| 9 | Sax Ao Vivo | Palco, menos microfonia |
| 10 | Sanborn Solo | Inspirado em David Sanborn: presença forte |
| 11 | Kenny G Smooth | Inspirado em Kenny G: redondo e macio |
| 12 | U87 Sala Curta | U87 + reflexões de sala pequena |
| 13 | LoFi Radio | Efeito rádio antigo |
| 14 | SSL E Sax | Curva de EQ típica de canal SSL 4000 E |
| 15 | SSL G Punch | Curva de EQ típica de canal SSL G |
| 16 | Gopalnath Raga | Inspirado em Kadri Gopalnath (sax carnático): FX com vogal "ah", ressonador tipo cítara em Mi bemol, swell ao contrário |
| 17 | Desmond Cool | Inspirado em Paul Desmond: seco e aveludado |
| 18 | Cannonball | Inspirado em Cannonball Adderley: encorpado e brilhante |
| 19 | Dulfer Funk | Inspirado em Candy Dulfer: ataque para funk |
| 20 | LeRoi Moore | Inspirado em LeRoi Moore (DMB): corpo e médio marcado |
| 21 | Jeff Coffin | Inspirado em Jeff Coffin (DMB): grande, moderno, com borda |
| 22 | Coltrane | Inspirado em John Coltrane (tenor): escuro e denso |
| 23 | Neve 1073 | Curva típica de pré/EQ Neve 1073 |
| 24 | API 550 Punch | Curva típica de EQ API 550 |
| 25 | Helios 69 | Curva típica de console Helios |
| 26 | Studer A80 Tape | Cor de gravador de fita Studer A80 |
| 27 | Maceo Parker | Inspirado em Maceo Parker: funk nasal e brilhante |
| 28 | Phil Woods | Inspirado em Phil Woods: bebop claro |
| 29 | Art Pepper | Inspirado em Art Pepper: quente e lírico |
| 30 | Kenny Garrett | Inspirado em Kenny Garrett: moderno, intenso |
| 31 | Grover Wash Jr | Inspirado em Grover Washington Jr.: soul suave |
| 32 | Clemons Rock | Inspirado em Clarence Clemons: grande e roqueiro |

Backup dos presets de fábrica 23 a 32: `backups\antes_sax_20261129-112143`.
Backup de fábrica completo (antes de tudo): `backups\antes_sax_20261129-110338`.
Para voltar tudo ao original: `tools\.venv\Scripts\python tools\scripts\irbox_tool.py restore "backups\antes_sax_20261129-110338" --yes`

## Limites

- **Microfones:** cada IR transforma a curva de frequência do SM57 na curva publicada do microfone-alvo. Isso aproxima o timbre, mas não copia o microfone: transientes, captação fora do eixo e a válvula do U47 não entram.
- **SSL:** só a curva de EQ. A saturação e o compressor de um canal SSL não podem ser feitos por IR.
- **Salas de estúdio famosas:** o pedal só aceita 46 ms de IR. Uma sala de estúdio precisa de 0,5 a 3 s, então só cabem reflexões iniciais (slot 12). Reverb de verdade tem que vir da mesa ou de um pedal de reverb.
- **Saxofonistas:** são timbres inspirados no som gravado deles, não o som deles. Boa parte do som vem do instrumento, da boquilha e de quem toca.
- **Oitavador e harmonizador:** impossível no IR BOX. Um IR só filtra o som, não muda a altura das notas. É preciso um pedal à parte, ligado antes do IR BOX.
- **FX do slot 16:** o IR é fixo e dura 46 ms. Cabem o ressonador e o swell curto, mas não modulação (phaser, flanger, wah que varre) nem delay longo.

## Instalar

1. Feche o CubeSuite.
2. No PowerShell, na pasta `E:\IR BOX`: `powershell -ExecutionPolicy Bypass -File .\instalar_presets.ps1`
3. O script faz backup dos 32 slots em `backups\` antes de gravar.

Alternativa pelo CubeSuite: carregue cada WAV de `IRs_SAX\` no slot desejado e renomeie com o nome da tabela.

## Ajuste no pedal

- LOW CUT e HI CUT todos para a esquerda (os IRs já fazem os cortes).
- Volume do preset igual em todos (100). Ajuste o VOL geral no botão.
