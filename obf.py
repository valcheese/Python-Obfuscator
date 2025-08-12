import ast
import random
import string
import base64
import zlib
import argparse
import sys
from typing import Dict, Set

class PythonObfuscator:
    def __init__(self):
        self.name_mapping: Dict[str, str] = {}
        self.used_names: Set[str] = set()
        
    def generate_random_name(self, length: int = 8) -> str:
        while True:
            name = ''.join(random.choices(string.ascii_letters + '_', k=length))
            if name not in self.used_names and not name[0].isdigit():
                self.used_names.add(name)
                return name
    
    def obfuscate_strings(self, code: str) -> str:
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            print(f"Syntax error in input code: {e}")
            return code
            
        class StringObfuscator(ast.NodeTransformer):
            def __init__(self):
                self.in_fstring = False
                
            def visit_JoinedStr(self, node):
                return node
                
            def visit_FormattedValue(self, node):
                return node
            
            def visit_Str(self, node):
                if self.in_fstring:
                    return node
                try:
                    encoded = base64.b64encode(node.s.encode()).decode()
                    return ast.Call(
                        func=ast.Attribute(
                            value=ast.Call(
                                func=ast.Attribute(
                                    value=ast.Name(id='base64', ctx=ast.Load()),
                                    attr='b64decode',
                                    ctx=ast.Load()
                                ),
                                args=[ast.Str(s=encoded)],
                                keywords=[]
                            ),
                            attr='decode',
                            ctx=ast.Load()
                        ),
                        args=[],
                        keywords=[]
                    )
                except:
                    return node
            
            def visit_Constant(self, node):
                if self.in_fstring:
                    return node
                if isinstance(node.value, str):
                    try:
                        encoded = base64.b64encode(node.value.encode()).decode()
                        return ast.Call(
                            func=ast.Attribute(
                                value=ast.Call(
                                    func=ast.Attribute(
                                        value=ast.Name(id='base64', ctx=ast.Load()),
                                        attr='b64decode',
                                        ctx=ast.Load()
                                    ),
                                    args=[ast.Constant(value=encoded)],
                                    keywords=[]
                                ),
                                attr='decode',
                                ctx=ast.Load()
                            ),
                            args=[],
                            keywords=[]
                        )
                    except:
                        return node
                return node
        
        transformer = StringObfuscator()
        try:
            new_tree = transformer.visit(tree)
            import_node = ast.Import(names=[ast.alias(name='base64', asname=None)])
            new_tree.body.insert(0, import_node)
            try:
                return ast.unparse(new_tree)
            except (AttributeError, Exception):
                try:
                    import astor
                    return astor.to_source(new_tree)
                except:
                    print("Warning: String obfuscation failed, skipping this step...")
                    return code
        except Exception as e:
            print(f"Warning: String obfuscation failed ({e}), skipping this step...")
            return code
    
    def obfuscate_variable_names(self, code: str) -> str:
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            print(f"Syntax error in input code: {e}")
            return code
            
        class AdvancedScopeAnalyzer(ast.NodeVisitor):
            def __init__(self):
                self.scopes = [{}]
                self.global_names = set()
                self.function_names = set()
                self.class_names = set()
                self.imports = set()
                self.nonlocal_names = set()
                self.safe_to_rename = set()
                
            def push_scope(self):
                self.scopes.append({})
                
            def pop_scope(self):
                if len(self.scopes) > 1:
                    self.scopes.pop()
                    
            def current_scope(self):
                return self.scopes[-1]
                
            def visit_Import(self, node):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name.split('.')[0]
                    self.imports.add(name)
                    self.current_scope()[name] = 'import'
                self.generic_visit(node)
                
            def visit_ImportFrom(self, node):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name
                    self.imports.add(name)
                    self.current_scope()[name] = 'import'
                self.generic_visit(node)
                
            def visit_Global(self, node):
                for name in node.names:
                    self.global_names.add(name)
                    self.current_scope()[name] = 'global'
                self.generic_visit(node)
                
            def visit_Nonlocal(self, node):
                for name in node.names:
                    self.nonlocal_names.add(name)
                    self.current_scope()[name] = 'nonlocal'
                self.generic_visit(node)
                
            def visit_FunctionDef(self, node):
                self.function_names.add(node.name)
                if not node.name.startswith('_'):
                    self.safe_to_rename.add(node.name)
                self.current_scope()[node.name] = 'function'
                self.push_scope()
                for arg in node.args.args:
                    if arg.arg not in ['self', 'cls']:
                        self.current_scope()[arg.arg] = 'parameter'
                        if not arg.arg.startswith('_'):
                            self.safe_to_rename.add(arg.arg)
                self.generic_visit(node)
                self.pop_scope()
                
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)
                
            def visit_ClassDef(self, node):
                self.class_names.add(node.name)
                if not node.name.startswith('_'):
                    self.safe_to_rename.add(node.name)
                self.current_scope()[node.name] = 'class'
                self.push_scope()
                self.generic_visit(node)
                self.pop_scope()
                
            def visit_Name(self, node):
                if isinstance(node.ctx, ast.Store):
                    if (node.id not in self.global_names and 
                        node.id not in self.nonlocal_names and
                        node.id not in self.imports and
                        not node.id.startswith('_') and
                        len(node.id) > 1):
                        self.current_scope()[node.id] = 'local'
                        if len(node.id) > 1 and not node.id in ['i', 'j', 'k', 'x', 'y', 'z']:
                            self.safe_to_rename.add(node.id)
                elif isinstance(node.ctx, (ast.Load, ast.Del)):
                    found_in_scope = False
                    for scope in reversed(self.scopes):
                        if node.id in scope:
                            found_in_scope = True
                            break
                    if not found_in_scope:
                        if (node.id not in self.imports and 
                            node.id not in self.get_builtins()):
                            self.global_names.add(node.id)
                self.generic_visit(node)
                
            def get_builtins(self):
                return {
                    'print', 'len', 'str', 'int', 'float', 'list', 'dict', 'tuple', 'set', 
                    'range', 'enumerate', 'zip', 'map', 'filter', 'sum', 'max', 'min', 
                    'abs', 'round', 'sorted', 'reversed', 'any', 'all', 'open', 'input',
                    'type', 'isinstance', 'hasattr', 'getattr', 'setattr', 'delattr',
                    'Exception', 'ValueError', 'TypeError', 'KeyError', 'IndexError',
                    'AttributeError', 'ImportError', 'ModuleNotFoundError', 'FileNotFoundError',
                    'True', 'False', 'None', 'NotImplemented', 'Ellipsis',
                    'exec', 'eval', 'compile', 'globals', 'locals', 'vars',
                    'super', 'property', 'staticmethod', 'classmethod',
                    'Thread', 'Lock', 'RLock', 'Event', 'Condition', 'Semaphore',
                    'threading', 'time', 'logging', 'sys', 'os', 'json', 'base64',
                    'requests', 'discord', 'asyncio', 'aiohttp'
                }
        
        analyzer = AdvancedScopeAnalyzer()
        analyzer.visit(tree)
        safe_names = analyzer.safe_to_rename - analyzer.imports - analyzer.global_names
        common_patterns = {'client', 'bot', 'token', 'guild', 'channel', 'message', 'user', 'member'}
        safe_names = safe_names - common_patterns
        for name in safe_names:
            self.name_mapping[name] = self.generate_random_name()
        print(f"Renaming {len(self.name_mapping)} variables safely")
        class ConservativeNameTransformer(ast.NodeTransformer):
            def __init__(self, mapping):
                self.mapping = mapping
                self.function_scope = False
                
            def visit_Name(self, node):
                if (node.id in self.mapping and 
                    not node.id.startswith('_')):
                    original_id = node.id
                    node.id = self.mapping[node.id]
                return node
                
            def visit_FunctionDef(self, node):
                old_scope = self.function_scope
                self.function_scope = True
                if node.name in self.mapping and not node.name.startswith('_'):
                    node.name = self.mapping[node.name]
                for arg in node.args.args:
                    if (arg.arg in self.mapping and 
                        arg.arg not in ['self', 'cls'] and
                        not arg.arg.startswith('_')):
                        arg.arg = self.mapping[arg.arg]
                result = self.generic_visit(node)
                self.function_scope = old_scope
                return result
                
            def visit_AsyncFunctionDef(self, node):
                return self.visit_FunctionDef(node)
                
            def visit_ClassDef(self, node):
                if node.name in self.mapping and not node.name.startswith('_'):
                    node.name = self.mapping[node.name]
                return self.generic_visit(node)
        
        transformer = ConservativeNameTransformer(self.name_mapping)
        new_tree = transformer.visit(tree)
        try:
            return ast.unparse(new_tree)
        except (AttributeError, Exception):
            try:
                import astor
                return astor.to_source(new_tree)
            except:
                print("Warning: Variable name obfuscation failed, using minimal approach...")
                return self._minimal_safe_obfuscation(code)
    
    def _minimal_safe_obfuscation(self, code: str) -> str:
        try:
            tree = ast.parse(code)
        except:
            return code
        mapping = {}
        class MinimalCollector(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                if (not node.name.startswith('_') and 
                    len(node.name) > 3 and
                    node.name not in ['main', 'run', 'start', 'stop', 'init']):
                    mapping[node.name] = self.generate_random_name()
                self.generic_visit(node)
                
            def visit_ClassDef(self, node):
                if (not node.name.startswith('_') and 
                    len(node.name) > 3):
                    mapping[node.name] = self.generate_random_name()
                self.generic_visit(node)
        
        collector = MinimalCollector()
        collector.visit(tree)
        class MinimalTransformer(ast.NodeTransformer):
            def visit_FunctionDef(self, node):
                if node.name in mapping:
                    node.name = mapping[node.name]
                return self.generic_visit(node)
                
            def visit_ClassDef(self, node):
                if node.name in mapping:
                    node.name = mapping[node.name]
                return self.generic_visit(node)
        
        transformer = MinimalTransformer()
        new_tree = transformer.visit(tree)
        try:
            return ast.unparse(new_tree)
        except:
            return code
    
    def add_dummy_code(self, code: str) -> str:
        dummy_vars = []
        for i in range(random.randint(3, 8)):
            var_name = self.generate_random_name()
            value = random.randint(1, 1000)
            dummy_vars.append(f"{var_name} = {value}")
        dummy_ops = []
        for i in range(random.randint(2, 5)):
            var1 = random.choice([v.split(' = ')[0] for v in dummy_vars])
            var2 = random.choice([v.split(' = ')[0] for v in dummy_vars])
            op_name = self.generate_random_name()
            dummy_ops.append(f"{op_name} = {var1} + {var2}")
        dummy_code = '\n'.join(dummy_vars + dummy_ops) + '\n\n'
        return dummy_code + code
    
    def compress_and_encode(self, code: str) -> str:
        compressed = zlib.compress(code.encode())
        encoded = base64.b64encode(compressed).decode()
        wrapper = f'''import base64, zlib
exec(zlib.decompress(base64.b64decode("{encoded}")).decode())'''
        return wrapper
    
    def obfuscate(self, input_file: str, output_file: str, level: int = 1):
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                original_code = f.read()
        except FileNotFoundError:
            print(f"Error: Input file '{input_file}' not found.")
            return
        except Exception as e:
            print(f"Error reading input file: {e}")
            return
        obfuscated_code = original_code
        if level >= 1:
            print("Applying variable name obfuscation...")
            obfuscated_code = self.obfuscate_variable_names(obfuscated_code)
        if level >= 2:
            print("Applying string obfuscation...")
            obfuscated_code = self.obfuscate_strings(obfuscated_code)
        if level >= 3:
            print("Adding dummy code...")
            obfuscated_code = self.add_dummy_code(obfuscated_code)
        if level >= 4:
            print("Applying compression and encoding...")
            obfuscated_code = self.compress_and_encode(obfuscated_code)
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(obfuscated_code)
            print(f"Obfuscated code written to '{output_file}'")
        except Exception as e:
            print(f"Error writing output file: {e}")

def main():
    parser = argparse.ArgumentParser(description='Obfuscate Python scripts')
    parser.add_argument('input', help='Input Python file to obfuscate')
    parser.add_argument('-o', '--output', help='Output file (default: input_obfuscated.py)')
    parser.add_argument('-l', '--level', type=int, choices=[1, 2, 3, 4], default=2,
                       help='Obfuscation level (1-4, default: 2)')
    args = parser.parse_args()
    if not args.output:
        base_name = args.input.rsplit('.py', 1)[0]
        args.output = f"{base_name}_obfuscated.py"
    print(f"Obfuscating '{args.input}' with level {args.level}...")
    obfuscator = PythonObfuscator()
    obfuscator.obfuscate(args.input, args.output, args.level)

if __name__ == "__main__":
    main()