from django.shortcuts import render, redirect
from datetime import date
from pyodbc import Error as DatabaseError
from domain import Cliente, Veiculo, Estoque, OrdemServico, NotaFiscal
from dao import ClienteDAO, VeiculoDAO, EstoqueDAO, OrdemServicoDAO, OficinaDAO, MecanicoDAO, NotaFiscalDAO
from services import (RegraNegocioErro, ClienteService, VeiculoService, EstoqueService,
                      NotaFiscalService, OrdemService, RelatorioService)


def pagina_inicial(request):
    try:
        recentes = OrdemServicoDAO().buscar_recentes()
    except DatabaseError:
        return render(request, 'index.html', {'falha_consulta': True})
    return render(request, 'index.html', {'recentes': recentes})



# CLIENTES
def listar_clientes(request):
    nome = request.GET.get('nome', '').strip()
    ordem = request.GET.get('ordem', 'id')
    com_veiculos = request.GET.get('com_veiculos') == '1'
    clientes = ClienteService().listar(nome, ordem, com_veiculos)
    return render(request, 'listar_clientes.html', {'clientes': clientes, 'nome': nome,
                                                    'ordem': ordem, 'com_veiculos': com_veiculos})


def cadastrar_cliente(request):
    erro = None
    if request.method == 'POST':
        nome = request.POST.get('nome')
        cpf_cnpj = request.POST.get('cpf_cnpj')
        telefone = request.POST.get('telefone')
        email = request.POST.get('email')
        endereco = request.POST.get('endereco')
        dao = ClienteDAO()
        if dao.cpf_ja_existe(cpf_cnpj):
            erro = f"Atenção: O CPF/CNPJ {cpf_cnpj} já está cadastrado no sistema!"
        else:
            novo_cliente = Cliente(nome=nome, cpf_cnpj=cpf_cnpj, telefone=telefone, email=email, endereco=endereco)
            dao.inserir(novo_cliente)
            return redirect('listar_clientes')
    return render(request, 'cadastrar_cliente.html', {'erro': erro})


def editar_cliente(request, id_cliente):
    dao = ClienteDAO()
    clientes = dao.buscar_todos()
    cliente_atual = next((c for c in clientes if str(c.id_cliente) == str(id_cliente)), None)
    if request.method == 'POST':
        cliente_atual.nome = request.POST.get('nome')
        cliente_atual.cpf_cnpj = request.POST.get('cpf_cnpj')
        cliente_atual.telefone = request.POST.get('telefone')
        cliente_atual.email = request.POST.get('email')
        cliente_atual.endereco = request.POST.get('endereco')
        dao.atualizar(cliente_atual)
        return redirect('listar_clientes')
    return render(request, 'editar_cliente.html', {'cliente': cliente_atual})


def deletar_cliente(request, id_cliente):
    ClienteDAO().deletar(id_cliente)
    return redirect('listar_clientes')



# VEÍCULOS
def listar_veiculos(request):
    return render(request, 'listar_veiculos.html', VeiculoService().painel())


def cadastrar_veiculo(request):
    clientes = ClienteDAO().buscar_todos()
    if request.method == 'POST':
        id_cliente = request.POST.get('id_cliente')
        placa = request.POST.get('placa')
        modelo = request.POST.get('modelo')
        marca = request.POST.get('marca')
        ano = request.POST.get('ano')
        novo_veiculo = Veiculo(id_cliente=int(id_cliente), placa=placa, modelo=modelo, marca=marca,
                               ano=int(ano) if ano else None)
        VeiculoDAO().inserir(novo_veiculo)
        return redirect('listar_veiculos')
    return render(request, 'cadastrar_veiculo.html', {'clientes': clientes})


def editar_veiculo(request, id_veiculo):
    dao = VeiculoDAO()
    veiculos = dao.buscar_todos()
    veiculo_atual = next((v for v in veiculos if str(v.id_veiculo) == str(id_veiculo)), None)
    clientes = ClienteDAO().buscar_todos()
    if request.method == 'POST':
        veiculo_atual.id_cliente = int(request.POST.get('id_cliente'))
        veiculo_atual.placa = request.POST.get('placa')
        veiculo_atual.modelo = request.POST.get('modelo')
        veiculo_atual.marca = request.POST.get('marca')
        ano = request.POST.get('ano')
        veiculo_atual.ano = int(ano) if ano else None
        dao.atualizar(veiculo_atual)
        return redirect('listar_veiculos')
    return render(request, 'editar_veiculo.html', {'veiculo': veiculo_atual, 'clientes': clientes})


def deletar_veiculo(request, id_veiculo):
    VeiculoDAO().deletar(id_veiculo)
    return redirect('listar_veiculos')



# ESTOQUE (PEÇAS)
def listar_estoque(request):
    return render(request, 'listar_estoque.html', EstoqueService().painel())


def cadastrar_peca(request):
    if request.method == 'POST':
        nome_peca = request.POST.get('nome_peca')
        quantidade = request.POST.get('quantidade_disponivel')
        valor = request.POST.get('valor_unitario')
        nova_peca = Estoque(nome_peca=nome_peca, quantidade_disponivel=int(quantidade), valor_unitario=float(valor))
        try:
            EstoqueService().cadastrar(nova_peca)
            return redirect('listar_estoque')
        except RegraNegocioErro as e:
            return render(request, 'cadastrar_peca.html', {'erro': str(e), 'dados': request.POST})
    return render(request, 'cadastrar_peca.html')


