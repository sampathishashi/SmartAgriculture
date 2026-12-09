only give command
Backend – Terminal 1

cd C:\Users\anjig\Desktop\SmartAgriculture\backend
Copy-Item .\main_backup.py .\main.py -Force
python -m py_compile .\main.py
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000

Frontend – Terminal 2

cd C:\Users\anjig\Desktop\SmartAgriculture\frontend
npm.cmd run dev
