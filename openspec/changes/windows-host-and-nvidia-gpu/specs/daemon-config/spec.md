## MODIFIED Requirements

### Requirement: Persistência de configuração YAML com monitores dinâmicos

O `ConfigManager` SHALL carregar e persistir a configuração no caminho resolvido para o host, usando `yaml.safe_load` padrão, estruturada nas seções `device` (`serial_port`, `baud_rate`, `poll_interval`, `layout_file`, `screen_rotation`), `hardware` (`poll_interval`, `stale_timeout`) e `monitors` (mapa onde cada chave é o `id` único do monitor contendo `type` e parâmetros específicos do provedor), criando o arquivo com os monitores padrão (`cpu`, `ram`, `gpu`, `net`, `frame`) caso não exista. O caminho SHALL ser `MONTRICS_CONFIG` quando essa variável não estiver vazia; caso contrário, `%APPDATA%\Montrics\config.yml` no Windows e `$XDG_CONFIG_HOME/Montrics/config.yml` ou `~/.config/Montrics/config.yml` no Linux.

#### Scenario: Primeira execução sem arquivo de configuração

- **WHEN** o daemon inicia no Linux sem `XDG_CONFIG_HOME` e `~/.config/Montrics/config.yml` não existe
- **THEN** o `ConfigManager` cria o diretório pai e grava o arquivo YAML padrão com `device`, `hardware` (`poll_interval: 500`, `stale_timeout: 2000`) e o mapa `monitors` contendo `cpu` (`type: cpu`, `socket_id: 0`), `ram` (`type: memory`), `gpu` (`type: gpu`, `gpu_id: ""`), `net` (`type: network`, `interfaces: []`) e `frame` (`type: frame_udp`, `port: 9881`)

#### Scenario: Windows usa APPDATA

- **WHEN** o daemon inicia no Windows sem `MONTRICS_CONFIG` e o arquivo ainda não existe
- **THEN** o arquivo padrão é criado em `%APPDATA%\Montrics\config.yml`

#### Scenario: Falha de leitura ou sintaxe YAML inválida

- **WHEN** o `config.yml` do host existe mas contém sintaxe YAML inválida ou erro de leitura
- **THEN** o `ConfigManager` registra erro no log e retorna uma instância padrão de `DaemonConfig`

### Requirement: Resolução de layout_file com til e diretório de configuração do usuário

Ao resolver `device.layout_file`, o `SerialDevice` SHALL expandir `~` para o diretório do usuário e, para caminhos relativos, procurar também no diretório do `config.yml` do host (o mesmo de `resolve_config_path`) além do diretório de trabalho atual e da raiz do repositório; se não encontrar o arquivo, SHALL registrar erro claro orientando onde obter o `layout.yml` e como configurar `device.layout_file`.

#### Scenario: Caminho com til expandido para o diretório do usuário

- **WHEN** `device.layout_file` está configurado como `"~/layouts/custom/layout.yml"` e o arquivo existe sob o home do usuário em `layouts/custom/layout.yml`
- **THEN** `SerialDevice.get_layout_payload()` expande `~` e carrega o layout desse caminho

#### Scenario: Caminho relativo resolvido no diretório de config do host

- **WHEN** `device.layout_file` é um caminho relativo inexistente no CWD e o arquivo existe no diretório do `config.yml` do host
- **THEN** `SerialDevice.get_layout_payload()` carrega o arquivo a partir desse diretório

#### Scenario: Layout ausente gera orientação clara no log

- **WHEN** nenhum dos caminhos candidatos contém o `layout.yml` configurado (inclusive quando o pacote instalado não embute `device-layout/`)
- **THEN** `SerialDevice.get_layout_payload()` registra mensagem de erro orientando o usuário a copiar o layout e configurar `device.layout_file`, retornando layout vazio sem encerrar o daemon
