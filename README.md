# Triagio — Sistema de Gestão de Oficina Mecânica

O Triagio é um sistema web desenvolvido para a disciplina de Banco de Dados do curso de Ciência da Computação da Universidade Federal do Tocantins (UFT). O sistema acompanha o atendimento de uma oficina mecânica, desde o cadastro do cliente e do veículo até o registro da nota fiscal vinculada à ordem de serviço.

## Equipe

| Integrante | Perfil no GitHub |
| --- | --- |
| Hemillio Oliveira Santos | [@Hemillio](https://github.com/Hemillio) |
| João Mateus Monteiro Batista | [@jotaaa728](https://github.com/jotaaa728) |
| Kauane Coimbra Sousa | [@KauaneCoimbra](https://github.com/KauaneCoimbra) |
| Paulo Henrique | [@maciel-paulo](https://github.com/maciel-paulo) |

## Funcionalidades

- **Clientes e veículos** — cadastro de clientes e associação de cada veículo ao seu proprietário.
- **Ordens de serviço** — registro do problema relatado, do veículo, da oficina e dos mecânicos responsáveis. Durante o atendimento, é possível atualizar a situação da ordem, a data de conclusão e o valor total.
- **Estoque** — cadastro de peças com quantidade disponível e valor unitário.
- **Notas fiscais** — registro do número da nota, dos impostos e do valor líquido, com vínculo à ordem de serviço.
- **Painel da oficina** — consulta às cinco ordens de serviço mais recentes e acesso rápido aos cadastros.

## Tecnologias utilizadas

| Tecnologia | Aplicação no projeto |
| --- | --- |
| Python e Django | Processamento dos formulários, navegação entre as páginas e exibição dos registros. |
| PostgreSQL | Armazenamento dos dados da oficina em tabelas relacionadas. |
| SQL | Consultas, inserções, atualizações e exclusões de registros. |
| pyodbc | Conexão entre o código Python e o PostgreSQL por meio do driver ODBC. |
| pgAdmin | Administração do banco e execução de consultas durante o desenvolvimento. |
| HTML e CSS | Construção das telas e definição do estilo da interface. |

## Como uma ordem de serviço é registrada

Ao abrir uma ordem de serviço, o usuário seleciona o veículo, indica a oficina, descreve o problema e escolhe os mecânicos responsáveis. O Django recebe o formulário em `core/views.py` e chama o método de cadastro em `dao.py`.

Esse método insere a ordem na tabela `ordem_servico` e recupera o identificador gerado pelo PostgreSQL com `RETURNING id_os`. Em seguida, grava na tabela `os_mecanico` um vínculo para cada mecânico selecionado. Essa tabela representa uma relação **muitos para muitos**: uma ordem pode envolver vários mecânicos, e cada mecânico pode participar de várias ordens.

As gravações fazem parte de uma única transação. O sistema executa `commit()` após salvar a ordem e todos os vínculos. Se alguma gravação falhar, o `rollback()` desfaz a operação para evitar um cadastro parcial.
