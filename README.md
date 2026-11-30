# 📦 Controle de Estoque em Python

Programa de terminal para controlar o estoque de um almoxarifado: cadastrar itens, registrar entradas e saídas e consultar o saldo. Projeto de estudo criado durante meu curso de Análise e Desenvolvimento de Sistemas.

## ✨ Funcionalidades

- Cadastrar novos itens com quantidade inicial
- Registrar **entrada** de itens
- Registrar **saída** de itens, sem permitir saldo negativo
- **Alerta de estoque baixo** (5 unidades ou menos)
- Listar o estoque em ordem alfabética, com total de itens e de unidades
- Os dados ficam salvos em arquivo (`estoque.json`), então não se perdem ao fechar o programa

## ▶️ Como rodar

Você precisa ter o Python 3 instalado.

```bash
python3 estoque.py
```

Use o menu digitando o número da opção:

```
===== CONTROLE DE ESTOQUE =====
1 - Cadastrar item
2 - Dar entrada
3 - Dar saida
4 - Listar estoque
0 - Sair
```

## 🧠 Conceitos praticados

- Funções e organização do código
- Dicionários para guardar os itens e as quantidades
- Laços (`while`, `for`) e condicionais
- Validação de entrada do usuário
- Tratamento de erros com `try` / `except`
- Leitura e gravação de arquivos JSON

## 💡 Ideias para evoluir

- [ ] Registrar o histórico de movimentações com data e hora
- [ ] Permitir definir um limite de estoque baixo para cada item
- [ ] Exportar o relatório para CSV
- [ ] Criar testes automatizados

## 👤 Autor

**Danilo Ramos Carvalho**
Estudante de ADS, em transição de carreira para TI.
[LinkedIn](https://www.linkedin.com/in/danilo-ramos-carvalho-4021592a0)
