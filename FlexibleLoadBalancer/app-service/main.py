from fastapi import FastAPI, Request
import os
import httpx

app = FastAPI()

@app.get("/")
async def read_root(request: Request):
    container_id = os.getenv("HOSTNAME", "Bilinmeyen")
    
    # Monitor servisine bildir
    try:
        async with httpx.AsyncClient() as client:
            await client.post("http://monitor:8001/log", json={
                "worker": container_id,
                "client_ip": request.client.host
            })
    except:
        pass  # Monitor çökse bile worker çalışmaya devam etsin
    
    return {
        "message": "Merhaba! Ben Esnek Yük Dengeleyici Servisi",
        "container_id": container_id
    }