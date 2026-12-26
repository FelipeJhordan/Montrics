## 1. Host e config

- [x] 1.1 Adicionar `host_os()` e `resolve_config_path()` (`MONTRICS_CONFIG`, APPDATA, XDG).
- [x] 1.2 Fazer o `SerialDevice` resolver layout relativo no diretório desse config.

## 2. Provedores

- [x] 2.1 Mover RAM e rede para provedores `psutil` usados no Linux e no Windows, escondendo `lo` e `Loopback*`.
- [x] 2.2 Adicionar `WindowsCpuProvider` (uso, clock, temp `0` sem sensor, `socket_id` diferente de `0` em zeros).
- [x] 2.3 Adicionar `NvmlGpuProvider` e despachar `nvml:<índice>` e, no Linux, vendor `0x10de`. Manter AMD `0x1002` no sysfs. Intel continua nulo.

## 3. Verificação

- [x] 3.1 Cobrir os ramos com pytest, inclusive NVML e sysfs simulados, para a suíte rodar no Windows.
- [x] 3.2 `pytest daemon/tests`: 220 passed, 17 skipped (scripts shell da captura de quadros e diretórios PCI com `:` no NTFS).
