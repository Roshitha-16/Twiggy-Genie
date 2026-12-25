
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


restaurants = load_json("restaurants.json")
dishes = load_json("dishes.json")
intents = load_json("intents.json")


def get_dataset_summary():
    return {
        "restaurants": len(restaurants),
        "dishes": len(dishes),
        "evaluation_intents": len(intents),
        "cities": sorted({
            restaurant["city"]
            for restaurant in restaurants
        })
    }


if __name__ == "__main__":
    print(json.dumps(get_dataset_summary(), indent=4))
