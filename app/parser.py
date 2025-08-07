from app.utils import Literal,Grouping,Binary,Unary,ParserError,Expr,Call,LogicOperators,Asgin,Return,Block,ExprStmt,WhileStmt,IfStmt,VarStmt,Function,normalize_output,PrintStmt
import sys


class Parser:
    def __init__(self, tokenList, tokenErrs=None):
        self.tokens = tokenList
        self.currentIndex = 0
        self.errList = []
        self.tokenErrs = tokenErrs

    def peek(self):
        return self.tokens[self.currentIndex]

    def advance(self):

        if not self.isAtEnd():
            self.currentIndex += 1
        return self.previous()

    def match(self, *types):
        for type in types:
            if self.check(type):
                self.advance()
                return True
        return False

    def isAtEnd(self):
        return self.peek().token_type == "EOF"

    def previous(self, mag=1):
        return self.tokens[self.currentIndex - mag]

    def check(self, type):
        if self.isAtEnd():
            return False
        token = self.peek()
        # For keywords like 'false', 'true', 'nil', 'print', check the lexeme
        if type in ["false", "true", "nil", "print"]:
            return token.lexeme == type

        # For operators and other tokens, check token_type
        if token.token_type == type:
            return True

        # Also check lexeme for operators
        if token.lexeme == type:
            return True

        return False

    def consume(self, type, message):
        if self.check(type):
            return self.advance()
        current_token = self.peek()
        self.errList.append(f"{message} Got {current_token.lexeme}")
        raise ParserError()

    def primary(self):

        if self.match("nil"):
            return Literal(None, "NIL")
        if self.match("true"):
            return Literal(True, "TRUE")
        if self.match("false"):
            return Literal(False, "FALSE")

        if self.match("NUMBER", "STRING"):
            return Literal(self.previous().literal, self.previous().token_type)
        if self.match("IDENTIFIER"):
            # FIX: Store the entire Token in the Literal node, not just the lexeme.
            # This preserves the line number and makes the token a unique object for the resolver.
            return Literal(self.previous(), "IDENTIFIER")

        if self.match("("):
            expr = self.expression()
            self.consume(")", "Expect ')' after expression.")
            return Grouping(expr)

        current_token = self.peek()
        self.errList.append(
            f"[line {current_token.line}] Error at '{current_token.lexeme}': Expect expression."
        )
        raise ParserError()

    def finishCall(self, callee: Expr):
        arguments = []
        if not self.check("RIGHT_PAREN"):
            while True:
                if (len(arguments)) >= 255:
                    self.errList.append("Can't have more than 255 arguments.")
                    raise ParserError()
                arguments.append(self.expression())
                if not self.match("COMMA"):
                    break

        paren = self.consume("RIGHT_PAREN", "Expect ')' after arguments.")
        return Call(callee, paren, arguments)

    def call(self):
        expr = self.primary()
        while True:
            if self.match("LEFT_PAREN"):
                expr = self.finishCall(expr)
            else:
                break
        return expr

    def unary(self):
        if self.match("!", "-"):
            operator = self.previous().lexeme
            right = self.unary()
            return Unary(operator, right)
        return self.call()

    def term(self):
        expr = self.factor()
        while (self.match("+", "-")):
            operator = self.previous().lexeme
            right = self.factor()
            expr = self.binary(expr, right, operator)
        return expr

    def factor(self):
        expr = self.unary()
        while (self.match("/", "*")):
            operator = self.previous().lexeme
            right = self.unary()
            expr = self.binary(expr, right, operator)
        return expr

    def comparison(self):
        expr = self.term()
        while (self.match(">", "<", ">=", "<=")):
            operator = self.previous().lexeme
            right = self.term()
            expr = self.binary(expr, right, operator)
        return expr

    def equality(self):
        expr = self.comparison()
        while (self.match("==", "!=")):
            operator = self.previous().lexeme
            right = self.comparison()
            expr = self.binary(expr, right, operator)
        return expr

    def binary(self, left: Expr, right: Expr, operator: str):
        return Binary(left, operator, right)

    def _and(self):
        expr = self.equality()
        while (self.match("and")):
            operator = self.previous()
            right = self.equality()
            expr = LogicOperators(operator, expr, right)
        return expr

    def _or(self):
        expr = self._and()
        while (self.match("or")):
            operator = self.previous()
            right = self._and()
            expr = LogicOperators(operator, expr, right)
        return expr

    def assignment(self):
        leftExpr = self._or()
        if self.match("="):
            value = self.assignment()
            if isinstance(leftExpr, Literal) and leftExpr.type == "IDENTIFIER":
                # 'leftExpr.value' is now a Token object, which is what Asgin expects.
                return Asgin(leftExpr.value, value)
        return leftExpr

    def expression(self):
        return self.assignment()

    def statement(self):
        if self.match("print"):
            return self.printStatement()
        if self.match("LEFT_BRACE"):
            return self.block()
        if self.match("if"):
            return self.ifStmt()
        if self.match("while"):
            return self.whileStmt()
        if self.match("for"):
            return self.forStmt()
        if self.match("return"):
            return self.returnStmt()
        return self.expressionStatement()

    def synchronize(self):
        self.advance()
        while not self.isAtEnd():
            if self.previous().token_type == "SEMICOLON":
                return
            start_keywords = [
                "CLASS", "FUN", "VAR", "FOR", "IF", "WHILE", "PRINT", "RETURN"
            ]
            if self.peek().token_type in start_keywords:
                return
            self.advance()

    def returnStmt(self):
        keyword = self.previous()
        value = None
        if not self.check(";"):
            value = self.expression()
        self.consume(";", "Expect ';' after return value.")
        return Return(keyword, value)

    def forStmt(self):
        self.consume("(", "expected ( after for.")
        initializer = None
        if self.match(";"):
            initializer = None
        elif self.match("var"):
            initializer = self.varStatement()
        else:
            initializer = self.expressionStatement()

        condition = None
        if not self.check(";"):
            condition = self.expression()
        self.consume(";", "expected ; after loop condition.")
        increment = None
        if not self.check(")"):
            increment = self.expression()
        self.consume(")", "expected ) after for clause.")
        body = self.statement()

        if increment != None:
            body = Block([body, ExprStmt(increment)])
        if condition == None:
            condition = Literal(True, "TRUE")
        body = WhileStmt(condition, body)
        if initializer != None:
            body = Block([initializer, body])
        return body

    def whileStmt(self):
        self.consume("(", "expected ( after while.")
        expr = self.expression()
        self.consume(")", "expected ) after condition")
        stmt = self.statement()
        return WhileStmt(expr, stmt)

    def ifStmt(self):
        self.consume("(", "expected ( after if keyword.")
        expr = self.expression()
        self.consume(")", "expected ) after if condition.")
        ifBranch = self.statement()
        elseBranch = None
        if self.match("else"):
            elseBranch = self.statement()
        return IfStmt(expr, ifBranch, elseBranch)

    def varStatement(self):
        # FIX: Pass the entire Token object to VarStmt, not just the lexeme string.
        identifier_token = self.consume("IDENTIFIER", "expected a variable name")
        expr = None
        if self.match("="):
            expr = self.expression()
        self.consume(";", "expected ; after variable declaration")
        return VarStmt(expr, identifier_token)

    def function(self, kind):
        name = self.consume("IDENTIFIER", f"Except {kind} name.")
        self.consume("(", f"Except '(' after {kind} name.")
        params = []
        if not self.check(")"):
            while True:
                if len(params) >= 255:
                    self.errList.append("Can't have more then 255 parameters.")
                    raise ParserError()
                params.append(
                    self.consume("IDENTIFIER", "Except parameter name."))
                if not self.match("COMMA"):
                    break
        self.consume(")", "Except ')' after parameters.")
        self.consume("LEFT_BRACE", "Except '{' before" + kind + " body.")
        body = self.block()
        return Function(name, params, body)

    def declaration(self):
        try:
            if self.match("fun"):
                return self.function("function")
            if self.match("var"):
                return self.varStatement()
            return self.statement()
        except ParserError:
            self.synchronize()
            return None

    def block(self):
        stmts = []
        while not self.check("RIGHT_BRACE") and not self.isAtEnd():
            stmts.append(self.declaration())
        self.consume("}", "Expected } after block.")
        return Block(stmts)

    def printStatement(self):
        expr = self.expression()
        self.consume(";", "Expect ';' after value.")
        return PrintStmt(expr)

    def expressionStatement(self):
        expr = self.expression()
        self.consume(";", "Expect ';' after expression.")
        return ExprStmt(expr)

    def parse(self, parseTokenOnly=False):
        if self.tokenErrs is not None:
            return None
        if not parseTokenOnly:
            stmts = []
            while not self.isAtEnd():
                stmt = self.declaration()
                if stmt is not None:
                    stmts.append(stmt)
            return stmts
        try:
            return self.expression()
        except ParserError:
            for err in self.errList:
                print(err, file=sys.stderr)
            sys.exit(65)

    def errors(self):
        return self.errList
    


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
