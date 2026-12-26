## Why

O daemon sobe fora do Linux, mas CPU, RAM, rede e GPU caem no provedor nulo. A única GPU implementada é AMD via sysfs. Quem tem uma GTX, no Windows ou no Linux, não recebe telemetria de placa.

## What Changes

- O diretório de config passa a depender do host: `%APPDATA%\Montrics\config.yml` no Windows, `~/.config/Montrics/config.yml` (ou `XDG_CONFIG_HOME`) no Linux. `MONTRICS_CONFIG` vale nos dois.
- RAM e rede usam o mesmo provedor `psutil` no Linux e no Windows.
- CPU no Windows lê uso e clock pelo `psutil`. Só `socket_id: 0` publica amostra; temperatura fica `0` quando não há sensor.
- GPU NVIDIA entra por NVML (`nvidia-ml-py`). No Windows o id é `nvml:<índice>` (GTX típica: `nvml:0`). No Linux, `nvml:<índice>` ou o PCI com vendor `0x10de`. AMD no Linux permanece no sysfs.
- `vram_shared` da NVIDIA permanece `0`. Não há contador equivalente ao GTT.

## Capabilities

### New Capabilities

Nenhuma. O contrato de payload e os tipos de monitor não mudam.

### Modified Capabilities

- `telemetry-collection`: provedores de CPU, RAM e rede deixam de ser exclusivos do Linux; NVIDIA deixa de ser fabricante sem implementação.
- `daemon-config`: o caminho de `config.yml` e o diretório usado para `layout_file` relativo seguem o host.

## Impact

- Código: `daemon/montrics_daemon/hardware_monitor/` (`platform.py`, `memory/host.py`, `network/host.py`, `cpu/windows.py`, `gpu/nvml.py`, factories) e `config/manager.py`, `device/serial_device.py`.
- Dependência: `nvidia-ml-py`. A importação é preguiçosa; sem driver, o monitor NVIDIA degrada para o provedor nulo.
- Specs Linux de sysfs AMD, empacotamento `.deb`/`.rpm` e `daemon-frame-capture` permanecem.

## Out of scope

- Emissor de quadros no Windows (PresentMon ou hook DXGI). O `FrameUdpProvider` não muda.
- Temperatura de CPU no Windows além do que o `psutil` já devolve.
- LibreHardwareMonitor, GPU Intel e `vram_shared` NVIDIA.
- Serviço do Windows, instalador e alteração dos pacotes Linux.
