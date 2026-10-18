# domain.py

class Oficina:
    def __init__(self, nome_fantasia, cnpj, endereco=None, id_oficina=None):
        self.id_oficina = id_oficina
        self.nome_fantasia = nome_fantasia
        self.cnpj = cnpj
        self.endereco = endereco

class Cliente:
    def __init__(self, nome, cpf_cnpj, telefone, email=None, endereco=None, id_cliente=None):
        self.id_cliente = id_cliente
        self.nome = nome
        self.cpf_cnpj = cpf_cnpj
        self.telefone = telefone
        self.email = email
        self.endereco = endereco

class Veiculo:
    def __init__(self, id_cliente, placa, modelo, marca=None, ano=None, id_veiculo=None):
        self.id_veiculo = id_veiculo
        self.id_cliente = id_cliente
        self.placa = placa
        self.modelo = modelo
        self.marca = marca
        self.ano = ano

class Mecanico:
    def __init__(self, nome, especialidade=None, id_mecanico=None):
        self.id_mecanico = id_mecanico
        self.nome = nome
        self.especialidade = especialidade

class Estoque:
    def __init__(self, nome_peca, quantidade_disponivel, valor_unitario, id_peca=None):
        self.id_peca = id_peca
        self.nome_peca = nome_peca
        self.quantidade_disponivel = quantidade_disponivel
        self.valor_unitario = valor_unitario

class OrdemServico:
    def __init__(self, id_oficina, id_veiculo, data_abertura, status, descricao_problema, data_conclusao=None, valor_total=None, id_os=None):
        self.id_os = id_os
        self.id_oficina = id_oficina
        self.id_veiculo = id_veiculo
        self.data_abertura = data_abertura
        self.data_conclusao = data_conclusao
        self.status = status
        self.descricao_problema = descricao_problema
        self.valor_total = valor_total

class ItemPecaServico:
    def __init__(self, id_os, tipo_item, quantidade, valor_unitario, id_peca=None, descricao=None, id_item=None):
        self.id_item = id_item
        self.id_os = id_os
        self.id_peca = id_peca
        self.tipo_item = tipo_item # 'PECA' ou 'SERVICO'
        self.descricao = descricao
        self.quantidade = quantidade
        self.valor_unitario = valor_unitario

class NotaFiscal:
    def __init__(self, id_os, numero_nf, valor_impostos, valor_liquido, id_nota=None):
        self.id_os = id_os
        self.numero_nf = numero_nf
        self.valor_impostos = valor_impostos
        self.valor_liquido = valor_liquido
        self.id_nota = id_nota