"""Testes do Controle de Estoque com pytest.

Para rodar:  python -m pytest -v
(Antes, instale o pytest: pip install pytest)

Os testes cobrem as funcoes de logica pura (que so mexem com dados) e
a persistencia em arquivos. Para os testes que usam arquivos, usamos
uma pasta temporaria (tmp_path) e trocamos os caminhos do modulo
(monkeypatch), assim nenhum teste mexe nos arquivos de verdade.
"""

import json

import pytest

import estoque


# --- Fixture: usa uma pasta temporaria para os arquivos ---
@pytest.fixture
def arquivos_temporarios(tmp_path, monkeypatch):
    """Aponta ARQUIVO, ARQUIVO_HISTORICO e ARQUIVO_CSV para arquivos
    temporarios, para os testes nao tocarem nos arquivos reais."""
    monkeypatch.setattr(estoque, "ARQUIVO", tmp_path / "estoque.json")
    monkeypatch.setattr(
        estoque, "ARQUIVO_HISTORICO", tmp_path / "historico.json"
    )
    monkeypatch.setattr(estoque, "ARQUIVO_CSV", tmp_path / "estoque.csv")


# --- normalizar_nome ---
def test_normalizar_nome_tira_espacos_duplicados():
    assert estoque.normalizar_nome("  Parafuso   10mm ") == "parafuso 10mm"


def test_normalizar_nome_deixa_minusculo():
    assert estoque.normalizar_nome("Porca M8") == "porca m8"


# --- adicionar_item ---
def test_adicionar_item_novo():
    dados = {}
    mensagem = estoque.adicionar_item(dados, "parafuso", 10)
    assert dados == {"parafuso": 10}
    assert "parafuso" in mensagem


def test_adicionar_item_normaliza_o_nome():
    dados = {}
    estoque.adicionar_item(dados, "  Parafuso   10mm ", 5)
    assert "parafuso 10mm" in dados


def test_adicionar_item_existente_da_erro():
    dados = {"parafuso": 10}
    with pytest.raises(ValueError):
        estoque.adicionar_item(dados, "parafuso", 5)


def test_adicionar_item_com_quantidade_negativa_da_erro():
    dados = {}
    with pytest.raises(ValueError):
        estoque.adicionar_item(dados, "parafuso", -1)


# --- registrar_entrada ---
def test_entrada_aumenta_o_saldo():
    dados = {"parafuso": 10}
    estoque.registrar_entrada(dados, "parafuso", 5)
    assert dados["parafuso"] == 15


def test_entrada_de_item_inexistente_da_erro():
    dados = {}
    with pytest.raises(ValueError):
        estoque.registrar_entrada(dados, "parafuso", 5)


def test_entrada_com_quantidade_zero_da_erro():
    dados = {"parafuso": 10}
    with pytest.raises(ValueError):
        estoque.registrar_entrada(dados, "parafuso", 0)


# --- registrar_saida (sem saldo negativo) ---
def test_saida_diminui_o_saldo():
    dados = {"parafuso": 10}
    estoque.registrar_saida(dados, "parafuso", 4)
    assert dados["parafuso"] == 6


def test_saida_maior_que_o_saldo_da_erro_e_nao_muda_nada():
    dados = {"parafuso": 3}
    with pytest.raises(ValueError):
        estoque.registrar_saida(dados, "parafuso", 5)
    assert dados["parafuso"] == 3  # o saldo continua o mesmo


def test_saida_de_item_inexistente_da_erro():
    dados = {}
    with pytest.raises(ValueError):
        estoque.registrar_saida(dados, "parafuso", 1)


# --- remover_item ---
def test_remover_item():
    dados = {"parafuso": 10, "porca": 5}
    quantidade = estoque.remover_item(dados, "parafuso")
    assert quantidade == 10
    assert dados == {"porca": 5}


def test_remover_item_inexistente_da_erro():
    dados = {}
    with pytest.raises(ValueError):
        estoque.remover_item(dados, "parafuso")


# --- editar_item ---
def test_editar_quantidade():
    dados = {"parafuso": 10}
    estoque.editar_item(dados, "parafuso", nova_quantidade=25)
    assert dados == {"parafuso": 25}


