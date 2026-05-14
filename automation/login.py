import re
from playwright.sync_api import Playwright, sync_playwright, expect
from data.data_login import data_login , data_URL



async def login(page):
    await page.goto(data_URL())
    await page.get_by_role("textbox", name="Usuario o email").click()
    await page.get_by_role("textbox", name="Usuario o email").fill(data_login()["username"])
    await page.get_by_role("textbox", name="Contraseña").click()
    await page.get_by_role("textbox", name="Contraseña").fill(data_login()["password"])
    await page.get_by_role("button", name="Iniciar sesión").click()

