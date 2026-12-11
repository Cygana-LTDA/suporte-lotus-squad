# Suporte Lotus Squad

Programa de suporte remoto da Lotus Squad. É o [Aspia](https://github.com/dchapyshev/aspia), de Dmitry Chapyshev, com a nossa marca por cima. Licença: GPL-3.0 (a mesma do Aspia).

Versão modificada pela Lotus Squad em 2026. Este repositório guarda só o que mudamos; a versão exata do Aspia está em `versao-aspia.txt`.

## O que mudamos
- Nome, ícones e cores (`marca/marca.json` e `marca/arquivos/`).
- O programa já vem apontado para o nosso servidor.
- O cliente sempre precisa aceitar o acesso, inclusive para ver as informações do computador.
- Não atualiza pelo site do Aspia.

## Como sair uma versão nova
1. Trocar a versão em `versao-aspia.txt` (etiqueta e código da versão).
2. Enviar. O GitHub baixa o Aspia, roda `marca/aplicar.py`, compila e guarda o instalador.
3. Se o Aspia mudou onde mexemos, a montagem para e diz o ponto exato.
4. Testar antes de mandar para os clientes.
