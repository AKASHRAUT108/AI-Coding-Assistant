try:
    import fastapi
    print(f"✅ FastAPI version: {fastapi.__version__}")
except ImportError as e:
    print(f"❌ FastAPI not installed: {e}")
    
try:
    import uvicorn
    print(f"✅ Uvicorn version: {uvicorn.__version__}")
except ImportError as e:
    print(f"❌ Uvicorn not installed: {e}")
    
print("Python path:")
import sys
for path in sys.path:
    print(f"  {path}")
