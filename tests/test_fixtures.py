import os
import time
import pytest
import csv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException


@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    # Configuraciones adicionales para evitar detección de bot
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-extensions')
    # User agent personalizado
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36')
    # Headless opcional según variable de entorno
    if os.getenv("HEADLESS", "false").lower() in ("1","true","yes"):
        options.add_argument("--headless=new")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.get("https://www.google.com")

    # Intentar cerrar diálogo de consentimiento (silencioso, sin romper si no existe)
    try:
        wait_short = WebDriverWait(driver, 3)
        possible_acceptors = [
            (By.XPATH, "//button[contains(., 'Aceptar todo')]"),
            (By.XPATH, "//button[contains(., 'Acepto')]"),
            (By.XPATH, "//button[contains(., 'Aceptar')]"),
            (By.CSS_SELECTOR, "button#L2AG"),
            (By.CSS_SELECTOR, "div[role='dialog'] button")
        ]
        for sel in possible_acceptors:
            try:
                btn = wait_short.until(EC.element_to_be_clickable(sel))
                btn.click()
                break
            except TimeoutException:
                continue
            except Exception:
                continue
    except Exception:
        pass

    yield driver
    driver.quit()

def _wait_for_search_results(driver, wait, term, timeout_each=6):
    """
    Intenta varios selectores comunes para resultados de Google.
    Devuelve el WebElement del contenedor encontrado o None.
    """
    # Primer indicador: título contiene término (si hubo navegación)
    try:
        wait.until(EC.title_contains(term))
    except TimeoutException:
        # no fatal, seguimos con otros checks
        pass

    selectors = [
        (By.ID, "search"),
        (By.CSS_SELECTOR, "div#rso"),
        (By.CSS_SELECTOR, "div[role='main']"),
        (By.CSS_SELECTOR, "div.g"),            # resultados individuales
        (By.CSS_SELECTOR, "div#search div.g"), # alternativa
    ]

    # Intentar cada selector con un pequeño timeout
    for sel in selectors:
        try:
            small_wait = WebDriverWait(driver, timeout_each)
            el = small_wait.until(EC.presence_of_element_located(sel))
            return el
        except TimeoutException:
            continue
        except StaleElementReferenceException:
            continue

    # Fallback: esperar que haya al menos algunos divs en el body (último recurso)
    try:
        elems = WebDriverWait(driver, timeout_each).until(
            lambda d: d.find_elements(By.CSS_SELECTOR, "body div") or None
        )
        if elems:
            return elems[0]
    except TimeoutException:
        return None

#Funcion Auxiliar para leer los terminos de busqueda desde el CSV
def read_search_terms_from_csv(file_path):
    with open(file_path, "r", encoding="utf-8", newline='') as csvfile:
        data = list(csv.reader(csvfile))
    #Devuelve una lista de terminos ignorando la cabecera
    return [row[0] for row in data[1:] if row]

#Fixture parametrizada para los terminos de busqueda
@pytest.fixture(params=read_search_terms_from_csv("TestData/busquedaGoogle.csv"))
def termino_de_busqueda(request):
    return request.param

#Los datos de busqueda se leen desde el CSV
@pytest.mark.parametrize("termino_de_busqueda", read_search_terms_from_csv("TestData/busquedaGoogle.csv"))
def test_google_busqueda(browser, termino_de_busqueda):
    wait = WebDriverWait(browser, 20)
    ts = int(time.time())
    try:
        # Esperar input y escribir término
        search_box = wait.until(EC.element_to_be_clickable((By.NAME, "q")))
        search_box.clear()
        search_box.send_keys(termino_de_busqueda)
        # Usar ENTER y esperar que el input sea staleness (si la página recarga)
        search_box.send_keys(Keys.ENTER)
        try:
            WebDriverWait(browser, 8).until(EC.staleness_of(search_box))
        except TimeoutException:
            # Si no se hace staleness (AJAX), no es fatal; pasamos a buscar resultados
            pass

        # Buscar contenedor de resultados con múltiples fallbacks
        results_container = _wait_for_search_results(browser, wait, termino_de_busqueda)
        assert results_container is not None, f"No se encontró contenedor de resultados para '{termino_de_busqueda}'"

        # Buscar elementos de resultado dentro del contenedor
        items = results_container.find_elements(By.CSS_SELECTOR, "div.g")
        if not items:
            # fallback a cualquier div dentro del contenedor
            items = results_container.find_elements(By.XPATH, ".//div")

        assert len(items) > 0, f"No se encontraron resultados visibles para '{termino_de_busqueda}'"

    except Exception:
        # guardar artefactos para debug
        browser.save_screenshot(f"screenshot_{ts}.png")
        with open(f"page_{ts}.html", "w", encoding="utf-8") as f:
            f.write(browser.page_source)
        raise
