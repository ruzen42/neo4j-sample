import random
from faker import Faker

fake = Faker()

ELEMENTS = [
    "Iron", "Carbon", "Silicon", "Manganese", "Phosphorus", "Sulfur", "Chromium",
    "Nickel", "Molybdenum", "Copper", "Aluminum", "Cobalt", "Titanium", "Tungsten",
    "Vanadium", "Zinc", "Tin", "Lead", "Magnesium", "Silver", "Gold", "Platinum"
]

def generate_random_alloys(count=100):
    alloys_dataset = {}
    
    for _ in range(count):
        alloy_name = f"{fake.word().capitalize()}-{random.randint(100, 999)}"
        
        num_ingredients = random.randint(2, 5)
        selected_elements = random.sample(ELEMENTS, num_ingredients)
        
        raw_weights = [random.random() for _ in range(num_ingredients)]
        total_weight = sum(raw_weights)
        
        proportions = [round(w / total_weight, 4) for w in raw_weights]
        
        difference = round(1.0 - sum(proportions), 4)
        proportions[0] = round(proportions[0] + difference, 4)
        
        alloys_dataset[alloy_name] = {
            element: prop for element, prop in zip(selected_elements, proportions)
        }
        
    return alloys_dataset

if __name__ == "__main__":
    large_dataset = generate_random_alloys(count=5)
    for alloy, ing in large_dataset.items():
        print(f"Alloy: {alloy} -> {ing}")
