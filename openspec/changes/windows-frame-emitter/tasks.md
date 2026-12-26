## 1. Ponte

- [x] 1.1 Traduzir CSV do PresentMon 1 e 2 para `{"pid","seq","t_ns"}`, pulando shell, quadro não exibido e `t_ns` que não avança. Não editar `frame/frame_udp.py`.
- [x] 1.2 Expor `python -m montrics_daemon.frame_bridge` com `--presentmon`, `--process-name`, `127.0.0.1` e porta `9881`.

## 2. Verificação

- [x] 2.1 Cobrir os dois CSVs com pytest, sem executar o PresentMon.
- [x] 2.2 `pytest daemon/tests`: 229 passed, 17 skipped.
