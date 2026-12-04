import pyodbc
from domain import Oficina, Cliente, Veiculo, Mecanico, Estoque, OrdemServico, ItemPecaServico, NotaFiscal

def registrar_erro(mensagem):
    """Log no console; tolera consoles Windows que nao suportam todos os caracteres."""
    try:
        print(f"[ERRO] {mensagem}")
    except UnicodeEncodeError:
        print(f"[ERRO] {mensagem}".encode("ascii", "replace").decode("ascii"))


class ConexaoBD:
    def conectar(self):
        return pyodbc.connect(
            "DRIVER={PostgreSQL Unicode};"
            "SERVER=localhost;"
            "PORT=5432;"
            "DATABASE=triagio;"
            "UID=postgres;"
            "PWD=1905;"
        )


# DAOs DE CADASTRO
class OficinaDAO(ConexaoBD):
    def inserir(self, oficina):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO oficina (nome_fantasia, cnpj, endereco) VALUES (?, ?, ?) RETURNING id_oficina"
        try:
            cursor.execute(sql, (oficina.nome_fantasia, oficina.cnpj, oficina.endereco))
            oficina.id_oficina = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR OFICINA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def cpf_ja_existe(self, cpf_cnpj):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_cliente FROM cliente WHERE cpf_cnpj=?", (cpf_cnpj,))
        resultado = cursor.fetchone()
        cursor.close()
        conn.close()
        if resultado:
            return True
        return False

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_oficina, nome_fantasia, cnpj, endereco FROM oficina ORDER BY id_oficina")
        linhas = cursor.fetchall()
        lista = [Oficina(l[1], l[2], l[3], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista

    def atualizar(self, oficina):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "UPDATE oficina SET nome_fantasia=?, cnpj=?, endereco=? WHERE id_oficina=?"
        try:
            cursor.execute(sql, (oficina.nome_fantasia, oficina.cnpj, oficina.endereco, oficina.id_oficina))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR OFICINA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_oficina):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM oficina WHERE id_oficina=?", (id_oficina,))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR OFICINA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


class ClienteDAO(ConexaoBD):
    def inserir(self, cliente):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO cliente (nome, cpf_cnpj, telefone, email, endereco) VALUES (?, ?, ?, ?, ?) RETURNING id_cliente"
        try:
            cursor.execute(sql, (cliente.nome, cliente.cpf_cnpj, cliente.telefone, cliente.email, cliente.endereco))
            cliente.id_cliente = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR CLIENTE: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def cpf_ja_existe(self, cpf_cnpj):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_cliente FROM cliente WHERE cpf_cnpj=?", (cpf_cnpj,))
        resultado = cursor.fetchone()
        cursor.close()
        conn.close()
        return True if resultado else False

    ORDENACOES = {
        "id": "id_cliente",
        "nome_asc": "nome ASC, id_cliente",
        "nome_desc": "nome DESC, id_cliente",
    }

    def buscar_todos(self, nome="", ordem="id", somente_com_veiculos=False):
        sql = "SELECT id_cliente, nome, cpf_cnpj, telefone, email, endereco FROM cliente"
        condicoes = []
        parametros = []
        if nome:  # LIKE
            termo = nome.replace("!", "!!").replace("%", "!%").replace("_", "!_")
            condicoes.append("LOWER(nome) LIKE LOWER(?) ESCAPE '!'")
            parametros.append(f"%{termo}%")
        if somente_com_veiculos:  # INTERSECT: ids que estao em cliente E em veiculo
            condicoes.append("""id_cliente IN (
                SELECT id_cliente FROM cliente
                INTERSECT
                SELECT id_cliente FROM veiculo)""")
        if condicoes:
            sql += " WHERE " + " AND ".join(condicoes)
        # ORDER BY (valor vem de lista fixa, nunca direto do usuario)
        sql += " ORDER BY " + self.ORDENACOES.get(ordem, self.ORDENACOES["id"])

        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, parametros)
            return [Cliente(nome, cpf, telefone, email, endereco, id_cliente)
                    for id_cliente, nome, cpf, telefone, email, endereco in cursor.fetchall()]
        finally:
            conn.close()

    def atualizar(self, cliente):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "UPDATE cliente SET nome=?, cpf_cnpj=?, telefone=?, email=?, endereco=? WHERE id_cliente=?"
        try:
            cursor.execute(sql, (cliente.nome, cliente.cpf_cnpj, cliente.telefone, cliente.email, cliente.endereco, cliente.id_cliente))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR CLIENTE: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_cliente):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM cliente WHERE id_cliente=?", (id_cliente,))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR CLIENTE: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


