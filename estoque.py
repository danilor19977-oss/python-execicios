# python-execicios
"""Controle de Estoque simples - projeto de estudo em Python.

Inspirado na rotina de almoxarifado: cadastrar itens, dar entrada,
dar saida, consultar o saldo e ver alertas de estoque baixo.
Os dados ficam salvos no arquivo estoque.json e o historico de
movimentacoes fica em historico.json.

Requer Python 3.8 ou superior. Para rodar os testes, instale o pytest:
    pip install pytest
    python -m pytest

O programa foi organizado em 3 camadas para ficar facil de testar:
    1. LOGICA PURA: funcoes que so mexem com dados (dicionarios e
       listas) e nao falam com o usuario. Ex.: adicionar_item,
       registrar_saida, buscar_itens. Sao essas que os testes cobrem.
    2. PERSISTENCIA: funcoes que leem e gravam arquivos (JSON e CSV).
       Ex.: carregar_estoque, salvar_estoque, exportar_csv.
    3. INTERFACE: funcoes que conversam com o usuario pelo terminal
       (input/print) e chamam as outras duas. Ex.: ler_nome, main.
"""

import csv
import json
from datetime import datetime
from pathlib import Path

# --- Constantes: arquivos usados e limite de estoque baixo ---
ARQUIVO = Path("estoque.json")
ARQUIVO_HISTORICO = Path("historico.json")
ARQUIVO_CSV = Path("estoque.csv")
LIMITE_BAIXO = 5


# =====================================================================
# 1. LOGICA PURA (so dados, sem input/print nem arquivos)
# =====================================================================

def normalizar_nome(nome):
    """Padroniza o nome de um item.

    Deixa tudo em minusculo e troca espacos duplicados por um espaco so.
    Exemplo: "  Parafuso   10mm " vira "parafuso 10mm".
    """
    return " ".join(nome.strip().lower().split())


def validar_estoque(dados):
    """Confere se o conteudo lido do arquivo e um estoque valido.

    Um estoque valido e um dicionario em que cada chave e o nome do item
    (texto) e cada valor e a quantidade (numero inteiro).
    Devolve True se for valido e False se nao for.
    """
    if not isinstance(dados, dict):
        return False
    for nome, quantidade in dados.items():
        # bool e um tipo de int em Python, por isso o teste extra.
        if not isinstance(nome, str) or not isinstance(quantidade, int):
            return False
        if isinstance(quantidade, bool) or quantidade < 0:
            return False
    return True


def adicionar_item(estoque, nome, quantidade):
    """Cadastra um item novo no estoque.

    Devolve uma mensagem de confirmacao. Se o item ja existir ou a
    quantidade for invalida, levanta ValueError com o motivo.
    """
    nome = normalizar_nome(nome)
    if not nome:
        raise ValueError("O nome nao pode ficar vazio.")
    if quantidade < 0:
        raise ValueError("A quantidade inicial nao pode ser negativa.")
    if nome in estoque:
        raise ValueError(
            f"'{nome}' ja existe com {estoque[nome]} unidade(s). "
            "Use a opcao de entrada."
        )
    estoque[nome] = quantidade
    return f"Item '{nome}' cadastrado com {quantidade} unidade(s)."


def registrar_entrada(estoque, nome, quantidade):
    """Soma uma quantidade ao saldo de um item.

    Devolve uma mensagem com o novo saldo. Se o item nao existir ou a
    quantidade for menor que 1, levanta ValueError com o motivo.
    """
    nome = normalizar_nome(nome)
    if nome not in estoque:
        raise ValueError(f"Item '{nome}' nao encontrado.")
    if quantidade < 1:
        raise ValueError("A quantidade que entrou deve ser no minimo 1.")
    estoque[nome] += quantidade
    return f"Entrada registrada. Saldo de '{nome}': {estoque[nome]}."


def registrar_saida(estoque, nome, quantidade):
    """Subtrai uma quantidade do saldo de um item.

    Nunca deixa o saldo negativo: se a quantidade for maior que o saldo,
    levanta ValueError. Devolve uma mensagem com o novo saldo.
    """
    nome = normalizar_nome(nome)
    if nome not in estoque:
        raise ValueError(f"Item '{nome}' nao encontrado.")
    if quantidade < 1:
        raise ValueError("A quantidade que saiu deve ser no minimo 1.")
    if quantidade > estoque[nome]:
        raise ValueError(f"Saldo insuficiente. Disponivel: {estoque[nome]}.")
    estoque[nome] -= quantidade
    return f"Saida registrada. Saldo de '{nome}': {estoque[nome]}."


