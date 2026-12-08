# 📦 Controle de Estoque em Python

Programa de terminal para controlar o estoque de um almoxarifado: cadastrar itens, registrar entradas e saídas e consultar o saldo. Projeto de estudo criado durante meu curso de Análise e Desenvolvimento de Sistemas.

## ✨ Funcionalidades

- Cadastrar novos itens com quantidade inicial
- Registrar **entrada** de itens
- Registrar **saída** de itens, sem permitir saldo negativo
- **Alerta de estoque baixo** (5 unidades ou menos)
- Listar o estoque em ordem alfabética, com total de itens e de unidades
- **Remover**, **editar** (renomear ou ajustar a quantidade) e **buscar** itens
- **Histórico de movimentações** com data e hora (entradas, saídas, cadastros, remoções e edições)
- **Exportar o estoque para CSV** (abre no Excel)
- Os dados ficam salvos em arquivo (`estoque.json`), então não se perdem ao fechar o programa

## ▶️ Como rodar

Você precisa ter o Python 3.8 ou superior instalado.

```bash
python estoque.py
```

Use o menu digitando o número da opção:

```
===== CONTROLE DE ESTOQUE =====
1 - Cadastrar item
2 - Dar entrada
3 - Dar saida
4 - Listar estoque
5 - Remover item
6 - Editar item
7 - Buscar item
8 - Ver historico de movimentacoes
9 - Exportar estoque para CSV
0 - Sair
```

## 🧪 Exemplo de sessão

```
===== CONTROLE DE ESTOQUE =====
1 - Cadastrar item
2 - Dar entrada
3 - Dar saida
4 - Listar estoque
5 - Remover item
6 - Editar item
7 - Buscar item
8 - Ver historico de movimentacoes
9 - Exportar estoque para CSV
0 - Sair
Escolha uma opcao: 1
Nome do item: parafuso 10mm
Quantidade inicial: 10
Item 'parafuso 10mm' cadastrado com 10 unidade(s).

===== CONTROLE DE ESTOQUE =====
Escolha uma opcao: 2
Nome do item: parafuso 10mm
Quantidade que entrou: 5
Entrada registrada. Saldo de 'parafuso 10mm': 15.

===== CONTROLE DE ESTOQUE =====
Escolha uma opcao: 4

--- ESTOQUE ATUAL ---
Parafuso 10mm            15

Total de itens diferentes: 1
Total de unidades: 15

===== CONTROLE DE ESTOQUE =====
Escolha uma opcao: 8

--- HISTORICO DE MOVIMENTACOES ---
2026-12-08T06:00:00 | cadastro | parafuso 10mm | qtd: 10 | saldo: 10
2026-12-08T06:01:00 | entrada  | parafuso 10mm | qtd: 5  | saldo: 15

===== CONTROLE DE ESTOQUE =====
Escolha uma opcao: 0
Ate a proxima!
```

## ✅ Testes

O projeto tem testes automatizados com pytest, cobrindo cadastro, entrada, saída sem saldo negativo, remoção, edição, busca, alerta de estoque baixo, leitura/gravação dos arquivos e exportação para CSV.

```bash
pip install pytest
python -m pytest -v
```

## 🧠 Conceitos praticados

- Funções e organização do código
- Dicionários para guardar os itens e as quantidades
- Laços (`while`, `for`) e condicionais
- Validação de entrada do usuário
- Tratamento de erros com `try` / `except`
- Leitura e gravação de arquivos JSON e CSV
- Separação entre lógica, persistência e interface (para o código ficar testável)
- Testes automatizados com pytest

## 💡 Ideias para evoluir

- [x] Registrar o histórico de movimentações com data e hora
- [ ] Permitir definir um limite de estoque baixo para cada item
- [x] Exportar o relatório para CSV
- [x] Criar testes automatizados

## 👤 Autor

**Danilo Ramos Carvalho**
Estudante de ADS na UniCesumar, em transição de carreira para TI. Ex-almoxarife — este projeto nasceu da minha rotina de trabalho com estoque.
[LinkedIn](https://www.linkedin.com/in/danilo-ramos-carvalho-4021592a0)

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).
