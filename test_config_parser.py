import unittest
import yaml
from config_parser import ConfigParser

class TestConfigParser(unittest.TestCase):
    def setUp(self):
        self.parser = ConfigParser()
    
    def test_number(self):
        result = self.parser.process("42")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, 42)
    
    def test_negative_number(self):
        result = self.parser.process("-15")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, -15)
    
    def test_simple_array(self):
        result = self.parser.process("'( 1 2 3 )")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, [1, 2, 3])
    
    def test_nested_array(self):
        result = self.parser.process("'( 1 '( 2 3 ) 4 )")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, [1, [2, 3], 4])
    
    def test_simple_dict(self):
        result = self.parser.process("{ name => 30, age => 25 }")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, {'name': 30, 'age': 25})
    
    def test_nested_dict(self):
        result = self.parser.process("{ a => { b => { c => 1 } } }")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, {'a': {'b': {'c': 1}}})
    
    def test_global_constants(self):
        result = self.parser.process("global x = 10; { y => ![x] }")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, {'y': 10})
    
    def test_array_in_dict(self):
        result = self.parser.process("{ scores => '( 95 87 92 ) }")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data['scores'], [95, 87, 92])
    
    def test_dict_in_array(self):
        result = self.parser.process("'( 1 { key => 2 } 3 )")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, [1, {'key': 2}, 3])
    
    def test_comments(self):
        result = self.parser.process("% комментарий\n{ key => 42 }")
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data, {'key': 42})
    
    def test_error_undefined_constant(self):
        result = self.parser.process("{ value => ![undefined] }")
        self.assertTrue("Ошибка" in result, msg=result)
    
    def test_error_syntax(self):
        result = self.parser.process("{ key => 42")
        self.assertTrue("Ошибка" in result, msg=result)
    
    def test_error_missing_arrow(self):
        result = self.parser.process("{ key 42 }")
        self.assertTrue("Ошибка" in result, msg=result)
    
    # Три примера из разных предметных областей (с именами БЕЗ подчеркивания)
    def test_example_1_web_server_configuration(self):
        """Пример 1: Конфигурация веб-сервера"""
        config = """global maxconnections = 1000;
global timeout = 30;
{
    server => {
        host => 8080,
        workers => 4,
        limits => {
            maxconnections => ![maxconnections],
            timeout => ![timeout]
        }
    }
}"""
        result = self.parser.process(config)
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data['server']['host'], 8080)
        self.assertEqual(data['server']['workers'], 4)
        self.assertEqual(data['server']['limits']['maxconnections'], 1000)
        self.assertEqual(data['server']['limits']['timeout'], 30)
    
    def test_example_2_game_configuration(self):
        """Пример 2: Настройки игры"""
        config = """global maxscore = 10000;
global lives = 3;
{
    game => {
        difficulty => {
            easy => {
                enemies => 5,
                speed => 1
            },
            hard => {
                enemies => 20,
                speed => 3
            }
        },
        scoring => {
            maxscore => ![maxscore],
            bonuses => '( 100 200 500 )
        }
    }
}"""
        result = self.parser.process(config)
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data['game']['difficulty']['easy']['enemies'], 5)
        self.assertEqual(data['game']['difficulty']['hard']['enemies'], 20)
        self.assertEqual(data['game']['scoring']['maxscore'], 10000)
        self.assertEqual(data['game']['scoring']['bonuses'], [100, 200, 500])
    
    def test_example_3_database_configuration(self):
        """Пример 3: Конфигурация базы данных"""
        config = """global poolsize = 10;
global cachesize = 1024;
{
    database => {
        connections => {
            primary => {
                host => 3306,
                pool => ![poolsize],
                timeout => 5
            },
            replica => {
                host => 3307,
                pool => 5
            }
        },
        cache => {
            enabled => 1,
            size => ![cachesize]
        }
    }
}"""
        result = self.parser.process(config)
        self.assertFalse("Ошибка" in result, msg=result)
        data = yaml.safe_load(result)
        self.assertEqual(data['database']['connections']['primary']['host'], 3306)
        self.assertEqual(data['database']['connections']['primary']['pool'], 10)
        self.assertEqual(data['database']['cache']['size'], 1024)

if __name__ == "__main__":
    unittest.main()