from neo4j import GraphDatabase
from neo4j_sample.generator import generate_random_alloys

URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "gnulinux")
dataset = generate_random_alloys(500)

def setup_database(tx):
    print("Очистка базы и запись новых данных...")
    tx.run("MATCH (n) DETACH DELETE n")  
    insert_large_dataset(tx, dataset)

def find_ingredients_by_alloy(tx, alloy_name):
    query = """
    MATCH (alloy:Material {name: $alloy_name, type: 'Alloy'})-[r:CONTAINS]->(ing:Material)
    RETURN ing.name AS ingredient, r.proportion AS proportion
    ORDER BY proportion DESC
    """
    result = tx.run(query, alloy_name=alloy_name)
    return [record.data() for record in result]

def find_minor_ingredients(tx, max_proportion):
    query = """
    MATCH (alloy:Material {type: 'Alloy'})-[r:CONTAINS]->(ing:Material)
    WHERE r.proportion < $max_proportion
    RETURN alloy.name AS alloy, ing.name AS ingredient, r.proportion AS proportion
    ORDER BY proportion DESC
    """
    result = tx.run(query, max_proportion=max_proportion)
    return [record.data() for record in result]

def print_all_alloys(tx):
    query = """
    MATCH (alloy:Material {type: 'Alloy'})-[r:CONTAINS]->(ing:Material)
    RETURN alloy.name AS alloy, ing.name AS ingredient, r.proportion AS proportion
    """
    return [record.data() for record in tx.run(query)]

def find_alloys_containing_all_ingredients(tx, ingredients_names):
    query = """
    MATCH (alloy:Material {type: 'Alloy'})-[r:CONTAINS]->(ing:Material)
    WHERE ing.name IN $ingredients_names
    WITH alloy, count(ing) AS found_ingredients
    WHERE found_ingredients = size($ingredients_names)
    RETURN alloy.name AS alloy
    """
    result = tx.run(query, ingredients_names=ingredients_names)
    return [record.data()["alloy"] for record in result]

def insert_large_dataset(tx, dataset):
    payload = []
    for alloy_name, ingredients in dataset.items():
        for ing_name, proportion in ingredients.items():
            payload.append({
                "alloy": alloy_name,
                "ingredient": ing_name,
                "proportion": proportion
            })

    bulk_query = """
    UNWIND $data AS row
    MERGE (a:Material {name: row.alloy, type: 'Alloy'})
    MERGE (i:Material {name: row.ingredient, type: 'Element'})
    MERGE (a)-[r:CONTAINS]->(i)
    SET r.proportion = row.proportion
    """
    
    tx.run(bulk_query, data=payload)


if __name__ == "__main__":
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        driver.verify_connectivity()
        
        #with driver.session(database="neo4j") as session:
            #session.execute_write(setup_database)

        with driver.session(database="neo4j") as session:
            while True:
                print(">>", end="")
                input_shell = input().split()
                input_word = input_shell[0]
                if input_word == "contains":
                    target_ingredient = input_shell[1:]
                    print(f"\n--- What can be made with '{target_ingredient}'? ---")
                    possible_alloys = session.execute_read(find_alloys_containing_all_ingredients, target_ingredient)
                    if possible_alloys:
                        for item in possible_alloys:
                            print(item)
                    else:
                        print(f"No alloys found that require '{target_ingredient}'.")
                elif input_word == "find-allow":
                    print("Search allow")
                    alloy = input_shell[1]
                    found = session.execute_read(find_ingredients_by_alloy, alloy)
                    if found:
                        print(found)
                    else:
                        print(f"No alloys with name {alloy} found :('.")
                        





