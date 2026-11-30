# python-execicios
"""Controle de Estoque simples - projeto de estudo em Python.

Inspirado na rotina de almoxarifado: cadastrar itens, dar entrada,
dar saida, consultar o saldo e ver alertas de estoque baixo.
Os dados ficam salvos no arquivo estoque.json.
"""

import json
from pathlib import Path

ARQUIVO = Path("estoque.json")
LIMITE_BAIXO = 5


def carregar_estoque():
    """Le o estoque salvo no arquivo. Se nao existir, comeca vazio."""
    if ARQUIVO.exists():
        try:
            with open(ARQUIVO, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            print("Aviso: nao foi possivel ler o arquivo. Comecando vazio.")
    return {}


def salvar_estoque(estoque):
    """Grava o estoque no arquivo."""
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(estoque, f, ensure_ascii=False, indent=2)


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
        nome = input(mensagem).strip().lower()
        if nome:
            return nome
        print("O nome nao pode ficar vazio.")


def cadastrar_item(estoque):
    nome = ler_nome("Nome do item: ")
    if nome in estoque:
        print(f"'{nome}' ja existe com {estoque[nome]} unidade(s). Use a opcao de entrada.")
        return
    quantidade = ler_inteiro("Quantidade inicial: ", minimo=0)
    estoque[nome] = quantidade
    salvar_estoque(estoque)
    print(f"Item '{nome}' cadastrado com {quantidade} unidade(s).")


def dar_entrada(estoque):
    nome = ler_nome("Nome do item: ")
    if nome not in estoque:
        print(f"Item '{nome}' nao encontrado.")
        return
    quantidade = ler_inteiro("Quantidade que entrou: ", minimo=1)
    estoque[nome] += quantidade
    salvar_estoque(estoque)
    print(f"Entrada registrada. Saldo de '{nome}': {estoque[nome]}.")


def dar_saida(estoque):
    nome = ler_nome("Nome do item: ")
    if nome not in estoque:
        print(f"Item '{nome}' nao encontrado.")
        return
    quantidade = ler_inteiro("Quantidade que saiu: ", minimo=1)
    if quantidade > estoque[nome]:
        print(f"Saldo insuficiente. Disponivel: {estoque[nome]}.")
        return
    estoque[nome] -= quantidade
    salvar_estoque(estoque)
    print(f"Saida registrada. Saldo de '{nome}': {estoque[nome]}.")
    if estoque[nome] <= LIMITE_BAIXO:
        print(f"ATENCAO: estoque baixo de '{nome}'!")


def listar_itens(estoque):
    if not estoque:
        print("O estoque esta vazio.")
        return
    print("\n--- ESTOQUE ATUAL ---")
    for nome, quantidade in sorted(estoque.items()):
        aviso = "  <- estoque baixo" if quantidade <= LIMITE_BAIXO else ""
        print(f"{nome.title():<20} {quantidade:>5}{aviso}")
    total = sum(estoque.values())
    print(f"\nTotal de itens diferentes: {len(estoque)}")
    print(f"Total de unidades: {total}")


def mostrar_menu():
    print("\n===== CONTROLE DE ESTOQUE =====")
    print("1 - Cadastrar item")
    print("2 - Dar entrada")
    print("3 - Dar saida")
    print("4 - Listar estoque")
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
        elif opcao == "0":
            print("Ate a proxima!")
            break
        else:
            print("Opcao invalida. Tente novamente.")


if __name__ == "__main__":
    main()
    