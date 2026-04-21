import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager

driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))

@pytest.fixture
def browser():
    #Setup: Codigo para iniciar el navegador utilizando webDriver Manager
    driver = webdriver.Chrome(ChromeDriverManager().install())
    yield driver
    #Teardown: cerra el navegador despues de la prueba
    driver.quit()

#Marker personalizado para prueba 2E2
@pytest.mark.e2e
def test_Prueba():
    #Navegar a la pagina de inicio
    driver.get("https://www.freerangetesters.com")
    
    #Realizar la prueba (assertion)
    assert "Bienvenido a Ejemplo Loco" in browser.title 
    
    #Interaccion con elementos web de login se ha cargado
    assert "Iniciar Sesión" in browser.page_source