import re
from abc import abstractmethod,ABC
from enum import auto,Enum
import time
from app.scanner import Token
_NUMERIC = re.compile(r"^-?\d+(\.\d+)?$")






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

    def peek(self):
        if not self.is_empty():
            return self.array[-1]
        else:
            return None

    def get(self, index):
        return self.array[index]

    def is_empty(self):
        return len(self.array) == 0

    def size(self):
        return len(self.array)




class ParserError(Exception):
    pass


class ReturnExcep(RuntimeError):
    def __init__(self, value):
        super().__init__()
        self.value = value


# implementing AST for Parsing
class Expr:  # base super class for all Expressions
    pass


class Literal(Expr):
    def __init__(self, value, token_type):
        self.value = value
        self.type = token_type


class Grouping(Expr):
    def __init__(self, expression: Expr):
        self.expression = expression


class Unary(Expr):
    def __init__(self, operator: str, right: Expr):
        self.operator = operator
        self.right = right


class Binary(Expr):
    def __init__(self, left: Expr, operator: str, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right


class PrintStmt:
    def __init__(self, expr: Expr):
        self.expr = expr


class ExprStmt:
    def __init__(self, expr: Expr):
        self.expr = expr


class VarStmt:
    # FIX: Renamed 'indetifier' to 'identifier' for correctness.
    def __init__(self, value: Expr, identifier: Token):
        self.value = value
        self.identifier = identifier


class Asgin(Expr):
    def __init__(self, name, value: Expr):
        self.name = name
        self.value = value

# FIX: Renamed 'Enviorment' to 'Environment' for correct spelling.
class Environment:
    def __init__(self, parent=None):
        self.map = {}
        self.parent = parent

    def define(self, name, value):
        self.map[name] = value

    def ancestor(self, distance):
        environment = self
        for _ in range(distance):
            environment = environment.parent
        return environment

    def accessVarAt(self, distance, name):
        return self.ancestor(distance).map.get(name)

    def assignAt(self, distance, name_token, value):
        self.ancestor(distance).map[name_token.lexeme] = value

    def accessVar(self, name_token):
        name = name_token.lexeme
        if name in self.map:
            return self.map[name]
        if self.parent:
            return self.parent.accessVar(name_token)
        raise NameError(f"[line {name_token.line}] Undefined variable '{name}'.")

    def assign(self, name_token, value):
        name = name_token.lexeme
        if name in self.map:
            self.map[name] = value
            return
        if self.parent:
            self.parent.assign(name_token, value)
            return
        raise NameError(f"[line {name_token.line}] Undefined variable '{name}'.")


def normalize_output(value, roundOff=True):
    if isinstance(value, bool):
        return str(value).lower()  # 'true' or 'false'
    if value is None:
        return "nil"
    if isinstance(value, LoxCallable):
        return str(value)
    if roundOff and _NUMERIC.match(str(value)):
        s = str(value)
        if "." in s:
            # strip off any trailing zeroes…
            s = s.rstrip("0")
            s = s.rstrip(".")
        return s
    return str(value)


class Block:
    def __init__(self, declarations):
        self.declarations = declarations


class IfStmt:
    def __init__(self, condition, ifBranch, elseBranch):
        self.condition = condition
        self.ifBranch = ifBranch
        self.elseBranch = elseBranch


class LogicOperators(Expr):
    def __init__(self, operator, leftExpr, rightExpr):
        self.operator = operator
        self.leftExpr = leftExpr
        self.rightExpr = rightExpr


class WhileStmt:
    def __init__(self, expr, stmt):
        self.condition = expr
        self.stmt = stmt


class Call(Expr):
    def __init__(self, callee, paren, arguments):
        self.callee = callee
        self.paren = paren
        self.arguments = arguments


class LoxCallable(ABC):
    @abstractmethod
    def arity(self):
        pass

    @abstractmethod
    def call(self, interpreter, arguments):
        pass


class Clock(LoxCallable):
    def arity(self):
        return 0

    def call(self, interpreter, arguments):
        return time.time()

    def __str__(self):
        return "<native fn>"


class Return:
    def __init__(self, keyword: Token, value: Expr):
        self.keyword = keyword
        self.value = value


class Function:
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body


class LoxFunction(LoxCallable):
    def __init__(self, declaration: Function, closure: Environment):
        self.declaration = declaration
        self.closure = closure

    def arity(self):
        return len(self.declaration.params)

    def call(self, interpreter, arguments):
        # FIX: Use the corrected 'Environment' class name.
        env = Environment(self.closure)

        for i in range(len(self.declaration.params)):
            env.define(self.declaration.params[i].lexeme, arguments[i])
        try:
            interpreter.executeBlock(self.declaration.body, env)
        except ReturnExcep as val:
            return val.value
        return None

    def __str__(self):
        return f"<fn {self.declaration.name.lexeme}>"



class Visitor:
    def visit(self, node):
        method_name = f"visit_{type(node).__name__.lower()}"
        # FIX: Dynamically generate visitor method names to avoid typos. e.g., visit_logicoperators
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        # This can be used for debugging unknown node types
        # raise NotImplementedError(f"No visit_{type(node).__name__} method")
        pass


class FunctionType(Enum):
    NONE = auto()
    FUNCTION = auto()