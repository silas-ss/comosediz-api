from fastapi import FastAPI
from pydantic import BaseModel
from vectorizer import generate_embedding
from db import insert_saying, search_saying, Item
import uvicorn

app = FastAPI()

class Saying(BaseModel):
    text: str

@app.post("/sayings")
def create_saying(req: Saying):
    vector = generate_embedding(req.text)
    insert_saying(Item(saying=req.text, embedding=vector))
    return req

@app.get("/search")
def find_saying(query: str):
    print(f"query: {query}")
    query_vector = generate_embedding(query)
    result = search_saying(query_vector)
    sayings = []
    for res in result:
        sayings.append(Saying(
            text=res.saying
        ))
    
    return sayings

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
