import unittest
import os
import json
from src.storage import Storage, Plant, Area

class TestStorage(unittest.TestCase):
    def setUp(self):
        self.test_file = "test_plants.json"
        self.storage = Storage(self.test_file)

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_add_and_load(self):
        plant = Plant(None, "Rose", "Rosa", "rose.jpg", "Garden")
        self.storage.add_item(plant)
        
        plants = self.storage.load_all()
        self.assertEqual(len(plants), 1)
        self.assertEqual(plants[0].name, "Rose")
        self.assertEqual(plants[0].species, "Rosa")

    def test_delete(self):
        plant = Plant("1", "Rose", "Rosa", "rose.jpg", "Garden")
        self.storage.add_item(plant)
        self.storage.delete_item("1")
        
        plants = self.storage.load_all()
        self.assertEqual(len(plants), 0)

    def test_update(self):
        plant = Plant("1", "Rose", "Rosa", "rose.jpg", "Garden")
        self.storage.add_item(plant)
        
        updated_plant = Plant("1", "Red Rose", "Rosa chinensis", "red_rose.jpg", "Backyard")
        self.storage.update_item(updated_plant)
        
        plants = self.storage.load_all()
        self.assertEqual(len(plants), 1)
        self.assertEqual(plants[0].name, "Red Rose")
        self.assertEqual(plants[0].species, "Rosa chinensis")
        self.assertEqual(plants[0].picture, "red_rose.jpg")
        self.assertEqual(plants[0].area, "Backyard")

    def test_area_storage(self):
        area_file = "test_areas.json"
        area_storage = Storage(area_file, model_class=Area)
        area = Area(None, "Living Room")
        area_storage.add_item(area)
        
        areas = area_storage.load_all()
        self.assertEqual(len(areas), 1)
        self.assertEqual(areas[0].name, "Living Room")
        
        if os.path.exists(area_file):
            os.remove(area_file)

if __name__ == "__main__":
    unittest.main()
