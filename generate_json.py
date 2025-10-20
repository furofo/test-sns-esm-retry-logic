class AnimeCharacter:
    def __init__(self, name, age, anime_title, role):
        self.name = name
        self.age = age
        self.anime_title = anime_title
        self.role = role

    def to_dict(self):
        return {
            "name": self.name,
            "age": self.age,
            "anime_title": self.anime_title,
            "role": self.role
        }
    
# function to generate JSON representation of number of anime characters provided as input
def generate_json(characters: list[AnimeCharacter]) -> str:
    import json
    
    characters_list = [char.to_dict() for char in characters]
    return json.dumps(characters_list, indent=4)

# function to make animcharacter classes bases on provider number of characters
def create_characters(num_characters) -> list[AnimeCharacter]:
    characters = []
    for i in range(num_characters):
        name = f"Character_{i+1}"
        age = i + 10  # Assigning a default age
        anime_title = f"Anime_{i+1}"
        role = "protagonist" if i % 2 == 0 else "antagonist"
        character = AnimeCharacter(name, age, anime_title, role)
        characters.append(character)
    return characters

# take a list of json objects wirte to file called anime_characters.json
def write_to_file(json_data: str, filename: str = "anime_characters.json"):
    with open(filename, 'w') as file:
        file.write(json_data)

if __name__ == "__main__":
    num_characters = 20# Example number of characters
    characters = create_characters(num_characters)
    json_data = generate_json(characters)
    write_to_file(json_data)