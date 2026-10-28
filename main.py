"""
Coupa - Recebimento de Requisições
Lê números de requisição da planilha Excel e realiza o recebimento no Coupa.

  Primeiro uso (login manual):   python main.py --login
  Uso normal (já logado):        python main.py

Configure as variáveis no arquivo .env (veja .env.example)
"""

import os
import re
import sys
from datetime import date
from pathlib import Path

import openpyxl
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, Page, BrowserContext, TimeoutError as PlaywrightTimeoutError

load_dotenv()

COUPA_URL     = os.getenv("COUPA_URL", "")
EXCEL_PATH    = Path(os.getenv("EXCEL_PATH", ""))
COLUNA_REQ    = int(os.getenv("COLUNA_REQ", "6"))
USER_DATA_DIR = Path(os.getenv("USER_DATA_DIR", "./perfil_recebimento")).resolve()
USER_DATA_DIR.mkdir(exist_ok=True, parents=True)


# ============================================================================
# LEITURA DA PLANILHA
# ============================================================================
def ler_requisicoes_excel() -> list[str]:
    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
    ws = wb.active
    requisicoes = []
    for row in ws.iter_rows(min_row=2):
        celula = row[COLUNA_REQ - 1]
        if celula.value:
            requisicoes.append(str(celula.value).strip())

    vistas = set()
    unicas = []
    for r in requisicoes:
        if r not in vistas:
            vistas.add(r)
            unicas.append(r)

    print(f"{len(requisicoes)} linha(s) lida(s) → {len(unicas)} requisição(ões) única(s) a processar.")
    return unicas


# ============================================================================
# ETAPA 1 — Navegar para Requisições
# ============================================================================
def abrir_requisicoes(page: Page) -> None:
    print("Abrindo Coupa...")
    page.goto(COUPA_URL, wait_until="load")
    print("Clicando em Requisições / Procurement...")
    try:
        page.click("img[alt='Requests / Procurement']", timeout=10_000)
    except PlaywrightTimeoutError:
        page.click("a[href*='requisition']", timeout=10_000)
    page.wait_for_load_state("load")


# ============================================================================
# ETAPA 2 — Processar cada requisição
# ============================================================================
def processar_requisicao(page: Page, numero_req: str) -> tuple[list, list]:
    hoje       = date.today().strftime("%d/%m/%Y")
    pedidos_ok = []
    pedidos_err = []

    print(f"  Pesquisando requisição {numero_req}...")
    campo_busca = page.locator("input#sf_requisition_header")
    campo_busca.clear()
    campo_busca.fill(numero_req)
    campo_busca.press("Enter")
    page.wait_for_load_state("load")

    print(f"  Clicando em 'Receber contra requisição {numero_req}'...")
    botao_receber = page.locator(f"img[id='receive_requisition_{numero_req}']")
    botao_receber.wait_for(timeout=10_000)
    botao_receber.click()
    page.wait_for_timeout(2_000)

    # Seleciona a maior opção de itens por página
    opcoes = page.locator("a[aria-label*='por página']")
    if opcoes.count() > 0:
        maior_valor = -1
        maior_label = ""
        for i in range(opcoes.count()):
            label = opcoes.nth(i).get_attribute("aria-label") or ""
            nums = re.findall(r'\d+', label)
            if nums:
                val = int(nums[0])
                if val > maior_valor:
                    maior_valor = val
                    maior_label = label
        maior_opcao = page.locator(f"a[aria-label='{maior_label}']")
        if "selected" not in (maior_opcao.first.get_attribute("class") or ""):
            print(f"  Selecionando {maior_valor} itens por página...")
            maior_opcao.first.click()
            page.wait_for_timeout(1_500)

    line_ids = []
    for el in page.locator("input[name*='receipt_date']").all():
        name = el.get_attribute("name")
        m = re.search(r'\[(\d+)\]', name)
        if m:
            line_ids.append(m.group(1))

    total_pedidos = len(line_ids)
    print(f"  {total_pedidos} pedido(s) encontrado(s) nessa requisição.")

    for idx, line_id in enumerate(line_ids):
        print(f"  → Pedido {idx + 1}/{total_pedidos} (linha {line_id})")

        checkbox = page.locator(f"#order_line_{line_id}_receive")
        if checkbox.count() == 0:
            print(f"     ⏭️  Já aceito, pulando.")
            continue

        try:
            campo_data = page.locator(f"input[name='order_line[{line_id}][receipt_date]']")
            campo_data.fill(hoje, force=True)
            campo_data.press("Tab")
            page.wait_for_timeout(200)

            if not checkbox.is_checked():
                checkbox.check(force=True)
            page.wait_for_timeout(200)

            numero = page.locator("span.dt_open_link").nth(idx).inner_text().strip()
            print(f"     Nº pedido: {numero}")
            page.locator("input[aria-label='Número da nota']").first.fill(numero)
            page.wait_for_timeout(200)

            page.locator("span:text-is('Enviar')").first.click(force=True)
            page.wait_for_timeout(1_000)
            print(f"     ✅ Enviado.")
            pedidos_ok.append(numero)

        except Exception as e:
            print(f"     ❌ Erro no pedido (linha {line_id}): {e}")
            pedidos_err.append((line_id, str(e)))

    print(f"  ✅ Requisição {numero_req} concluída.")
    return pedidos_ok, pedidos_err