class VeiculoDAO(ConexaoBD):
    def inserir(self, veiculo):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO veiculo (id_cliente, placa, modelo, marca, ano) VALUES (?, ?, ?, ?, ?) RETURNING id_veiculo"
        try:
            cursor.execute(sql, (veiculo.id_cliente, veiculo.placa, veiculo.modelo, veiculo.marca, veiculo.ano))
            veiculo.id_veiculo = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR VEÍCULO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_veiculo, id_cliente, placa, modelo, marca, ano FROM veiculo ORDER BY id_veiculo")
        linhas = cursor.fetchall()
        lista = [Veiculo(l[1], l[2], l[3], l[4], l[5], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista

    def atualizar(self, veiculo):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "UPDATE veiculo SET id_cliente=?, placa=?, modelo=?, marca=?, ano=? WHERE id_veiculo=?"
        try:
            cursor.execute(sql, (veiculo.id_cliente, veiculo.placa, veiculo.modelo, veiculo.marca, veiculo.ano, veiculo.id_veiculo))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR VEÍCULO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_veiculo):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM veiculo WHERE id_veiculo=?", (id_veiculo,))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR VEÍCULO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


    def buscar_com_proprietario(self):
        """INNER JOIN: veiculo x cliente (somente veiculos que possuem proprietario)."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT v.id_veiculo, v.placa, v.modelo, v.marca, v.ano,
                       c.id_cliente, c.nome, c.telefone
                FROM veiculo AS v
                INNER JOIN cliente AS c ON c.id_cliente = v.id_cliente
                ORDER BY v.id_veiculo
            """)
            return cursor.fetchall()
        finally:
            conn.close()

    def buscar_nome_e_modelo(self):
        """NATURAL JOIN: junta cliente e veiculo pela unica coluna em comum (id_cliente)."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nome, modelo
                FROM cliente NATURAL JOIN veiculo
                ORDER BY nome, modelo
            """)
            return cursor.fetchall()
        finally:
            conn.close()

    def contar(self):
        """COUNT: total de veiculos cadastrados."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM veiculo")
            return cursor.fetchone()[0]
        finally:
            conn.close()

    def contar_por_marca(self):
        """GROUP BY: quantidade de veiculos por marca."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COALESCE(marca, 'Não informada') AS marca, COUNT(*) AS quantidade
                FROM veiculo
                GROUP BY marca
                ORDER BY quantidade DESC, marca
            """)
            return cursor.fetchall()
        finally:
            conn.close()


class MecanicoDAO(ConexaoBD):
    def listar_especialidades(self):
        """DISTINCT: especialidades sem repeticao."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DISTINCT especialidade
                FROM mecanico
                WHERE especialidade IS NOT NULL
                ORDER BY especialidade
            """)
            return [linha[0] for linha in cursor.fetchall()]
        finally:
            conn.close()


    def inserir(self, mecanico):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO mecanico (nome, especialidade) VALUES (?, ?) RETURNING id_mecanico"
        try:
            cursor.execute(sql, (mecanico.nome, mecanico.especialidade))
            mecanico.id_mecanico = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR MECÂNICO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_mecanico, nome, especialidade FROM mecanico ORDER BY id_mecanico")
        linhas = cursor.fetchall()
        lista = [Mecanico(l[1], l[2], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista

    def atualizar(self, mecanico):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "UPDATE mecanico SET nome=?, especialidade=? WHERE id_mecanico=?"
        try:
            cursor.execute(sql, (mecanico.nome, mecanico.especialidade, mecanico.id_mecanico))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR MECÂNICO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_mecanico):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM mecanico WHERE id_mecanico=?", (id_mecanico,))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR MECÂNICO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


class EstoqueDAO(ConexaoBD):
    def inserir(self, peca):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO estoque (nome_peca, quantidade_disponivel, valor_unitario) VALUES (?, ?, ?) RETURNING id_peca"
        try:
            cursor.execute(sql, (peca.nome_peca, peca.quantidade_disponivel, peca.valor_unitario))
            peca.id_peca = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR PEÇA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_peca, nome_peca, quantidade_disponivel, valor_unitario FROM estoque ORDER BY id_peca")
        linhas = cursor.fetchall()
        lista = [Estoque(l[1], l[2], l[3], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista

    def atualizar(self, peca):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "UPDATE estoque SET nome_peca=?, quantidade_disponivel=?, valor_unitario=? WHERE id_peca=?"
        try:
            cursor.execute(sql, (peca.nome_peca, peca.quantidade_disponivel, peca.valor_unitario, peca.id_peca))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR PEÇA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_peca):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM estoque WHERE id_peca=?", (id_peca,))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR PEÇA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


    def buscar_com_uso(self):
        """LEFT OUTER JOIN: todas as pecas, inclusive as que nunca foram usadas em uma OS."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT e.id_peca, e.nome_peca, e.quantidade_disponivel, e.valor_unitario,
                       COALESCE(SUM(i.quantidade), 0) AS qtd_utilizada
                FROM estoque AS e
                LEFT OUTER JOIN item_peca_servico AS i ON i.id_peca = e.id_peca
                GROUP BY e.id_peca, e.nome_peca, e.quantidade_disponivel, e.valor_unitario
                ORDER BY e.id_peca
            """)
            return cursor.fetchall()
        finally:
            conn.close()

    def buscar_mais_caras(self):
        """SUBQUERY + MAX: peca(s) com o maior valor unitario."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_peca, nome_peca, valor_unitario
                FROM estoque
                WHERE valor_unitario = (SELECT MAX(valor_unitario) FROM estoque)
                ORDER BY id_peca
            """)
            return cursor.fetchall()
        finally:
            conn.close()

    def preco_medio(self):
        """AVG: preco medio das pecas."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT AVG(valor_unitario) FROM estoque")
            return cursor.fetchone()[0]
        finally:
            conn.close()


