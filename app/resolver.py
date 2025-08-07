from app.utils import FunctionType,Visitor
import sys


class Resolver(Visitor):
    def __init__(self, interpreter):
        self.interpreter = interpreter
        self.scopes = []  # a stack of dicts representing scopes
        self.current_function = FunctionType.NONE
        self.had_error = False

    def error(self, token, message):
        line = token.line if hasattr(token, "line") else "N/A"
        sys.stderr.write(f"[line {line}] Error: {message}\n")
        self.had_error = True

    def _begin_scope(self):
        self.scopes.append({})

    def _end_scope(self):
        self.scopes.pop()

    def resolve(self, statements):
        for statement in statements:
            self.visit(statement)

    def _declare(self, name_token):
        if not self.scopes:
            return
        scope = self.scopes[-1]
        if name_token.lexeme in scope:
            self.error(name_token,
                       "Already a variable with this name in this scope.")
        scope[name_token.lexeme] = False  # declared 'but not ready'

    def _define(self, name_token):
        if not self.scopes:
            return
        self.scopes[-1][name_token.lexeme] = True

    def _resolve_local(self, expr, name_token):
        for i in range(len(self.scopes) - 1, -1, -1):
            if name_token.lexeme in self.scopes[i]:
                distance = len(self.scopes) - i - 1
                self.interpreter.resolve(expr, distance)
                return

    def visit_block(self, stmt):
        self._begin_scope()
        self.resolve(stmt.declarations)
        self._end_scope()

    def visit_varstmt(self, stmt):
        self._declare(stmt.identifier)
        if stmt.value is not None:
            self.visit(stmt.value)
        self._define(stmt.identifier)

    def visit_function(self, stmt):
        self._declare(stmt.name)
        self._define(stmt.name)
        self._resolve_function(stmt, FunctionType.FUNCTION)

    def _resolve_function(self, func_node, func_type):
        enclosing_function = self.current_function
        self.current_function = func_type

        self._begin_scope()
        for param in func_node.params:
            self._declare(param)
            self._define(param)
        self.resolve(func_node.body.declarations)
        self._end_scope()

        self.current_function = enclosing_function

    def visit_asgin(self, expr):
        self.visit(expr.value)  # Resolve the assigned value
        self._resolve_local(expr, expr.name)

    def visit_literal(self, expr):
        if expr.type == "IDENTIFIER":
            name_token = expr.value
            if self.scopes and self.scopes[-1].get(name_token.lexeme) is False:
                self.error(
                    name_token,
                    "Can't read local variable in its own initializer")
            self._resolve_local(expr, name_token)

    def visit_return(self, stmt):
        if self.current_function == FunctionType.NONE:
            self.error(stmt.keyword, "Can't return from top-level code.")
        if stmt.value is not None:
            self.visit(stmt.value)

    def visit_exprstmt(self, stmt):
        self.visit(stmt.expr)

    def visit_printstmt(self, stmt):
        self.visit(stmt.expr)

    def visit_ifstmt(self, stmt):
        self.visit(stmt.condition)
        self.visit(stmt.ifBranch)
        if stmt.elseBranch is not None:
            self.visit(stmt.elseBranch)

    def visit_whilestmt(self, stmt):
        self.visit(stmt.condition)
        self.visit(stmt.stmt)

    def visit_binary(self, expr):
        self.visit(expr.left)
        self.visit(expr.right)
    
    def visit_logicoperators(self, expr):
        self.visit(expr.leftExpr)
        self.visit(expr.rightExpr)

    def visit_unary(self, expr):
        self.visit(expr.right)
    
    def visit_grouping(self, expr):
        self.visit(expr.expression)

    def visit_call(self, expr):
        self.visit(expr.callee)
        for argument in expr.arguments:
            self.visit(argument)

