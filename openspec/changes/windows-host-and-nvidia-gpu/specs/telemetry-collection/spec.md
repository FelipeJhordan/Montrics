## MODIFIED Requirements

### Requirement: Fabricante de GPU sem implementação

Quando o arquivo `vendor` do dispositivo não corresponder a uma implementação registrada, a construção do monitor `gpu` SHALL registrar `WARNING` identificando o fabricante e o `gpu_id`, usar o provedor nulo com o schema canônico zerado e manter o daemon ativo. Vendor `0x10de` (NVIDIA) SHALL NOT cair neste requisito: ele é atendido por NVML.

#### Scenario: GPU Intel sem implementação

- **WHEN** `gpu_id` aponta para um dispositivo Linux com `vendor` `0x8086` e não há implementação Intel registrada
- **THEN** o monitor `gpu` registra `WARNING` citando vendor e `gpu_id`, publica o payload canônico zerado com indisponibilidade e o daemon continua servindo os demais monitores

## ADDED Requirements

### Requirement: Coleta de RAM, rede e CPU no Windows

No host `windows`, os monitores `memory` e `network` SHALL usar os mesmos contadores `psutil` do Linux, em MB e KB/s. O monitor `cpu` com `socket_id` `0` SHALL publicar `use` (%) e `clock` (MHz) a partir de `psutil`. `temp` SHALL usar `sensors_temperatures` quando houver leitura positiva; caso contrário SHALL usar zona ACPI (décimos de Kelvin) ou o contador PDH Thermal Zone Information (Kelvin), em °C inteiro entre 1 e 125. Sem sensor, `temp` SHALL ser `0` e o monitor SHALL registrar `WARNING` uma vez. `socket_id` diferente de `0` SHALL publicar o schema zerado e registrar `WARNING`, sem provedor nulo.

#### Scenario: RAM e swap no Windows

- **WHEN** um monitor `type: memory` roda no Windows e `psutil` reporta RAM e swap em uso
- **THEN** a contribuição traz `use` e `swap` em megabytes, no mesmo schema do Linux

#### Scenario: CPU sem topologia de socket

- **WHEN** um monitor `type: cpu` no Windows declara `socket_id: 1`
- **THEN** a contribuição é `use`, `clock` e `temp` em `0` e o log cita `socket_id`

#### Scenario: Temperatura pela zona térmica

- **WHEN** `sensors_temperatures` não devolve leitura e a zona térmica do Windows vale 46 °C
- **THEN** `temp` é `46`

#### Scenario: Desktop sem sensor de CPU

- **WHEN** não há leitura do `psutil`, nem zona ACPI, nem contador PDH
- **THEN** `temp` é `0` e o log registra `WARNING` uma vez

### Requirement: Coleta de GPU NVIDIA via NVML

O monitor `gpu` SHALL ler `use` (%), `clock` (MHz, clock gráfico), `temp` (°C) e `vram_use` (MB dedicados) pela NVML quando `gpu_id` for `nvml:<índice>` no Linux ou no Windows, e também quando, no Linux, o PCI tiver vendor `0x10de`. No Windows, `vram_shared` SHALL ser o Shared Usage, em MB, do adaptador WDDM cujo Dedicated Usage está a até 512 MB de `memory.used` da NVML; sem adaptador nessa faixa, SHALL ser `0`. No Linux, `vram_shared` da NVIDIA SHALL ser `0`. Falha ao iniciar a NVML SHALL registrar `WARNING` e usar o provedor nulo, sem interromper o daemon. No Windows, um `gpu_id` que não seja `nvml:<índice>` SHALL registrar `ERROR` e usar o provedor nulo.

#### Scenario: GTX endereçada por índice

- **WHEN** `config.yml` declara `gpu_id: "nvml:0"` e a NVML responde utilização, clock, temperatura e memória usada, e nenhum adaptador WDDM está a até 512 MB desse uso dedicado
- **THEN** a contribuição contém esses quatro valores e `vram_shared: 0`

#### Scenario: VRAM compartilhada no Windows

- **WHEN** o host é Windows, a NVML reporta memória dedicada usada e um adaptador WDDM tem Dedicated Usage a até 512 MB desse valor
- **THEN** `vram_shared` é o Shared Usage desse adaptador, em MB, sem somar com `vram_use`

#### Scenario: GTX no Linux pelo PCI

- **WHEN** o host é Linux, `gpu_id` é um PCI cujo `vendor` é `0x10de` e a NVML aceita esse bus id
- **THEN** o monitor publica a amostra NVML desse dispositivo, sem ler `gpu_busy_percent` do sysfs

#### Scenario: PCI de Linux colado no config do Windows

- **WHEN** o host é Windows e `gpu_id` é `0000:01:00.0`
- **THEN** o monitor registra `ERROR` citando o id e `nvml:`, publica o schema zerado e o daemon segue
