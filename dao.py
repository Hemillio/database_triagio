import pyodbc
from domain import Oficina, Cliente, Veiculo, Mecanico, Estoque, OrdemServico, ItemPecaServico, NotaFiscal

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
            print(f"🔴 ERRO AO INSERIR OFICINA: {e}")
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
            print(f"🔴 ERRO AO ATUALIZAR OFICINA: {e}")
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
            print(f"🔴 ERRO AO DELETAR OFICINA: {e}")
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
            print(f"🔴 ERRO AO INSERIR CLIENTE: {e}")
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

    def buscar_todos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id_cliente, nome, cpf_cnpj, telefone, email, endereco FROM cliente ORDER BY id_cliente")
        linhas = cursor.fetchall()
        lista = [Cliente(l[1], l[2], l[3], l[4], l[5], l[0]) for l in linhas]
        cursor.close()
        conn.close()
        return lista

    def atualizar(self, cliente):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "UPDATE cliente SET nome=?, cpf_cnpj=?, telefone=?, email=?, endereco=? WHERE id_cliente=?"
        try:
            cursor.execute(sql, (cliente.nome, cliente.cpf_cnpj, cliente.telefone, cliente.email, cliente.endereco, cliente.id_cliente))
            conn.commit()
        except Exception as e:
            print(f"🔴 ERRO AO ATUALIZAR CLIENTE: {e}")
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
            print(f"🔴 ERRO AO DELETAR CLIENTE: {e}")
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
            print(f"🔴 ERRO AO INSERIR VEÍCULO: {e}")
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
            print(f"🔴 ERRO AO ATUALIZAR VEÍCULO: {e}")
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
            print(f"🔴 ERRO AO DELETAR VEÍCULO: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


class MecanicoDAO(ConexaoBD):
    def inserir(self, mecanico):
        conn = self.conectar()
        cursor = conn.cursor()
        sql = "INSERT INTO mecanico (nome, especialidade) VALUES (?, ?) RETURNING id_mecanico"
        try:
            cursor.execute(sql, (mecanico.nome, mecanico.especialidade))
            mecanico.id_mecanico = cursor.fetchone()[0]
            conn.commit()
        except Exception as e:
            print(f"🔴 ERRO AO INSERIR MECÂNICO: {e}")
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
            print(f"🔴 ERRO AO ATUALIZAR MECÂNICO: {e}")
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
            print(f"🔴 ERRO AO DELETAR MECÂNICO: {e}")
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
            print(f"🔴 ERRO AO INSERIR PEÇA: {e}")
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
            print(f"🔴 ERRO AO ATUALIZAR PEÇA: {e}")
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
            print(f"🔴 ERRO AO DELETAR PEÇA: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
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
            print(f"🔴 ERRO AO INSERIR ORDEM DE SERVIÇO: {e}")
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
            print(f"🔴 ERRO AO ATUALIZAR ORDEM DE SERVIÇO: {e}")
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
            print(f"🔴 ERRO AO DELETAR ORDEM DE SERVIÇO: {e}")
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
            print(f"🔴 ERRO AO INSERIR ITEM/PEÇA: {e}")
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
            print(f"🔴 ERRO AO ATUALIZAR ITEM/PEÇA: {e}")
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
            print(f"🔴 ERRO AO DELETAR ITEM/PEÇA: {e}")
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
            print(f"🔴 ERRO AO INSERIR NOTA FISCAL: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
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
            print(f"🔴 ERRO AO ATUALIZAR NOTA FISCAL: {e}")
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
            print(f"🔴 ERRO AO DELETAR NOTA FISCAL: {e}")
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()
