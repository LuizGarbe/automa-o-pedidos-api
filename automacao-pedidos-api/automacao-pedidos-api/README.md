# 🤖 Automação de Relatório de Pedidos com Python e APIs

Projeto de estudo que automatiza uma tarefa repetitiva: pegar uma planilha de pedidos, **validar os dados**, **converter valores em dólar/euro para reais** e **descobrir a cidade/UF de cada cliente pelo CEP**, gerando no final um **relatório Excel** pronto para uso.

> Projeto acadêmico/pessoal. Os dados do CSV são fictícios.

## 🎯 Problema que resolve

Imagine uma loja pequena que recebe pedidos em um CSV, com valores em moedas diferentes e só o CEP do cliente. Hoje alguém faria tudo isso na mão: conferir erros, pesquisar a cotação do dia e consultar cada CEP. Este script faz tudo isso em segundos.

## ⚙️ Como funciona

```
pedidos.csv ──► validação ──► cotação (API) ──► CEP (API) ──► relatório .xlsx
                   │                                              │
                   └──────── pedidos com erro ────────────────────┘
```

1. **Leitura** do CSV com `pandas` (o CEP é lido como texto para não perder o zero à esquerda).
2. **Validação**: cliente vazio, valor negativo, moeda não suportada, CEP com formato errado e data inválida.
3. **Cotação** de USD e EUR via [AwesomeAPI](https://docs.awesomeapi.com.br/api-de-moedas) e conversão para BRL.
4. **Endereço** (cidade e UF) via [ViaCEP](https://viacep.com.br/), com cache para não repetir consultas.
5. **Relatório Excel** com 3 abas: pedidos válidos, resumo por UF e pedidos com erro.
6. **Log** de toda a execução em `output/automacao.log`.

Se a API estiver fora do ar ou sem internet, o programa **não quebra**: ele avisa no log e usa os dados de exemplo da pasta `data/` (modo offline).

## 🛠️ Tecnologias

- Python 3.10+
- `requests` (consumo de APIs REST)
- `pandas` e `openpyxl` (tratamento de dados e Excel)
- `argparse` e `logging` (linha de comando e registro de execução)
- `pytest` e `unittest.mock` (testes sem depender de internet)

## 📁 Estrutura

```
automacao-pedidos-api/
├── data/
│   ├── pedidos_exemplo.csv     # pedidos fictícios (alguns com erro de propósito)
│   ├── cotacoes_exemplo.json   # plano B para a cotação
│   └── ceps_exemplo.json       # plano B para os CEPs
├── src/
│   ├── config.py               # caminhos e URLs
│   ├── api_cotacao.py          # consulta de moedas
│   ├── api_cep.py              # consulta de CEP
│   ├── processamento.py        # validação e tratamento com pandas
│   ├── relatorio.py            # geração do Excel
│   └── main.py                 # junta tudo
├── tests/
│   └── test_automacao.py
├── output/                     # relatórios e logs gerados
└── requirements.txt
```

## ▶️ Como rodar

```bash
# 1. clonar e entrar na pasta
git clone https://github.com/SEU_USUARIO/automacao-pedidos-api.git
cd automacao-pedidos-api

# 2. criar o ambiente virtual e instalar as dependências
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. executar (usa as APIs reais)
python -m src.main

# ou, sem internet, com os dados de exemplo
python -m src.main --offline

# usando outro arquivo de pedidos
python -m src.main --entrada caminho/do/arquivo.csv
```

O relatório é salvo em `output/relatorio_pedidos_AAAAMMDD_HHMM.xlsx`.

## 📊 Exemplo de resultado

Rodando com o CSV de exemplo (22 pedidos), no modo offline:

```
[INFO] 22 pedidos lidos
[INFO] Cotações (offline): {'BRL': 1.0, 'USD': 5.4, 'EUR': 6.25}
[INFO] 17 pedidos válidos | 5 com erro
[INFO] Total vendido: R$ 9382.78
```

Aba **Resumo por UF**:

| uf | qtd_pedidos | total_brl | ticket_medio_brl |
|----|-------------|-----------|------------------|
| RS | 2 | 2949.00 | 1474.50 |
| RJ | 3 | 1863.00 | 621.00 |
| MG | 2 | 1274.38 | 637.19 |
| SP | 4 | 998.65 | 249.66 |
| BA | 1 | 890.00 | 890.00 |
| CE | 2 | 657.75 | 328.88 |
| PR | 2 | 630.00 | 315.00 |
| DF | 1 | 120.00 | 120.00 |

Aba **Pedidos com erro** (todos detectados automaticamente):

| id_pedido | motivo |
|-----------|--------|
| 1015 | valor inválido |
| 1016 | moeda não suportada |
| 1017 | CEP com formato inválido |
| 1018 | cliente vazio |
| 1021 | CEP não encontrado |

> As cotações do modo offline são valores de exemplo, não refletem o câmbio real.

## ✅ Testes

```bash
pytest
```

Os testes cobrem a limpeza de CEP, as regras de validação, a conversão de moeda, o resumo por UF e o comportamento das APIs (sucesso, CEP inexistente e queda da API). As chamadas HTTP são simuladas com `unittest.mock`, então os testes rodam sem internet.

## 📚 O que aprendi

- Consumir APIs REST com `requests`, incluindo timeout e tratamento de erros.
- Pensar em um **plano B** (modo offline) quando uma dependência externa falha.
- Separar o código em módulos com uma responsabilidade cada.
- Escrever testes com `mock` para não depender da internet.
- Gerar planilhas formatadas com `pandas` + `openpyxl`.

## 🔮 Próximos passos

- [ ] Enviar o relatório por e-mail automaticamente
- [ ] Agendar a execução diária (cron / Agendador de Tarefas)
- [ ] Guardar o histórico de cotações em um banco de dados
- [ ] Criar uma interface simples com Streamlit

## 👤 Autor

**Seu Nome** — estudante de [seu curso] · [LinkedIn](https://linkedin.com/in/seu-usuario) · [GitHub](https://github.com/seu-usuario)
