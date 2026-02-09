from fastapi import FastAPI
print("Success: FastAPI imported correctly")

# Test creating an app instance
app = FastAPI(title="Test App", version="1.0.0")
print("Success: FastAPI app created successfully")