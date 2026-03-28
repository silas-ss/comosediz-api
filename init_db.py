from vectorizer import generate_embedding
from db import insert_saying, search_saying, Item
import uvicorn

def load_seed_data():
    lines = []
    with open('./data/sayings.txt', 'r', encoding='utf-8') as file:
        lines = file.readlines()

    sayings = []
    for lin in lines:
        item = Item(
            saying=lin.strip(),
            embedding=generate_embedding(lin.strip())
        )
        insert_saying(item)
        sayings.append(item)
        print(f"Inserted saying: {lin.strip()}")

    print(f"Total sayings inserted: {len(sayings)}")

if __name__ == "__main__":
    load_seed_data()