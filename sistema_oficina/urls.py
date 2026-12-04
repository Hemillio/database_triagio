from django.contrib import admin
from django.urls import path
from core.views import (
    pagina_inicial,
    listar_clientes, cadastrar_cliente, deletar_cliente, editar_cliente,
    listar_veiculos, cadastrar_veiculo, deletar_veiculo, editar_veiculo,
    listar_estoque, cadastrar_peca, deletar_peca, editar_peca,
    listar_ordens, cadastrar_ordem, deletar_ordem, editar_ordem,
    listar_notas, cadastrar_nota, deletar_nota, editar_nota,
    relatorios
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', pagina_inicial, name='home'),

    # Clientes
    path('clientes/', listar_clientes, name='listar_clientes'),
    path('clientes/novo/', cadastrar_cliente, name='cadastrar_cliente'),
    path('clientes/deletar/<int:id_cliente>/', deletar_cliente, name='deletar_cliente'),
    path('clientes/editar/<int:id_cliente>/', editar_cliente, name='editar_cliente'),

    # Veículos
    path('veiculos/', listar_veiculos, name='listar_veiculos'),
    path('veiculos/novo/', cadastrar_veiculo, name='cadastrar_veiculo'),
    path('veiculos/deletar/<int:id_veiculo>/', deletar_veiculo, name='deletar_veiculo'),
    path('veiculos/editar/<int:id_veiculo>/', editar_veiculo, name='editar_veiculo'),

    # Estoque (Peças)
    path('estoque/', listar_estoque, name='listar_estoque'),
    path('estoque/novo/', cadastrar_peca, name='cadastrar_peca'),
    path('estoque/deletar/<int:id_peca>/', deletar_peca, name='deletar_peca'),
    path('estoque/editar/<int:id_peca>/', editar_peca, name='editar_peca'),

    # Ordens de Serviço
    path('ordens/', listar_ordens, name='listar_ordens'),
    path('ordens/nova/', cadastrar_ordem, name='cadastrar_ordem'),
    path('ordens/deletar/<int:id_os>/', deletar_ordem, name='deletar_ordem'),
    path('ordens/editar/<int:id_os>/', editar_ordem, name='editar_ordem'),

    # Notas Fiscais
    path('notas/', listar_notas, name='listar_notas'),
    path('notas/nova/', cadastrar_nota, name='cadastrar_nota'),
    path('notas/deletar/<int:id_nota>/', deletar_nota, name='deletar_nota'),
    path('notas/editar/<int:id_nota>/', editar_nota, name='editar_nota'),

    # Relatórios
    path('relatorios/', relatorios, name='relatorios'),
]