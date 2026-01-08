import json

class Scene:
    def __init__(self, name, description="", characters=None, objects=None, lighting="normal", time_of_day="day"):
        self.name = name
        self.description = description
        self.characters = characters if characters is not None else []
        self.objects = objects if objects is not None else []
        self.lighting = lighting
        self.time_of_day = time_of_day
        self.map = []
        self.character_positions = {}

    def add_character(self, character, x=0, y=0):
        if character not in self.characters:
            self.characters.append(character)
            self.character_positions[character] = {"x": x, "y": y}

    def move_character(self, character, dx, dy):
        if character not in self.character_positions:
            return False
        pos = self.character_positions[character]
        new_x = pos["x"] + dx
        new_y = pos["y"] + dy
        tile = self.get_tile(new_x, new_y)
        if tile in ("f", "d"):
            self.character_positions[character] = {"x": new_x, "y": new_y}
            return True
        return False

    def remove_character(self, character):
        if character in self.characters:
            self.characters.remove(character)
            self.character_positions.pop(character, None)

    def add_object(self, obj):
        if obj not in self.objects:
            self.objects.append(obj)

    def remove_object(self, obj):
        if obj in self.objects:
            self.objects.remove(obj)

    def set_lighting(self, lighting):
        self.lighting = lighting

    def set_time_of_day(self, time_of_day):
        self.time_of_day = time_of_day

    def load_map_from_file(self, filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            self.map = [list(line.strip()) for line in f.readlines() if line.strip()]

    def get_tile(self, x, y):
        if 0 <= y < len(self.map) and 0 <= x < len(self.map[y]):
            return self.map[y][x]
        return None

    def describe(self):
        return {
            "name": self.name,
            "description": self.description,
            "character_sheets": self.characters,
            "objects": self.objects,
            "lighting": self.lighting,
            "time_of_day": self.time_of_day,
            "map": self.map,
            "positions": self.character_positions
        }

    def save_to_file(self, filepath):
        with open(filepath, 'w') as f:
            json.dump(self.describe(), f, indent=4)

    @staticmethod
    def load_from_file(filepath):
        with open(filepath, 'r') as f:
            data = json.load(f)
        scene = Scene(
            name=data.get("name", "Unnamed Scene"),
            description=data.get("description", ""),
            characters=data.get("character_sheets", []),
            objects=data.get("objects", []),
            lighting=data.get("lighting", "normal"),
            time_of_day=data.get("time_of_day", "day")
        )
        scene.map = data.get("map", [])
        scene.character_positions = data.get("positions", {})
        return scene

if __name__ == "__main__":
    test_scene = Scene(
        name="Bilgerat's Cellar",
        description="A cramped cellar filled with goblin junk, dust, and the smell of damp stone.",
        objects=["Rope", "Crate", "Candle"],
        lighting="dim",
        time_of_day="night"
    )
    test_scene.load_map_from_file("../scenes/bilgerats_cellar/bilgerats_cellar.txt")
    test_scene.add_character("Rynn Dragonwhisper", x=2, y=2)
    moved = test_scene.move_character("Rynn Dragonwhisper", dx=1, dy=0)
    pos = test_scene.character_positions["Rynn Dragonwhisper"]
    print(f"Moved: {moved}, New Position: ({pos['x']}, {pos['y']})")
    test_scene.save_to_file("bilgerats_cellar_test.json")
    print("✅ Bilgerat's Cellar scene with character movement saved to bilgerats_cellar_test.json")
