from datetime import date
from domain import Oficina, Cliente, Veiculo, Mecanico, Estoque, OrdemServico, ItemPecaServico, NotaFiscal
from dao import OficinaDAO, ClienteDAO, VeiculoDAO, MecanicoDAO, EstoqueDAO, OrdemServicoDAO, ItemPecaServicoDAO, \
    NotaFiscalDAO

if __name__ == "__main__":
    print("========== INICIANDO TESTES DO SISTEMA ==========\n")

    # Instanciando todos os DAOs
    oficina_dao = OficinaDAO()
    cliente_dao = ClienteDAO()
    veiculo_dao = VeiculoDAO()
    mecanico_dao = MecanicoDAO()
    estoque_dao = EstoqueDAO()
    os_dao = OrdemServicoDAO()
    item_dao = ItemPecaServicoDAO()
    nf_dao = NotaFiscalDAO()

    print("--- 1. TESTANDO CRUD (MECÂNICO TEMPORÁRIO) ---")
    # CREATE (Inserir)
    mec_teste = Mecanico(nome="João Teste", especialidade="Geral")
    mecanico_dao.inserir(mec_teste)
    print(f"[Create] Inserido: {mec_teste.nome} (ID: {mec_teste.id_mecanico})")

    # UPDATE (Atualizar)
    mec_teste.especialidade = "Suspensão"
    mecanico_dao.atualizar(mec_teste)
    print(f"[Update] Especialidade atualizada para: {mec_teste.especialidade}")

    # DELETE (Deletar)
    mecanico_dao.deletar(mec_teste.id_mecanico)
    print(f"[Delete] Mecânico temporário (ID: {mec_teste.id_mecanico}) deletado com sucesso!\n")

    print("--- 2. CRIANDO DADOS BASE PARA A OFICINA ---")
    oficina = Oficina(nome_fantasia="Auto Mecânica Triágio", cnpj="11.222.333/0001-99", endereco="Av Principal, 1000")
    oficina_dao.inserir(oficina)

    cliente = Cliente(nome="Maria Oliveira", cpf_cnpj="11122233344", telefone="98888-0000")
    cliente_dao.inserir(cliente)

    veiculo = Veiculo(id_cliente=cliente.id_cliente, placa="DEF-5678", modelo="Corolla", ano=2022)
    veiculo_dao.inserir(veiculo)

    mec1 = Mecanico(nome="Carlos Silva", especialidade="Motor")
    mecanico_dao.inserir(mec1)

    mec2 = Mecanico(nome="Beto Souza", especialidade="Elétrica")
    mecanico_dao.inserir(mec2)

    peca = Estoque(nome_peca="Óleo de Motor 5W30", quantidade_disponivel=50, valor_unitario=45.00)
    estoque_dao.inserir(peca)
    print("Dados base (Oficina, Cliente, Veículo, Mecânicos e Peça) criados com sucesso!\n")

    print("--- 3. TESTANDO FLUXO DA ORDEM DE SERVIÇO ---")
    os = OrdemServico(
        id_oficina=oficina.id_oficina,
        id_veiculo=veiculo.id_veiculo,
        data_abertura=date.today(),
        status="Em Andamento",
        descricao_problema="Troca de óleo e revisão elétrica"
    )
    # Abre a OS e já liga os 2 mecânicos nela
    os_dao.inserir(os, [mec1.id_mecanico, mec2.id_mecanico])
    print(f"OS aberta com sucesso! ID: {os.id_os}")

    item_peca = ItemPecaServico(id_os=os.id_os, tipo_item="PECA", id_peca=peca.id_peca, descricao="Óleo 5W30",
                                quantidade=4, valor_unitario=45.00)
    item_dao.inserir(item_peca)

    item_serv = ItemPecaServico(id_os=os.id_os, tipo_item="SERVICO", descricao="Mão de obra elétrica", quantidade=1,
                                valor_unitario=200.00)
    item_dao.inserir(item_serv)
    print("Itens e serviços adicionados à OS!")

    nf = NotaFiscal(id_os=os.id_os, numero_nf="NF-1002", valor_impostos=38.00, valor_liquido=380.00)
    nf_dao.inserir(nf)
    print(f"Nota Fiscal gerada! Número: {nf.numero_nf}\n")

    print("--- 4. BUSCANDO TUDO NO BANCO (READ) ---")
    print(f"Total de Oficinas cadastradas: {len(oficina_dao.buscar_todos())}")
    print(f"Total de Clientes cadastrados: {len(cliente_dao.buscar_todos())}")
    print(f"Total de Veículos cadastrados: {len(veiculo_dao.buscar_todos())}")
    print(f"Total de Mecânicos cadastrados: {len(mecanico_dao.buscar_todos())}")
    print(f"Total de Peças no Estoque: {len(estoque_dao.buscar_todos())}")
    print(f"Total de Ordens de Serviço: {len(os_dao.buscar_todos())}")

    print("\n========== TESTES CONCLUÍDOS COM SUCESSO ==========")