def editar_peca(request, id_peca):
    dao = EstoqueDAO()
    pecas = dao.buscar_todos()
    peca_atual = next((p for p in pecas if str(p.id_peca) == str(id_peca)), None)
    if request.method == 'POST':
        peca_atual.nome_peca = request.POST.get('nome_peca')
        peca_atual.quantidade_disponivel = int(request.POST.get('quantidade_disponivel'))
        peca_atual.valor_unitario = float(request.POST.get('valor_unitario'))
        try:
            EstoqueService().atualizar(peca_atual)
            return redirect('listar_estoque')
        except RegraNegocioErro as e:
            return render(request, 'editar_peca.html', {'peca': peca_atual, 'erro': str(e)})
    return render(request, 'editar_peca.html', {'peca': peca_atual})


def deletar_peca(request, id_peca):
    EstoqueDAO().deletar(id_peca)
    return redirect('listar_estoque')



# ORDEM DE SERVIÇO
def listar_ordens(request):
    inicio = request.GET.get('inicio', '').strip()
    fim = request.GET.get('fim', '').strip()
    ordens, erro = OrdemService().listar(inicio, fim)
    return render(request, 'listar_ordens.html', {'ordens': ordens, 'inicio': inicio, 'fim': fim, 'erro': erro})


def cadastrar_ordem(request):
    if request.method == 'POST':
        id_oficina = request.POST.get('id_oficina')
        id_veiculo = request.POST.get('id_veiculo')
        descricao = request.POST.get('descricao_problema')
        mecanicos_selecionados = request.POST.getlist('mecanicos')
        nova_os = OrdemServico(
            id_oficina=int(id_oficina), id_veiculo=int(id_veiculo),
            data_abertura=date.today().strftime('%Y-%m-%d'), status='Aberta',
            descricao_problema=descricao, data_conclusao=None, valor_total=0.0
        )
        dao = OrdemServicoDAO()
        dao.inserir(nova_os, [int(m) for m in mecanicos_selecionados])
        return redirect('listar_ordens')

    oficinas = OficinaDAO().buscar_todos()
    veiculos = VeiculoDAO().buscar_todos()
    mecanicos = MecanicoDAO().buscar_todos()
    return render(request, 'cadastrar_ordem.html', {'oficinas': oficinas, 'veiculos': veiculos, 'mecanicos': mecanicos})


def editar_ordem(request, id_os):
    dao = OrdemServicoDAO()
    ordens = dao.buscar_todos()
    os_atual = next((o for o in ordens if str(o.id_os) == str(id_os)), None)

    if request.method == 'POST':
        os_atual.status = request.POST.get('status')
        os_atual.descricao_problema = request.POST.get('descricao_problema')

        data_conclusao = request.POST.get('data_conclusao')
        os_atual.data_conclusao = data_conclusao if data_conclusao else None

        valor = request.POST.get('valor_total')
        os_atual.valor_total = float(valor) if valor else 0.0

        dao.atualizar(os_atual)
        return redirect('listar_ordens')

    return render(request, 'editar_ordem.html', {'os': os_atual})

def deletar_ordem(request, id_os):
    OrdemServicoDAO().deletar(id_os)
    return redirect('listar_ordens')


# NOTAS FISCAIS
def listar_notas(request):
    return render(request, 'listar_notas.html', NotaFiscalService().painel())


def cadastrar_nota(request):
    ordens = OrdemServicoDAO().buscar_todos()
    if request.method == 'POST':
        id_os = request.POST.get('id_os')
        numero_nf = request.POST.get('numero_nf')
        valor_impostos = request.POST.get('valor_impostos')
        valor_liquido = request.POST.get('valor_liquido')
        nova_nf = NotaFiscal(id_os=int(id_os), numero_nf=numero_nf, valor_impostos=float(valor_impostos),
                             valor_liquido=float(valor_liquido))
        try:
            NotaFiscalService().emitir(nova_nf)
            return redirect('listar_notas')
        except RegraNegocioErro as e:
            return render(request, 'cadastrar_nota.html', {'ordens': ordens, 'erro': str(e), 'dados': request.POST})
    return render(request, 'cadastrar_nota.html', {'ordens': ordens})


def editar_nota(request, id_nota):
    dao = NotaFiscalDAO()
    notas = dao.buscar_todos()
    nota_atual = next((n for n in notas if str(n.id_nota) == str(id_nota)), None)
    ordens = OrdemServicoDAO().buscar_todos()
    if request.method == 'POST':
        nota_atual.id_os = int(request.POST.get('id_os'))
        nota_atual.numero_nf = request.POST.get('numero_nf')
        nota_atual.valor_impostos = float(request.POST.get('valor_impostos'))
        nota_atual.valor_liquido = float(request.POST.get('valor_liquido'))
        try:
            NotaFiscalService().atualizar(nota_atual)
            return redirect('listar_notas')
        except RegraNegocioErro as e:
            return render(request, 'editar_nota.html', {'nota': nota_atual, 'ordens': ordens, 'erro': str(e)})
    return render(request, 'editar_nota.html', {'nota': nota_atual, 'ordens': ordens})


def deletar_nota(request, id_nota):
    NotaFiscalDAO().deletar(id_nota)
    return redirect('listar_notas')



# RELATÓRIOS GERENCIAIS
def relatorios(request):
    servico = RelatorioService()
    return render(request, 'relatorios.html', {
        'especialidades': servico.especialidades(),
        'regras': servico.regras_integridade(),
    })
