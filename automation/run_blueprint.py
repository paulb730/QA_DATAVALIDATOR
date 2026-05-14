import asyncio
import sys
from pathlib import Path
# Ensure the project root is on sys.path so sibling packages can be imported
sys.path.append(str(Path(__file__).resolve().parent.parent))
from playwright.async_api import async_playwright
from validation.visual_asserts import VisualAssert

import login as login_module
from data.data_login import data_login



async def run_automation():
    v_assert = VisualAssert()
    
    # Simulación de un Blueprint generado que ha sido modificado
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        print("🚀 Ejecutando Blueprint...")
        
        await login_module.login(page)
                           
        
        # Validación Visual 1: El dato existe y es correcto
        await v_assert.check(
            page, 
            selector="//p[normalize-space()='DIANA CHICAIZA']", 
            expected_text="DIANA CHICAIZA", 
            step_name="Validacion de Username"
        )       


        await context.close()
        await browser.close()
        print("✅ Ejecución completada. Abre app.py para ver tu Dashboard.")

if __name__ == "__main__":
    asyncio.run(run_automation())
    