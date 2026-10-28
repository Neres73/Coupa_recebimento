# Coupa — Recebimento de Requisições em Lote

Script em Python + Playwright que lê uma lista de requisições numa planilha Excel e faz o recebimento de todos os pedidos de cada uma no Coupa.

Uso no meu trabalho, no back-office de Manutenção.

---

## Por que existe

O recebimento é feito requisição por requisição e, dentro de cada uma, pedido por pedido: data, checkbox, número da nota, enviar. Com várias requisições no lote, isso vira muito clique repetido. O script percorre a lista da planilha e faz esses passos sozinho.

---

## O que o script faz

1. Lê os números de requisição da coluna configurada na planilha e **remove os repetidos**
2. Abre o Coupa (com a sessão já salva) e vai até a lista de requisições
3. Para cada requisição:
   - Pesquisa o número e clica em **Receber contra requisição**
   - Escolhe a maior opção de itens por página, para ver todos os pedidos de uma vez
   - Para cada pedido da tela:
     - Se já foi recebido (sem checkbox), **pula**
     - Preenche a data de recebimento com a data de hoje
     - Marca o recebimento
     - Preenche o campo **Número da nota** com o número do pedido
     - Clica em **Enviar**
4. Se uma requisição der erro, registra o motivo, volta para a lista e segue com a próxima
5. Mostra no terminal o resumo: pedidos enviados e erros

---

## Exemplo de saída

```
====================================================
📋  RELATÓRIO FINAL — RECEBIMENTO
====================================================
  Total de pedidos processados : 4
  ✅ Enviados com sucesso       : 3
  ❌ Com erro                  : 1

  Enviados:
    • 4200000001
    • 4200000002
    • 4200000003

  Erros:
    • req:300010  →  Timeout 10000ms exceeded
====================================================
```
*(números fictícios)*

---

## Instalação

Requisitos: Python 3.10+ e Microsoft Edge.

```bash
git clone https://github.com/Neres73/Coupa_recebimento.git
cd Coupa_recebimento

python -m venv .venv
.venv\Scripts\activate            # Linux/Mac: source .venv/bin/activate

pip install -r requirements.txt
playwright install msedge
```

## Configuração

Copie o modelo e preencha com os dados do seu ambiente:

```bash
copy .env.example .env            # Linux/Mac: cp .env.example .env
```

| Variável | O que é | Padrão |
|---|---|---|
| `COUPA_URL` | Página inicial do seu Coupa | obrigatória |
| `EXCEL_PATH` | Caminho da planilha com as requisições | obrigatória |
| `COLUNA_REQ` | Número da coluna com as requisições (A=1 … F=6) | `6` |
| `USER_DATA_DIR` | Pasta do perfil do navegador com a sessão | `./perfil_recebimento` |

A planilha precisa ter cabeçalho na linha 1; os números são lidos a partir da linha 2 da aba ativa.

O `.env`, a pasta do perfil e as planilhas estão no `.gitignore` e nunca vão para o repositório.

## Uso

```bash
python main.py --login    # 1ª vez: abre o Edge para você fazer login; a sessão fica salva
python main.py            # execuções seguintes
```

O script **não lê, guarda nem digita senha**. Se a sessão expirar, é só rodar `--login` de novo.

---

## Limitações

- Os seletores são da interface do Coupa em português no ambiente onde o script foi feito; outro ambiente pode exigir ajustes
- O campo "Número da nota" é preenchido com o número do pedido, que é a regra usada no processo onde o script nasceu
- O resumo sai só no terminal (não gera arquivo)
- Sem modo de simulação: rodar o script **envia o recebimento de verdade**

## Estrutura

```
├── main.py            # leitura da planilha, recebimento e resumo
├── requirements.txt
├── .env.example       # modelo de configuração
└── .gitignore
```

---

Desenvolvido por [Gustavo Neres](https://github.com/Neres73), com apoio do Claude (IA) para modelar a lógica, escrever e revisar o código. Projeto compartilhado como portfólio: nenhuma URL, credencial ou dado da empresa está no repositório. Licença MIT.
