## ADDED Requirements

### Requirement: Emissor de quadros no Windows

No Windows, um processo separado do daemon SHALL converter cada quadro exibido pelo PresentMon num datagrama UDP com exatamente as chaves `pid`, `seq` e `t_ns`, inteiros não negativos, em `127.0.0.1` na porta `9881` (ou na porta informada). `seq` SHALL crescer de um em um por `pid` entre os quadros emitidos. Quadro com `Dropped` verdadeiro ou `DisplayedTime` `NA`, `t_ns` que não avança e processo do shell (`dwm.exe` incluído) SHALL NOT gerar datagrama. Com processo nomeado, só esse executável SHALL ser emitido. O `FrameUdpProvider` SHALL permanecer o agregador. Este requisito SHALL NOT alterar o shim Linux.

#### Scenario: CSV v1 sem o desktop e sem quadro descartado

- **WHEN** o CSV traz `dwm.exe` exibido, um quadro `Dropped` e dois quadros exibidos de `game.exe` com `TimeInSeconds` crescente
- **THEN** saem dois datagramas de `game.exe`, com `seq` 1 e 2 e `t_ns` derivado de `TimeInSeconds`

#### Scenario: CSV v2 com filtro de processo

- **WHEN** o CSV v2 mistura `dwm.exe`, um quadro com `DisplayedTime` `NA` e quadros de outro executável, e o filtro é `game.exe`
- **THEN** só os quadros exibidos de `game.exe` com `CPUStartQPC` crescente viram datagramas

#### Scenario: PresentMon ausente

- **WHEN** o executável informado não abre
- **THEN** a ponte encerra com erro e o daemon, se estiver no ar, continua sem FPS