def test_editar_nome():
    dados = {"parafuso": 10}
    estoque.editar_item(dados, "parafuso", novo_nome="parafuso 10mm")
    assert dados == {"parafuso 10mm": 10}


def test_editar_nome_para_um_que_ja_existe_da_erro():
    dados = {"parafuso": 10, "porca": 5}
    with pytest.raises(ValueError):
        estoque.editar_item(dados, "parafuso", novo_nome="porca")


def test_editar_com_quantidade_negativa_da_erro():
    dados = {"parafuso": 10}
    with pytest.raises(ValueError):
        estoque.editar_item(dados, "parafuso", nova_quantidade=-3)


# --- buscar_itens ---
def test_buscar_itens_encontra_por_parte_do_nome():
    dados = {"parafuso 10mm": 10, "parafuso 12mm": 5, "porca": 20}
    assert estoque.buscar_itens(dados, "parafuso") == [
        ("parafuso 10mm", 10),
        ("parafuso 12mm", 5),
    ]


def test_buscar_itens_sem_resultado():
    dados = {"parafuso": 10}
    assert estoque.buscar_itens(dados, "prego") == []


# --- estoque baixo e total ---
def test_itens_com_estoque_baixo():
    dados = {"parafuso": 3, "porca": 5, "prego": 50}
    # O limite e 5: itens com 5 ou menos entram na lista.
    assert estoque.itens_com_estoque_baixo(dados) == ["parafuso", "porca"]


def test_total_unidades():
    dados = {"parafuso": 10, "porca": 5}
    assert estoque.total_unidades(dados) == 15


# --- carregar_estoque e salvar_estoque ---
def test_salvar_e_carregar_estoque(arquivos_temporarios):
    dados = {"parafuso": 10}
    assert estoque.salvar_estoque(dados) is True
    assert estoque.carregar_estoque() == {"parafuso": 10}


def test_carregar_estoque_sem_arquivo_comeca_vazio(arquivos_temporarios):
    assert estoque.carregar_estoque() == {}


def test_carregar_estoque_com_json_invalido_comeca_vazio(
    arquivos_temporarios,
):
    estoque.ARQUIVO.write_text("{ isto nao e json", encoding="utf-8")
    assert estoque.carregar_estoque() == {}


def test_carregar_estoque_com_lista_em_vez_de_dicionario_comeca_vazio(
    arquivos_temporarios,
):
    estoque.ARQUIVO.write_text('["parafuso", "porca"]', encoding="utf-8")
    assert estoque.carregar_estoque() == {}


def test_carregar_estoque_com_valor_texto_comeca_vazio(
    arquivos_temporarios,
):
    estoque.ARQUIVO.write_text('{"parafuso": "dez"}', encoding="utf-8")
    assert estoque.carregar_estoque() == {}


def test_validar_estoque():
    assert estoque.validar_estoque({"parafuso": 10}) is True
    assert estoque.validar_estoque({}) is True
    assert estoque.validar_estoque(["parafuso"]) is False
    assert estoque.validar_estoque({"parafuso": "dez"}) is False
    assert estoque.validar_estoque({"parafuso": -1}) is False


# --- historico ---
def test_registrar_movimento_grava_com_data_e_hora(arquivos_temporarios):
    estoque.registrar_movimento("entrada", "parafuso", 5, 15)
    historico = estoque.carregar_historico()
    assert len(historico) == 1
    movimento = historico[0]
    assert movimento["tipo"] == "entrada"
    assert movimento["item"] == "parafuso"
    assert movimento["quantidade"] == 5
    assert movimento["saldo"] == 15
    assert "data_hora" in movimento


def test_historico_acumula_movimentos(arquivos_temporarios):
    estoque.registrar_movimento("cadastro", "parafuso", 10, 10)
    estoque.registrar_movimento("saida", "parafuso", 2, 8)
    assert len(estoque.carregar_historico()) == 2


# --- exportar_csv ---
def test_exportar_csv(arquivos_temporarios):
    dados = {"parafuso": 10, "porca": 5}
    total = estoque.exportar_csv(dados)
    assert total == 2
    texto = estoque.ARQUIVO_CSV.read_text(encoding="utf-8")
    assert "item,quantidade" in texto
    assert "parafuso,10" in texto
    assert "porca,5" in texto
