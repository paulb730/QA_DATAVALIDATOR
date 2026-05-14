import json
import os
from datetime import datetime

class VisualAssert:
    """
    Utilitario para interceptar validaciones de Playwright y
    almacenarlas junto a sus capturas de pantalla para Dash.
    """
    def __init__(self, log_file="data/assert_logs.json"):
        self.log_file = log_file
        self.results = []
        os.makedirs("data/screenshots", exist_ok=True)
        if os.path.exists(log_file):
            with open(log_file, "r") as f:
                try:
                    self.results = json.load(f)
                except ValueError:
                    self.results = []

    async def check(self, page, selector: str, expected_text: str, step_name: str):
        print(f"👀 Validando [{step_name}]...")
        try:
            element = await page.wait_for_selector(selector, timeout=3000)
            text = await element.inner_text()
            passed = (expected_text in text)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            img_path = f"data/screenshots/{step_name.replace(' ', '_')}_{timestamp}.png"
            await page.screenshot(path=img_path)

            record = {
                "timestamp": datetime.now().isoformat(),
                "step": step_name,
                "selector": selector,
                "expected": expected_text,
                "actual": text,
                "status": "PASS" if passed else "FAIL",
                "screenshot": img_path,
                "error": None
            }
            self.results.append(record)
            self._save()
            print(f"[{record['status']}] {step_name}")
            return passed
        except Exception as e:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            img_path = f"data/screenshots/ERR_{step_name.replace(' ', '_')}_{timestamp}.png"
            await page.screenshot(path=img_path)
            
            record = {
                "timestamp": datetime.now().isoformat(),
                "step": step_name,
                "selector": selector,
                "expected": expected_text,
                "actual": "N/A",
                "status": "FAIL",
                "screenshot": img_path,
                "error": str(e)
            }
            self.results.append(record)
            self._save()
            print(f"[FAIL] {step_name} - Timeout o Error")
            return False

    def _save(self):
        with open(self.log_file, "w") as f:
            json.dump(self.results, f, indent=4)
            