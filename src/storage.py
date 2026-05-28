import json
import os

class Plant:
    def __init__(self, id, name, species, picture, area):
        self.id = id
        self.name = name
        self.species = species
        self.picture = picture
        self.area = area

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "species": self.species,
            "picture": self.picture,
            "area": self.area
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data.get("id"),
            data.get("name"),
            data.get("species"),
            data.get("picture"),
            data.get("area")
        )

class Area:
    def __init__(self, id, name):
        self.id = id
        self.name = name

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data.get("id"),
            data.get("name")
        )

class Config:
    def __init__(self, client_id="", client_secret=""):
        self.client_id = client_id
        self.client_secret = client_secret

    def to_dict(self):
        return {
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data.get("client_id", ""),
            data.get("client_secret", "")
        )

class Storage:
    def __init__(self, filename="plants.json", model_class=Plant):
        # Store data files in the parent directory (project root)
        if not os.path.isabs(filename):
            self.filename = os.path.join(os.path.dirname(os.path.dirname(__file__)), filename)
        else:
            self.filename = filename
        
        self.model_class = model_class
        if not os.path.exists(self.filename):
            with open(self.filename, 'w') as f:
                json.dump([], f)

    def load_all(self):
        try:
            with open(self.filename, 'r') as f:
                data = json.load(f)
                return [self.model_class.from_dict(item) for item in data]
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def save_all(self, items):
        with open(self.filename, 'w') as f:
            json.dump([item.to_dict() for item in items], f, indent=4)

    def load_config(self):
        config_path = os.path.join(os.path.dirname(self.filename), "config.json")
        if not os.path.exists(config_path):
            return Config()
        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
                return Config.from_dict(data)
        except (json.JSONDecodeError, FileNotFoundError):
            return Config()

    def save_config(self, config):
        config_path = os.path.join(os.path.dirname(self.filename), "config.json")
        with open(config_path, 'w') as f:
            json.dump(config.to_dict(), f, indent=4)

    def add_item(self, item):
        items = self.load_all()
        if not item.id:
            # Simple ID generation
            max_id = 0
            for existing in items:
                try:
                    max_id = max(max_id, int(existing.id))
                except (ValueError, TypeError):
                    continue
            item.id = str(max_id + 1)
        items.append(item)
        self.save_all(items)

    def delete_item(self, item_id):
        items = self.load_all()
        items = [i for i in items if i.id != item_id]
        self.save_all(items)

    def update_item(self, updated_item):
        items = self.load_all()
        for i, item in enumerate(items):
            if item.id == updated_item.id:
                items[i] = updated_item
                break
        self.save_all(items)

    # Legacy methods for compatibility if needed, but better to update gui.py
    def add_plant(self, plant):
        self.add_item(plant)

    def delete_plant(self, plant_id):
        self.delete_item(plant_id)
