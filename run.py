import uvicorn
from backend.server import app, makeGraph 

if __name__ == "__main__":
    makeGraph()
    uvicorn.run(app, host="0.0.0.0", port=8000)