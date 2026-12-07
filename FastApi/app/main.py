from fastapi import FastAPI
from router import router as router_process 
from urllib.parse import urlparse

app = FastAPI()

app.include_router(router_process)