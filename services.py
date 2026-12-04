"""Camada de negocio: valida entradas, traduz erros do banco em mensagens amigaveis
e orquestra os DAOs. Nao contem SQL."""
from datetime import date
from pyodbc import Error as DatabaseError
from dao import (ClienteDAO, VeiculoDAO, MecanicoDAO, EstoqueDAO, OrdemServicoDAO,
                 NotaFiscalDAO, RegrasIntegridadeDAO)


class RegraNegocioErro(Exception):
    """Erro com mensagem pronta para exibir ao usuario."""


def traduzir_erro_banco(e):
    msg = str(e)
    if "chk_estoque_positivo" in msg:
        return "Não foi possível salvar: a quantidade em estoque não pode ser negativa (restrição CHECK do banco)."
    if "Valor negativo" in msg:
        return "Não foi possível salvar: o valor líquido da nota fiscal não pode ser negativo (bloqueado pelo trigger do banco)."
    return "Não foi possível concluir a operação no banco de dados."


def _executar(operacao, *args):
    try:
        return operacao(*args)
    except DatabaseError as e:
        raise RegraNegocioErro(traduzir_erro_banco(e)) from e


class EstoqueService:
    def __init__(self):
        self.dao = EstoqueDAO()

    def cadastrar(self, peca):
        _executar(self.dao.inserir, peca)

    def atualizar(self, peca):
        _executar(self.dao.atualizar, peca)

    def painel(self):
        return {
            "pecas": self.dao.buscar_com_uso(),             # LEFT OUTER JOIN
            "mais_caras": self.dao.buscar_mais_caras(),     # SUBQUERY + MAX
            "preco_medio": self.dao.preco_medio(),          # AVG
        }


class NotaFiscalService:
    def __init__(self):
        self.dao = NotaFiscalDAO()

    def emitir(self, nf):
        _executar(self.dao.inserir, nf)

    def atualizar(self, nf):
        _executar(self.dao.atualizar, nf)

    def painel(self):
        return {"notas": self.dao.buscar_todos(),
                "faturamento_total": self.dao.faturamento_liquido_total()}  # SUM


class ClienteService:
    def listar(self, nome, ordem, somente_com_veiculos):
        return ClienteDAO().buscar_todos(nome, ordem, somente_com_veiculos)


class VeiculoService:
    def painel(self):
        dao = VeiculoDAO()
        return {
            "veiculos": dao.buscar_com_proprietario(),   # INNER JOIN
            "nome_modelo": dao.buscar_nome_e_modelo(),   # NATURAL JOIN
            "total": dao.contar(),                       # COUNT
            "por_marca": dao.contar_por_marca(),         # GROUP BY
        }


class OrdemService:
    def listar(self, inicio_txt, fim_txt):
        """Retorna (ordens, erro). Filtra por BETWEEN quando ha datas."""
        dao = OrdemServicoDAO()
        if not inicio_txt and not fim_txt:
            return dao.buscar_todos(), None
        try:
            inicio = date.fromisoformat(inicio_txt) if inicio_txt else date.min
            fim = date.fromisoformat(fim_txt) if fim_txt else date.max
        except ValueError:
            return [], "Data inválida. Use o seletor de datas."
        if inicio > fim:
            return [], "A data inicial não pode ser posterior à data final."
        return dao.buscar_por_periodo(inicio, fim), None


class RelatorioService:
    def regras_integridade(self):
        dao = RegrasIntegridadeDAO()
        trigger = dao.trigger_nota_existe()
        return {
            "check": dao.check_estoque_existe(),
            "trigger": trigger,
            "trigger_update": bool(trigger and "UPDATE" in trigger.upper()),
        }

    def especialidades(self):
        return MecanicoDAO().listar_especialidades()  # DISTINCT
