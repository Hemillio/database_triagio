# Guia da Avaliação 2 — Triagio

Rodar: `venv\Scripts\python.exe manage.py runserver` → http://127.0.0.1:8000/
Todo SQL fica na camada **DAO** (`dao.py`), com parâmetros `?` do pyodbc. Menu lateral → página indicada.

**Camadas:** apresentação = `core/views.py` + `core/templates/` · negócio = `services.py` · acesso a dados = `dao.py` · entidades = `domain.py`.
Fluxo: template ← view ← service ← DAO ← PostgreSQL. Nenhum SQL em views ou templates.

| # | Comando | Funcionalidade | Página | Arquivo / método | Passo a passo | Teste |
|---|---|---|---|---|---|---|
| 1 | INNER JOIN | Veículos com nome e telefone do proprietário | Veículos | `dao.py` · `VeiculoDAO.buscar_com_proprietario` | Abrir Veículos; coluna "Proprietário" vem do JOIN com cliente. (Também em Início → Ordens recentes: `OrdemServicoDAO.buscar_recentes`) | Testado (HTTP 200, dados reais) |
| 2 | LEFT OUTER JOIN | Todas as peças + quantidade já usada em OS | Estoque | `EstoqueDAO.buscar_com_uso` | Abrir Estoque; "Pastilha de Freio" aparece como *Nunca utilizada* | Testado |
| 3 | NATURAL JOIN | Cliente × modelo do veículo | Veículos (painel inferior direito) | `VeiculoDAO.buscar_nome_e_modelo` | Rolar até "Clientes e seus modelos" (join pela única coluna comum, `id_cliente`) | Testado |
| 4 | INTERSECT | Clientes que têm veículo | Clientes | `ClienteDAO.buscar_todos` (parâmetro `somente_com_veiculos`) | Marcar "Somente com veículos" → Buscar | Testado (roda sem erro; hoje os 3 clientes têm veículo, então a lista não muda — para ver o efeito, cadastre um cliente sem veículo) |
| 5 | CHECK | Estoque não pode ser negativo; mensagem amigável | Estoque → Cadastrar/Editar peça; Relatórios (prova de que existe) | Constraint `chk_estoque_positivo` no banco; tradução em `services.traduzir_erro_banco` | Cadastrar peça com quantidade `-5` → mensagem vermelha. Relatórios mostra a regra ativa lida de `pg_constraint` (`RegrasIntegridadeDAO.check_estoque_existe`) | Testado |
| 6 | LIKE | Busca de clientes por parte do nome | Clientes | `ClienteDAO.buscar_todos` | Digitar "jo" → Buscar | Testado (retorna João Matheus) |
| 7 | BETWEEN | Filtro de ordens por período | Ordens de serviço | `OrdemServicoDAO.buscar_por_periodo` | Informar data inicial e final → Filtrar período. Inicial > final mostra aviso. Só uma data também funciona | Testado (intervalo amplo, intervalo vazio, inválido, invertido) |
| 8 | TRIGGER | Nota fiscal com valor líquido negativo é barrada | Notas fiscais → Emitir / Editar | Trigger `trg_nf` + função `trava_nf()` no banco; `migracao_trigger_nota_update.sql` | Emitir nota (ou editar) com valor líquido `-10` → mensagem amigável | Testado em INSERT e UPDATE |
| 9 | DISTINCT | Especialidades dos mecânicos sem repetição | Relatórios | `MecanicoDAO.listar_especialidades` | Abrir Relatórios → "Especialidades da equipe" | Testado |
| 10 | ASSERTION | Não suportado no PostgreSQL | Relatórios (linha "ASSERTION") | — (apenas documentado) | Explicar: `CREATE ASSERTION` existe no padrão SQL, mas o PostgreSQL não implementa; usa-se trigger ou regra na camada de negócio | Documentado (não simulado) |
| 11 | SUBQUERY + MAX | Peça(s) mais cara(s) | Estoque (cartão no topo) | `EstoqueDAO.buscar_mais_caras` | Cartão "Peça mais cara" (Bateria 60Ah, R$ 350,00) | Testado |
| 12 | AVG | Preço médio das peças | Estoque (cartão) | `EstoqueDAO.preco_medio` | Cartão "Preço médio das peças" (R$ 168,33) | Testado |
| 13 | SUM | Faturamento líquido total | Notas fiscais (cartão) | `NotaFiscalDAO.faturamento_liquido_total` | Cartão "Faturamento líquido total" (R$ 135,00) | Testado |
| 14 | COUNT | Quantidade de veículos | Veículos (cartão) | `VeiculoDAO.contar` | Cartão "Veículos cadastrados" | Testado |
| 15 | ORDER BY | Clientes em ordem alfabética | Clientes | `ClienteDAO.buscar_todos` (whitelist `ORDENACOES`) | "Ordenar por" → Nome (A → Z) ou (Z → A) → Buscar | Testado (Z→A) |
| 16 | GROUP BY | Veículos por marca | Veículos (painel inferior esquerdo) | `VeiculoDAO.contar_por_marca` | Rolar até "Veículos por marca" | Testado |

## Roteiro rápido (≈5 min)
Veículos (1, 3, 14, 16) → Clientes (6, 15, 4) → Ordens (7) → Estoque (2, 11, 12, 5) → Notas (13, 8) → Relatórios (9, 10 e regras ativas).

## Arquivos modificados / criados
- Modificados: `dao.py`, `core/views.py`, `sistema_oficina/urls.py`, `core/static/core/triagio.css`, `core/templates/` (`base`, `listar_clientes`, `listar_ordens`, `listar_veiculos`, `listar_estoque`, `listar_notas`, `cadastrar_peca`, `cadastrar_nota`)
- Criados: `services.py`, `core/templatetags/formatos.py` (filtro `brl`, moeda em reais), `core/templates/relatorios.html`, `migracao_trigger_nota_update.sql`, `GUIA_AVALIACAO_2.md`

## Alterações no banco (únicas)
- O trigger `trg_nf` era só `BEFORE INSERT`; foi recriado como `BEFORE INSERT OR UPDATE` (mesma função, sem tocar nos dados). Aplicado no banco local; para reaplicar, rode `migracao_trigger_nota_update.sql`. Nenhum DROP TABLE, nenhum dado apagado.

## Observações / limitações
- O arquivo `AVALIAÇÃO DE BANCO DE DADOS.sql` não foi encontrado na pasta do projeto (só há um `Banco de Dados.rar`, que não foi aberto). Baseei-me no esquema real do banco (colunas, constraint e trigger lidos do PostgreSQL) e na lista da sua mensagem. Vale conferir se os SQLs batem com os da 1ª avaliação.
- Testes foram feitos com o cliente de teste do Django contra o PostgreSQL local (status HTTP e conteúdo das páginas); não testei visualmente no navegador.
- Testes de CHECK/TRIGGER falharam como esperado e não gravaram nada; só consumiram um número da sequência de IDs de `estoque` (haverá um "buraco" no ID, ex.: próxima peça será ID 6 em vez de 4).
- A senha do banco continua hard-coded em `dao.py` (já era assim; não alterei a conexão). Não suba para o GitHub com ela exposta.
- Nada foi commitado nem enviado ao GitHub.
