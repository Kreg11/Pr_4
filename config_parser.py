#!/usr/bin/env python3
import sys
import re
import yaml
from collections import OrderedDict

class ConfigParser:
    def __init__(self):
        self.constants = {}
        self.pos = 0
        self.tokens = []
        
    def remove_comments(self, text):
        lines = text.split('\n')
        result = []
        for line in lines:
            if '%' in line:
                line = line.split('%')[0]
            result.append(line)
        return '\n'.join(result)
    
    def tokenize(self, text):
        # СТРОГО ПО ЗАДАНИЮ: имена [a-zA-Z][a-zA-Z0-9]* - БЕЗ ПОДЧЕРКИВАНИЯ
        patterns = [
            ('NUMBER', r'[+-]?\d+'),
            ('NAME', r'[a-zA-Z][a-zA-Z0-9]*'),  # БЕЗ ПОДЧЕРКИВАНИЯ!
            ('ARRAY_OPEN', r"'\("),
            ('ARRAY_CLOSE', r'\)'),
            ('DICT_OPEN', r'\{'),
            ('DICT_CLOSE', r'\}'),
            ('ARROW', r'=>'),
            ('ASSIGN', r'='),
            ('SEMICOLON', r';'),
            ('CONST_REF_OPEN', r'!\['),
            ('CONST_REF_CLOSE', r'\]'),
            ('COMMA', r','),
            ('WHITESPACE', r'\s+'),
        ]
        
        token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in patterns)
        tokens = []
        
        for match in re.finditer(token_regex, text):
            token_type = match.lastgroup
            token_value = match.group()
            
            if token_type != 'WHITESPACE':
                tokens.append((token_type, token_value))
        
        return tokens
    
    def parse(self, tokens):
        self.tokens = tokens
        self.pos = 0
        
        while self.pos < len(self.tokens) and self.match('NAME', 'global'):
            self.consume('NAME', 'global')
            name = self.consume('NAME')[1]
            self.consume('ASSIGN')
            value = self.parse_value()
            self.consume('SEMICOLON')
            self.constants[name] = value
        
        if self.pos >= len(self.tokens):
            return None
        
        result = self.parse_value()
        
        if self.pos < len(self.tokens):
            raise SyntaxError(f"Неожиданный токен: {self.tokens[self.pos]}")
        
        return result
    
    def parse_value(self):
        if self.match('NUMBER'):
            token_type, value = self.consume('NUMBER')
            return int(value)
        
        elif self.match('ARRAY_OPEN'):
            return self.parse_array()
        
        elif self.match('DICT_OPEN'):
            return self.parse_dict()
        
        elif self.match('CONST_REF_OPEN'):
            return self.parse_const_ref()
        
        else:
            raise SyntaxError(f"Ожидалось значение, получен: {self.tokens[self.pos] if self.pos < len(self.tokens) else 'EOF'}")
    
    def parse_array(self):
        self.consume('ARRAY_OPEN')
        elements = []
        
        while not self.match('ARRAY_CLOSE'):
            if self.pos >= len(self.tokens):
                raise SyntaxError("Незавершенный массив")
            
            elements.append(self.parse_value())
        
        self.consume('ARRAY_CLOSE')
        return elements
    
    def parse_dict(self):
        self.consume('DICT_OPEN')
        items = OrderedDict()
        
        while not self.match('DICT_CLOSE'):
            if self.pos >= len(self.tokens):
                raise SyntaxError("Незавершенный словарь")
            
            if not self.match('NAME'):
                raise SyntaxError(f"Ожидалось имя, получен: {self.tokens[self.pos]}")
            
            name = self.consume('NAME')[1]
            
            if not self.match('ARROW'):
                raise SyntaxError(f"Ожидался ARROW (=>), получен: {self.tokens[self.pos]}")
            self.consume('ARROW')
            
            value = self.parse_value()
            
            items[name] = value
            
            if self.match('COMMA'):
                self.consume('COMMA')
        
        self.consume('DICT_CLOSE')
        return dict(items)
    
    def parse_const_ref(self):
        self.consume('CONST_REF_OPEN')
        name = self.consume('NAME')[1]
        self.consume('CONST_REF_CLOSE')
        
        if name not in self.constants:
            raise NameError(f"Неопределенная константа: {name}")
        
        return self.constants[name]
    
    def match(self, token_type, value=None):
        if self.pos >= len(self.tokens):
            return False
        
        current_type, current_value = self.tokens[self.pos]
        
        if value is None:
            return current_type == token_type
        else:
            return current_type == token_type and current_value == value
    
    def consume(self, token_type, value=None):
        if self.pos >= len(self.tokens):
            raise SyntaxError(f"Ожидался {token_type}, но достигнут конец ввода")
        
        current_type, current_value = self.tokens[self.pos]
        
        if value is None:
            if current_type != token_type:
                raise SyntaxError(f"Ожидался {token_type}, получен {current_type}: {current_value}")
        else:
            if current_type != token_type or current_value != value:
                raise SyntaxError(f"Ожидался {token_type} '{value}', получен {current_type}: {current_value}")
        
        self.pos += 1
        return (current_type, current_value)
    
    def convert_to_yaml(self, data):
        if data is None:
            return ""
        return yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)
    
    def process(self, input_text):
        try:
            cleaned_text = self.remove_comments(input_text)
            
            if not cleaned_text.strip():
                return ""
            
            tokens = self.tokenize(cleaned_text)
            
            result = self.parse(tokens)
            
            yaml_output = self.convert_to_yaml(result)
            
            return yaml_output
            
        except (SyntaxError, NameError) as e:
            return f"Ошибка: {str(e)}"

def main():
    input_text = sys.stdin.read()
    parser = ConfigParser()
    output = parser.process(input_text)
    sys.stdout.write(output)

if __name__ == "__main__":
    main()