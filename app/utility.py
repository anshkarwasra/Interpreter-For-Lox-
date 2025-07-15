import re
_NUMERIC = re.compile(r'^-?\d+(\.\d+)?$')


import sys


class Token():
    def __init__(self, token_type, lexeme, literal, line):
        self.token_type = token_type
        self.lexeme = lexeme
        self.literal = literal
        self.line = line
    
    def __str__(self):
        return f"{self.token_type} {self.lexeme} {self.literal}"

class Stack:
    def __init__(self):
        self.array = []
    
    def push(self, eli):
        self.array.append(eli)
    
    def pop(self):
        if not self.is_empty():
            return self.array.pop()
        else:
            return None
    
    def seek(self):
        if not self.is_empty():
            return self.array[-1]
        else:
            return None

    def is_empty(self):
        return len(self.array) == 0
    
    def matchParen(self):
        if len(self.array) >= 2 and (self.seek() == ')' and  self.array[-2] == '('):
            self.array.pop()
            return True
        return False
        
    

    def size(self):
        return len(self.array)



def handleTrailingZeros(lexeme):
    stripedLexeme = lexeme.rstrip('0')
    if len(stripedLexeme.split('.')[1]) > 0:
        return stripedLexeme
    return stripedLexeme + '0'       

# implementing AST for Parsing 
class Expr: # base super class for all Expressions
    pass

class Literal(Expr):
    def __init__(self,value,token_type):
        self.value = value
        self.type = token_type
    
class Grouping(Expr):
    def __init__(self,expression: Expr):
        self.expression = expression

class Unary(Expr):
    def __init__(self,operator: str, right: Expr):
        self.operator = operator
        self.right = right

class Binary(Expr):
    def __init__(self,left: Expr,operator: str, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right

class PrintStmt:
    def __init__(self,expr: Expr):
        self.expr = expr

class ExprStmt:
    def __init__(self,expr: Expr):
        self.expr = expr

class VarStmt:
    def __init__(self,value: Expr,indetifier:Token):
        self.value = value
        self.identifier = indetifier

class Enviorment:
    def __init__(self):
        self.map = {}
    
    def define(self,name,value):
        print('got the following name and value',name,value,file=sys.stderr)
        self.map[name] = value
    def accessVar(self,name):
        print('got the following name:- ',name,file=sys.stderr)
        return self.map[name]

def normalize_output(value,roundOff=True):
    if isinstance(value, bool):
        return str(value).lower()   # 'true' or 'false'
    if value is None:
        return 'nil'
    if roundOff and  _NUMERIC.match(str(value)):
        s = str(value)
        if "." in s:
            # strip off any trailing zeroes…
            s = s.rstrip("0")
            s = s.rstrip(".")
        return s
    return str(value)





# A Visitor Pattern Printer for AST
def ast_to_string(node: Expr) -> str:
    if isinstance(node,Literal):
        return normalize_output(node.value,roundOff=False)
    if isinstance(node,Grouping):
        return f"(group {ast_to_string(node.expression)})"
    if isinstance(node,Unary):
        return f"({node.operator} {ast_to_string(node.right)})"
    if isinstance(node,Binary):
        left = ast_to_string(node.left)
        right = ast_to_string(node.right)
        return f"({node.operator} {left} {right})"
    raise RuntimeError(f"Unknown node Type: {type(node)}")

# Implementing Evaluator for our Interpreter 
def format_number(n: float) -> str:
    s = f"{n}"          # e.g. "13.0", "12.1", "12.10"
    if "." in s:
        # strip off any trailing zeroes…
        s = s.rstrip("0")
        s = s.rstrip(".")
    return s