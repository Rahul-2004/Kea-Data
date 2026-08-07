import subprocess
import sys
import os
import time

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    src_dir = os.path.join(base_dir, "src")
    frontend_dir = os.path.join(base_dir, "frontend")
    
    # Path to virtual environment python
    venv_python = os.path.join(base_dir, ".venv", "Scripts", "python.exe")
    if not os.path.exists(venv_python):
        # Fallback to current python
        venv_python = sys.executable

    print("[*] Starting FastAPI Backend...")
    # Run uvicorn from the src directory
    backend_process = subprocess.Popen(
        [venv_python, "-m", "uvicorn", "api.app:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=src_dir
    )
    
    print("[*] Starting Next.js Frontend...")
    # On Windows, npm is a .cmd script so shell=True is typically required
    frontend_process = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=frontend_dir,
        shell=(sys.platform == "win32")
    )
    
    print("[*] Both services started. Press Ctrl+C to stop.")
    
    try:
        while True:
            time.sleep(1)
            if backend_process.poll() is not None:
                print(f"[!] Backend exited unexpectedly with code {backend_process.returncode}")
                break
            if frontend_process.poll() is not None:
                print(f"[!] Frontend exited unexpectedly with code {frontend_process.returncode}")
                break
    except KeyboardInterrupt:
        print("\n[*] Stopping services...")
    finally:
        # Gracefully terminate
        if backend_process.poll() is None:
            if sys.platform == "win32":
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(backend_process.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                backend_process.terminate()
        if frontend_process.poll() is None:
            # For shell=True on Windows, terminate() might only kill the cmd shell.
            # We can use taskkill to kill the entire process tree.
            if sys.platform == "win32":
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(frontend_process.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                frontend_process.terminate()
            
        print("[*] Services stopped.")

if __name__ == "__main__":
    main()