def remover_item(estoque, nome):
    """Remove um item do estoque e devolve a quantidade que ele tinha.

    Se o item nao existir, levanta ValueError.
    """
    nome = normalizar_nome(nome)
    if nome not in estoque:
        raise ValueError(f"Item '{nome}' nao encontrado.")
    quantidade = estoque.pop(nome)
    return quantidade


def editar_item(estoque, nome, novo_nome=None, nova_quantidade=None):
    """Edita um item: renomeia e/ou ajusta a quantidade.

    Passe novo_nome para renomear e nova_quantidade para mudar o saldo.
    Da para mudar so um dos dois. Levanta ValueError se o item nao
    existir, se o novo nome ja estiver em uso ou se a nova quantidade
    for negativa. Devolve uma mensagem com o resultado.
    """
    nome = normalizar_nome(nome)
    if nome not in estoque:
        raise ValueError(f"Item '{nome}' nao encontrado.")
    if novo_nome is not None:
        novo_nome = normalizar_nome(novo_nome)
        if not novo_nome:
            raise ValueError("O novo nome nao pode ficar vazio.")
        if novo_nome != nome and novo_nome in estoque:
            raise ValueError(f"Ja existe um item chamado '{novo_nome}'.")
    if nova_quantidade is not None and nova_quantidade < 0:
        raise ValueError("A quantidade nao pode ser negativa.")

    quantidade = estoque.pop(nome)
    if nova_quantidade is not None:
        quantidade = nova_quantidade
    nome_final = novo_nome if novo_nome is not None else nome
    estoque[nome_final] = quantidade
    return f"Item atualizado: '{nome_final}' com {quantidade} unidade(s)."


def buscar_itens(estoque, termo):
    """Busca itens cujo nome contem o termo digitado.

    Devolve uma lista de pares (nome, quantidade), em ordem alfabetica.
    A busca ignora maiusculas e espacos duplicados.
    """
    termo = normalizar_nome(termo)
    return sorted(
        (nome, quantidade)
        for nome, quantidade in estoque.items()
        if termo in nome
    )


def itens_com_estoque_baixo(estoque):
    """Devolve a lista de nomes com quantidade igual ou abaixo do limite."""
    return sorted(
        nome for nome, quantidade in estoque.items()
        if quantidade <= LIMITE_BAIXO
    )


def total_unidades(estoque):
    """Devolve o total de unidades somando todos os itens."""
    return sum(estoque.values())


# =====================================================================
# 2. PERSISTENCIA (ler e gravar arquivos)
# =====================================================================

def carregar_estoque(caminho=None):
    """Le o estoque salvo no arquivo. Se nao existir ou estiver com
    dados invalidos, avisa e comeca com o estoque vazio.

    O caminho usa o ARQUIVO padrao quando nao e informado. (O valor
    padrao e None e resolvido aqui dentro de proposito: se fosse
    caminho=ARQUIVO, o caminho ficaria fixo na hora em que o Python
    le o arquivo, e os testes nao conseguiriam trocar o arquivo.)
    """
    if caminho is None:
        caminho = ARQUIVO
    if caminho.exists():
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
            if validar_estoque(dados):
                return dados
            print("Aviso: o arquivo de estoque estava com dados invalidos. "
                  "Comecando vazio.")
        except (json.JSONDecodeError, OSError):
            print("Aviso: nao foi possivel ler o arquivo. Comecando vazio.")
    return {}


def salvar_estoque(estoque, caminho=None):
    """Grava o estoque no arquivo.

    Devolve True se conseguiu salvar e False se deu algum erro (nesse
    caso mostra uma mensagem amigavel em vez de quebrar o programa).
    """
    if caminho is None:
        caminho = ARQUIVO
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(estoque, f, ensure_ascii=False, indent=2)
        return True
    except OSError:
        print("Aviso: nao foi possivel salvar o arquivo de estoque. "
              "Suas alteracoes podem ser perdidas ao fechar o programa.")
        return False


