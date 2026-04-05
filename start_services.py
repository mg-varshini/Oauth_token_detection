import subprocess
import sys
import time
import os

def start_services():
    print("=" * 70)
    print("STARTING OAUTH TOKEN ABUSE DETECTION SYSTEM")
    print("=" * 70)
    print()
    
    # Start User Web Application
    print("Starting User Web Application on port 5000...")
    web_app_process = subprocess.Popen(
        [sys.executable, "web_app/app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(2)
    
    # Start Security Dashboard
    print("Starting Security Dashboard on port 5001...")
    dashboard_process = subprocess.Popen(
        [sys.executable, "dashboard/dashboard_app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(2)
    
    print()
    print("=" * 70)
    print("SERVICES RUNNING")
    print("=" * 70)
    print()
    print("User Web Application:     http://localhost:5000")
    print("Security Dashboard:       http://localhost:5001/dashboard")
    print()
    print("Press Ctrl+C to stop all services")
    print("=" * 70)
    
    try:
        web_app_process.wait()
        dashboard_process.wait()
    except KeyboardInterrupt:
        print("\n\nStopping services...")
        web_app_process.terminate()
        dashboard_process.terminate()
        print("Services stopped.")

if __name__ == "__main__":
    start_services()