# ============================================================================
# EXECUÇÃO PRINCIPAL
# ============================================================================
def fazer_login_manual(context: BrowserContext) -> None:
    page = context.new_page()
    page.goto(COUPA_URL)
    print("\n>>> Faça login no Coupa nessa janela do Edge.")
    input("\nDepois de logar, volte aqui e aperte Enter para salvar a sessão...")
    print("Sessão salva em:", USER_DATA_DIR)


def main() -> None:
    modo_login = "--login" in sys.argv

    if not COUPA_URL:
        sys.exit("COUPA_URL não configurada. Copie o .env.example para .env e preencha.")
    if not modo_login and not EXCEL_PATH.is_file():
        sys.exit(f"Planilha não encontrada em EXCEL_PATH ('{EXCEL_PATH}'). Confira o .env.")

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(USER_DATA_DIR),
            channel="msedge",
            headless=False,
        )

        if modo_login:
            fazer_login_manual(context)
            context.close()
            return

        requisicoes = ler_requisicoes_excel()
        if not requisicoes:
            print("Nenhuma requisição encontrada na planilha. Encerrando.")
            context.close()
            return

        page = context.pages[0] if context.pages else context.new_page()
        abrir_requisicoes(page)

        todos_ok  = []
        todos_err = []

        for numero_req in requisicoes:
            print(f"\nProcessando requisição {numero_req}...")
            try:
                ok, err = processar_requisicao(page, numero_req)
                todos_ok.extend(ok)
                todos_err.extend(err)
            except Exception as e:
                print(f"  ❌ Erro geral na requisição {numero_req}: {e}")
                todos_err.append((f"req:{numero_req}", str(e)))
                abrir_requisicoes(page)

        total = len(todos_ok) + len(todos_err)
        print("\n" + "=" * 52)
        print("📋  RELATÓRIO FINAL — RECEBIMENTO")
        print("=" * 52)
        print(f"  Total de pedidos processados : {total}")
        print(f"  ✅ Enviados com sucesso       : {len(todos_ok)}")
        print(f"  ❌ Com erro                  : {len(todos_err)}")

        if todos_ok:
            print("\n  Enviados:")
            for num in todos_ok:
                print(f"    • {num}")

        if todos_err:
            print("\n  Erros:")
            for ref, motivo in todos_err:
                print(f"    • {ref}  →  {motivo}")

        print("=" * 52)

        input("\nPressione ENTER para fechar o browser...")
        context.close()


if __name__ == "__main__":
    main()
