import sys
import os

with open("env_test.txt", "w") as f:
    f.write(f"Python executable: {sys.executable}\n")
    f.write(f"CWD: {os.getcwd()}\n")
    try:
        import requests
        f.write("requests module found.\n")
    except ImportError:
        f.write("requests module NOT found.\n")