def carregar_historico(caminho=None):
    """Le o historico de movimentacoes. Se nao existir ou estiver
    invalido, comeca com uma lista vazia."""
    if caminho is None:
        caminho = ARQUIVO_HISTORICO
    if caminho.exists():
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
            if isinstance(dados, list):
                return dados
        except (json.JSONDecodeError, OSError):
            pass
    return []


def salvar_historico(historico, caminho=None):
    """Grava o historico de movimentacoes. Devolve True se conseguiu."""
    if caminho is None:
        caminho = ARQUIVO_HISTORICO
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(historico, f, ensure_ascii=False, indent=2)
        return True
    except OSError:
        print("Aviso: nao foi possivel salvar o historico de movimentacoes.")
        return False


def registrar_movimento(tipo, nome, quantidade, saldo, caminho=None):
    """Registra uma movimentacao no historico, com data e hora.

    tipo pode ser: "cadastro", "entrada", "saida", "remocao" ou "edicao".
    """
    if caminho is None:
        caminho = ARQUIVO_HISTORICO
    historico = carregar_historico(caminho)
    historico.append({
        "data_hora": datetime.now().isoformat(timespec="seconds"),
        "tipo": tipo,
        "item": nome,
        "quantidade": quantidade,
        "saldo": saldo,
    })
    salvar_historico(historico, caminho)


def exportar_csv(estoque, caminho=None):
    """Exporta o estoque para um arquivo CSV (abre no Excel).

    Devolve a quantidade de itens exportados. Se der erro ao gravar,
    mostra um aviso e devolve 0.
    """
    if caminho is None:
        caminho = ARQUIVO_CSV
    try:
        with open(caminho, "w", encoding="utf-8", newline="") as f:
            escritor = csv.writer(f)
            escritor.writerow(["item", "quantidade"])
            for nome, quantidade in sorted(estoque.items()):
                escritor.writerow([nome, quantidade])
        return len(estoque)
    except OSError:
        print("Aviso: nao foi possivel criar o arquivo CSV.")
        return 0


# =====================================================================
# 3. INTERFACE (conversa com o usuario pelo terminal)
# =====================================================================

def ler_inteiro(mensagem, minimo=0):
    """Pede um numero inteiro ate o usuario digitar um valor valido."""
    while True:
        texto = input(mensagem).strip()
        try:
            valor = int(texto)
        except ValueError:
            print("Digite um numero inteiro valido.")
            continue
        if valor < minimo:
            print(f"O valor deve ser no minimo {minimo}.")
            continue
        return valor


def ler_nome(mensagem):
    """Pede o nome de um item e padroniza (minusculo, sem espacos extras)."""
    while True:
        nome = normalizar_nome(input(mensagem))
        if nome:
            return nome
        print("O nome nao pode ficar vazio.")


def cadastrar_item(estoque):
    nome = ler_nome("Nome do item: ")
    quantidade = ler_inteiro("Quantidade inicial: ", minimo=0)
    try:
        mensagem = adicionar_item(estoque, nome, quantidade)
    except ValueError as erro:
        print(erro)
        return
    if salvar_estoque(estoque):
        registrar_movimento("cadastro", nome, quantidade, estoque[nome])
    print(mensagem)


def dar_entrada(estoque):
    nome = ler_nome("Nome do item: ")
    quantidade = ler_inteiro("Quantidade que entrou: ", minimo=1)
    try:
        mensagem = registrar_entrada(estoque, nome, quantidade)
    except ValueError as erro:
        print(erro)
        return
    if salvar_estoque(estoque):
        registrar_movimento("entrada", nome, quantidade, estoque[nome])
    print(mensagem)


def dar_saida(estoque):
    nome = ler_nome("Nome do item: ")
    quantidade = ler_inteiro("Quantidade que saiu: ", minimo=1)
    try:
        mensagem = registrar_saida(estoque, nome, quantidade)
    except ValueError as erro:
        print(erro)
        return
    if salvar_estoque(estoque):
        registrar_movimento("saida", nome, quantidade, estoque[nome])
    print(mensagem)
    if estoque[nome] <= LIMITE_BAIXO:
        print(f"ATENCAO: estoque baixo de '{nome}'!")


def remover_item_menu(estoque):
    nome = ler_nome("Nome do item a remover: ")
    try:
        quantidade = remover_item(estoque, nome)
    except ValueError as erro:
        print(erro)
        return
    if salvar_estoque(estoque):
        registrar_movimento("remocao", nome, quantidade, 0)
    print(f"Item '{nome}' removido (tinha {quantidade} unidade(s)).")


