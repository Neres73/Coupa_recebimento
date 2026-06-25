# Coupa — Recebimento de Requisições

Automação com Python e Playwright que lê números de requisição de uma planilha Excel e realiza o recebimento de pedidos no Coupa automaticamente.

---

## O que faz

1. Lê os números de requisição da coluna **F** da planilha Excel (deduplica repetidos)
2. Abre o Coupa e navega até a página de Requisições
3. Para cada requisição:
   - Pesquisa o número no campo de busca
   - Clica em "Receber contra requisição"
   - Seleciona a maior quantidade de itens por página disponível
   - Para cada pedido dentro da requisição:
     - Se já foi aceito (sem checkbox "Todos"), pula automaticamente
     - Preenche a data do dia atual
     - Marca o checkbox "Todos"
     - Cola o número do pedido no campo "Número da nota"
     - Clica em "Enviar"
4. Exibe relatório final com pedidos enviados e erros

---

## Pré-requisitos

- Python 3.10+
- Microsoft Edge instalado
- PyCharm (recomendado)

### Instalação das dependências

```bash
pip install playwright openpyxl
playwright install msedge
```

---

## Configuração

Abra o arquivo `coupa_recebimento.py` e ajuste as variáveis no topo:

```python
EXCEL_PATH    = Path(r"C:\Users\SEU_USUARIO\...\Pasta1.xlsx")  # caminho da planilha
COLUNA_REQ    = 6                                               # coluna F = 6
USER_DATA_DIR = Path("./perfil_recebimento")                   # pasta do perfil Edge
```

| Coluna | Letra | Valor |
|--------|-------|-------|
| A | 1 | — |
| B | 2 | — |
| F | **6** | Números de requisição ✅ |
| G | 7 | — |

---

## Como usar

### Primeiro uso — salvar o login

```bash
python coupa_recebimento.py --login
```

Faça o login na janela do Edge que abrir e pressione **Enter** no terminal. A sessão fica salva em `perfil_recebimento/`.

### Uso normal

```bash
python coupa_recebimento.py
```

---

## Relatório final

```
====================================================
📋  RELATÓRIO FINAL — RECEBIMENTO
====================================================
  Total de pedidos processados : 12
  ✅ Enviados com sucesso       : 11
  ❌ Com erro                  : 1

  Enviados:
    • 4200369819
    • 4200369820
    ...
====================================================
```

---

## Observações

- A automação usa o mesmo perfil salvo em `perfil_recebimento/` — **não apague essa pasta**
- Se a sessão expirar, rode novamente com `--login`
- Pedidos já aceitos (sem checkbox visível) são identificados e pulados automaticamente
- Requisições duplicadas na planilha são processadas apenas uma vez
