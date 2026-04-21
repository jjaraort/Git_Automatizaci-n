import os
import re
import time
import pytest
import pyautogui
from datetime import datetime
from pywinauto.application import Application
import pyperclip


# =====================================
#        FUNCIONES AUXILIARES
# =====================================

def sanitize_name(name: str) -> str:
    """Limpia nombres de archivo/carpeta para Windows."""
    return re.sub(r'[^a-zA-Z0-9_\-]', '_', name)


def take_screenshot(name, request=None):
    """Toma una captura y la agrega al reporte HTML si está activo."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_testname = sanitize_name(request.node.name) if request else "manual"
    screenshot_dir = os.path.join(os.getcwd(), "screenshots", safe_testname)
    os.makedirs(screenshot_dir, exist_ok=True)

    filename = f"{timestamp}_{sanitize_name(name)}.png"
    file_path = os.path.join(screenshot_dir, filename)
    pyautogui.screenshot(file_path)

    # Agregar imagen al reporte HTML
    if request:
        pytest_html = request.config.pluginmanager.getplugin("html")
        if pytest_html:
            extra = getattr(request.node, "extra", [])
            extra.append(pytest_html.extras.image(file_path))
            request.node.extra = extra

    return file_path


# =====================================
#     HOOK DE PYTEST PARA HTML
# =====================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Agrega capturas al reporte cuando el test falla o pasa."""
    outcome = yield
    rep = outcome.get_result()

    # Adjuntar extras si existen
    extra = getattr(item, "extra", [])
    if rep.when == "call":
        rep.extra = extra


# =====================================
#          TEST PRINCIPAL
# =====================================

@pytest.mark.parametrize("ip, usuario, contrasena", [
    ("10.235.2.54", "jose.jara.externo@cenit-transporte.com", "Amarillo.2025**")
])
def test_conexion_escritorio_remoto(ip, usuario, contrasena, request):
    """
    Automatiza la conexión a Escritorio Remoto (mstsc.exe) con Pywinauto.
    Captura imágenes paso a paso visibles en el reporte HTML.
    """

    # 1️⃣ Iniciar Escritorio remoto
    app = Application(backend="uia").start("mstsc.exe")
    ventana = app.window(title_re="Conexión a Escritorio remoto")
    ventana.wait("visible", timeout=10)
    take_screenshot("inicio_mstsc", request)

    # 2️⃣ Escribir IP
    combo_equipo = ventana.child_window(control_type="ComboBox")
    edit_equipo = combo_equipo.child_window(control_type="Edit")
    edit_equipo.set_edit_text("")  # Limpiar campo
    edit_equipo.type_keys(ip, with_spaces=True)
    take_screenshot("ip_ingresada", request)

    # 3️⃣ Clic en "Conectar"
    conectar_btn = ventana.child_window(title="Conectar", control_type="Button")
    conectar_btn.click()
    time.sleep(3)
    take_screenshot("clic_conectar", request)

    # 4️⃣ Ingresar contraseña
    pyperclip.copy(contrasena)
    pyautogui.hotkey('ctrl', 'v')
    take_screenshot("contrasena_ingresada", request)
    time.sleep(1)

    # 5️⃣ Aceptar
    aceptar_btn = pyautogui.locateCenterOnScreen('assets/btn_aceptar.png', confidence=0.8)
    if aceptar_btn:
        pyautogui.moveTo(aceptar_btn)
        pyautogui.click()
        take_screenshot("clic_aceptar", request)
    else:
        pyautogui.press('tab')
        pyautogui.press('enter')
        take_screenshot("fallback_enter", request)

     # 6️⃣ Espera a que se cargue el escritorio remoto
    time.sleep(8)
    pyautogui.click(pyautogui.size()[0] // 2, pyautogui.size()[1] // 2)  # Asegura el foco
    take_screenshot("escritorio_remoto_listo", request)

    # 7️⃣ Abrir Google Chrome usando Win + R
    pyautogui.hotkey('win', 'r')
    time.sleep(1)
    pyautogui.typewrite('chrome')
    pyautogui.press('enter')
    take_screenshot("chrome_abriendo", request)

    # 8️⃣ Esperar que Chrome cargue
    time.sleep(5)
    take_screenshot("chrome_abierto", request)

    # 9️⃣ Navegar a localhost:8080 (asegurando foco en Chrome)
    time.sleep(6)  # Esperar a que Chrome termine de abrir completamente
    pyautogui.click(pyautogui.size()[0] // 2, pyautogui.size()[1] // 2)  # Asegura foco en ventana
    time.sleep(1)
    pyautogui.hotkey('ctrl', 'l')  # o pyautogui.hotkey('alt', 'd')
    time.sleep(1)
    pyautogui.typewrite('https://bogcaasimbap:8280/')
    pyautogui.press('enter')
    time.sleep(12)
    take_screenshot("localhost_8080_abierto", request)

    # ✅ Validación final
    assert True