import subprocess
import os


def start_recorder():
    """
    Abre Playwright Inspector. Las interacciones se guardarán en blueprint.py.
    """
    print("🚀 Iniciando Playwright CodeGen (Recorder)...")
    print("⚠️ Interactúa con el navegador. Cierra la ventana cuando termines.")
    
    os.makedirs("automation", exist_ok=True)
    
    subprocess.run([
        "playwright", "codegen", 
        "--target", "python-async", 
        "-o", "automation/blueprint.py"
    ])
    
    print("✅ Blueprint guardado en 'automation/blueprint.py'")
    print("👉 Ahora puedes agregar `VisualAssert().check(...)` a tu script.")

if __name__ == "__main__":
    start_recorder()