def editar_item_menu(estoque):
    nome = ler_nome("Nome do item a editar: ")
    if normalizar_nome(nome) not in estoque:
        print(f"Item '{nome}' nao encontrado.")
        return
    print("Deixe em branco o que voce nao quiser mudar.")
    novo_nome = normalizar_nome(input("Novo nome (ou Enter para manter): "))
    texto_quantidade = input("Nova quantidade (ou Enter para manter): ").strip()
    nova_quantidade = None
    if texto_quantidade:
        try:
            nova_quantidade = int(texto_quantidade)
        except ValueError:
            print("Quantidade invalida. Edicao cancelada.")
            return
    try:
        mensagem = editar_item(
            estoque, nome,
            novo_nome=novo_nome or None,
            nova_quantidade=nova_quantidade,
        )
    except ValueError as erro:
        print(erro)
        return
    if salvar_estoque(estoque):
        nome_final = novo_nome or nome
        registrar_movimento(
            "edicao", nome_final,
            nova_quantidade if nova_quantidade is not None else estoque[nome_final],
            estoque[nome_final],
        )
    print(mensagem)


def buscar_item_menu(estoque):
    termo = ler_nome("Buscar por: ")
    resultados = buscar_itens(estoque, termo)
    if not resultados:
        print(f"Nenhum item encontrado com '{termo}'.")
        return
    print(f"\n--- RESULTADOS PARA '{termo}' ---")
    for nome, quantidade in resultados:
        aviso = "  <- estoque baixo" if quantidade <= LIMITE_BAIXO else ""
        print(f"{nome.title():<20} {quantidade:>5}{aviso}")


def listar_itens(estoque):
    if not estoque:
        print("O estoque esta vazio.")
        return
    print("\n--- ESTOQUE ATUAL ---")
    for nome, quantidade in sorted(estoque.items()):
        aviso = "  <- estoque baixo" if quantidade <= LIMITE_BAIXO else ""
        print(f"{nome.title():<20} {quantidade:>5}{aviso}")
    print(f"\nTotal de itens diferentes: {len(estoque)}")
    print(f"Total de unidades: {total_unidades(estoque)}")


def ver_historico():
    historico = carregar_historico()
    if not historico:
        print("Nenhuma movimentacao registrada ainda.")
        return
    print("\n--- HISTORICO DE MOVIMENTACOES ---")
    for movimento in historico:
        print(
            f"{movimento['data_hora']} | {movimento['tipo']:<8} | "
            f"{movimento['item']} | qtd: {movimento['quantidade']} | "
            f"saldo: {movimento['saldo']}"
        )


def exportar_csv_menu(estoque):
    total = exportar_csv(estoque)
    if total:
        print(f"Estoque exportado para {ARQUIVO_CSV} ({total} item(ns)).")
    else:
        print("Nada foi exportado.")


def mostrar_menu():
    print("\n===== CONTROLE DE ESTOQUE =====")
    print("1 - Cadastrar item")
    print("2 - Dar entrada")
    print("3 - Dar saida")
    print("4 - Listar estoque")
    print("5 - Remover item")
    print("6 - Editar item")
    print("7 - Buscar item")
    print("8 - Ver historico de movimentacoes")
    print("9 - Exportar estoque para CSV")
    print("0 - Sair")


def main():
    estoque = carregar_estoque()
    while True:
        mostrar_menu()
        opcao = input("Escolha uma opcao: ").strip()
        if opcao == "1":
            cadastrar_item(estoque)
        elif opcao == "2":
            dar_entrada(estoque)
        elif opcao == "3":
            dar_saida(estoque)
        elif opcao == "4":
            listar_itens(estoque)
        elif opcao == "5":
            remover_item_menu(estoque)
        elif opcao == "6":
            editar_item_menu(estoque)
        elif opcao == "7":
            buscar_item_menu(estoque)
        elif opcao == "8":
            ver_historico()
        elif opcao == "9":
            exportar_csv_menu(estoque)
        elif opcao == "0":
            print("Ate a proxima!")
            break
        else:
            print("Opcao invalida. Tente novamente.")


if __name__ == "__main__":
    main()