# DAOs TRANSACIONAIS (INSERIR E BUSCAR)
class OrdemServicoDAO(ConexaoBD):
    def buscar_recentes(self):
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT os.id_os, v.modelo, v.placa, os.data_abertura, os.status
                FROM ordem_servico AS os
                JOIN veiculo AS v ON v.id_veiculo = os.id_veiculo
                ORDER BY os.data_abertura DESC NULLS LAST, os.id_os DESC
                LIMIT 5
            """)
            return cursor.fetchall()
        finally:
            conn.close()

    def buscar_por_periodo(self, inicio, fim):
        """BETWEEN: ordens abertas entre duas datas (inclusive)."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_os, id_oficina, id_veiculo, data_abertura, status,
                       descricao_problema, data_conclusao, valor_total
                FROM ordem_servico
                WHERE data_abertura BETWEEN ? AND ?
                ORDER BY data_abertura, id_os
            """, (inicio, fim))
            return [OrdemServico(l[1], l[2], l[3], l[4], l[5], l[6], l[7], l[0])
                    for l in cursor.fetchall()]
        finally:
            conn.close()

    def inserir(self, os, lista_ids_mecanicos):
        conn = self.conectar()
        cursor = conn.cursor()
        sql_os = "INSERT INTO ordem_servico (id_oficina, id_veiculo, data_abertura, status, descricao_problema) VALUES (?, ?, ?, ?, ?) RETURNING id_os"
        try:
            cursor.execute(sql_os, (os.id_oficina, os.id_veiculo, os.data_abertura, os.status, os.descricao_problema))
            os.id_os = cursor.fetchone()[0]
            sql_mec = "INSERT INTO os_mecanico (id_os, id_mecanico) VALUES (?, ?)"
            for id_mec in lista_ids_mecanicos:
                cursor.execute(sql_mec, (os.id_os, id_mec))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR ORDEM DE SERVIÇO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def atualizar(self, os):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = """UPDATE ordem_servico 
                 SET id_oficina=?, id_veiculo=?, data_abertura=?, status=?, descricao_problema=?, data_conclusao=?, valor_total=? 
                 WHERE id_os=?"""
        try:
            cursor.execute(sql, (os.id_oficina, os.id_veiculo, os.data_abertura, os.status, os.descricao_problema,
                                 os.data_conclusao, os.valor_total, os.id_os))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR ORDEM DE SERVIÇO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_os):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            # 1. Desvincula os mecânicos desta OS
            cursor.execute("DELETE FROM os_mecanico WHERE id_os=?", (id_os,))

            # 2. Apaga as notas fiscais vinculadas a esta OS (se houver)
            cursor.execute("DELETE FROM nota_fiscal WHERE id_os=?", (id_os,))

            # 3. Apaga os itens e peças vinculados a esta OS (se houver)
            cursor.execute("DELETE FROM item_peca_servico WHERE id_os=?", (id_os,))

            # 4. Finalmente, apaga a Ordem de Serviço
            cursor.execute("DELETE FROM ordem_servico WHERE id_os=?", (id_os,))

            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR ORDEM DE SERVIÇO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_os, id_oficina, id_veiculo, data_abertura, status, descricao_problema, data_conclusao, valor_total FROM ordem_servico ORDER BY id_os")
        linhas = cursor.fetchall()
        lista = [OrdemServico(l[1], l[2], l[3], l[4], l[5], l[6], l[7], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista


class ItemPecaServicoDAO(ConexaoBD):
    def inserir(self, item):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO item_peca_servico (id_os, id_peca, tipo_item, descricao, quantidade, valor_unitario) VALUES (?, ?, ?, ?, ?, ?) RETURNING id_item"
        try:
            cursor.execute(sql, (item.id_os, item.id_peca, item.tipo_item, item.descricao, item.quantidade, item.valor_unitario))
            item.id_item = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR ITEM/PEÇA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_item, id_os, id_peca, tipo_item, descricao, quantidade, valor_unitario FROM item_peca_servico ORDER BY id_item")
        linhas = cursor.fetchall()
        lista = [ItemPecaServico(l[1], l[2], l[3], l[4], l[5], l[6], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista

    def atualizar(self, item):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = """UPDATE item_peca_servico 
                 SET id_os=?, id_peca=?, tipo_item=?, descricao=?, quantidade=?, valor_unitario=? 
                 WHERE id_item=?"""
        try:
            cursor.execute(sql, (item.id_os, item.id_peca, item.tipo_item, item.descricao, item.quantidade,
                                 item.valor_unitario, item.id_item))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR ITEM/PEÇA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_item):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM item_peca_servico WHERE id_item=?", (id_item,))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR ITEM/PEÇA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


class NotaFiscalDAO(ConexaoBD):
    def inserir(self, nf):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO nota_fiscal (id_os, numero_nf, valor_impostos, valor_liquido) VALUES (?, ?, ?, ?) RETURNING id_nota"
        try:
            cursor.execute(sql, (nf.id_os, nf.numero_nf, nf.valor_impostos, nf.valor_liquido))
            nf.id_nota = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO INSERIR NOTA FISCAL: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def faturamento_liquido_total(self):
        """SUM: faturamento liquido total das notas fiscais."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COALESCE(SUM(valor_liquido), 0) FROM nota_fiscal")
            return cursor.fetchone()[0]
        finally:
            conn.close()

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_nota, id_os, numero_nf, valor_impostos, valor_liquido FROM nota_fiscal ORDER BY id_nota")
        linhas = cursor.fetchall()
        lista = [NotaFiscal(l[1], l[2], l[3], l[4], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista

    def atualizar(self, nf):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "UPDATE nota_fiscal SET id_os=?, numero_nf=?, valor_impostos=?, valor_liquido=? WHERE id_nota=?"
        try:
            cursor.execute(sql, (nf.id_os, nf.numero_nf, nf.valor_impostos, nf.valor_liquido, nf.id_nota))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO ATUALIZAR NOTA FISCAL: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def deletar(self, id_nota):
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM nota_fiscal WHERE id_nota=?", (id_nota,))
            conn.commit()
        except Exception as e:
            registrar_erro(f"ERRO AO DELETAR NOTA FISCAL: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


class RegrasIntegridadeDAO(ConexaoBD):
    """Consulta o catalogo do PostgreSQL para confirmar as regras (CHECK e TRIGGER) ativas."""

    def check_estoque_existe(self):
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pg_get_constraintdef(oid)
                FROM pg_constraint
                WHERE conname = ? AND contype = 'c' AND conrelid = 'estoque'::regclass
            """, ("chk_estoque_positivo",))
            linha = cursor.fetchone()
            return linha[0] if linha else None
        finally:
            conn.close()

    def trigger_nota_existe(self):
        """Retorna o evento(s) cobertos pelo trigger trg_nf, ou None se nao existir."""
        conn = self.conectar()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pg_get_triggerdef(oid)
                FROM pg_trigger
                WHERE tgname = ? AND tgrelid = 'nota_fiscal'::regclass AND NOT tgisinternal
            """, ("trg_nf",))
            linha = cursor.fetchone()
            return linha[0] if linha else None
        finally:
            conn.close()
