import sys
from app.utils import Visitor,Environment,Clock,normalize_output,ReturnExcep,Block,Return,IfStmt,WhileStmt,PrintStmt,LoxCallable,Function,Call,LoxFunction,ExprStmt,VarStmt,LogicOperators,Expr,Literal,Grouping,Binary,Unary,Asgin
from app.scanner import Scanner
from app.parser import Parser,ast_to_string
from app.resolver import Resolver





class Interpreter(Visitor):
    def __init__(self):
        self.globals = Environment()
        self.environment = self.globals
        self.locals = {}

        self.globals.define("clock", Clock())

    def interpret(self, source_code,flag):
        scanner = Scanner(source_code)
        scan_result = scanner.scan_tokens()
        tokens, scan_errors = scan_result['tokens'], scan_result['errors']

        

        parser = Parser(tokens)
        match flag:
            case "tokenize":
                for token in tokens:
                    print(token)
                if scan_errors:
                    for err in scan_errors:
                        print(err, file=sys.stderr)
                    sys.exit(65)
                return
            case "evaluate":
                parsedExp = parser.parse(parseTokenOnly=True)
                try:
                    out = self.evaluateNode(parsedExp)
                    print(normalize_output(out))
                except Exception as e:
                    print(e,file=sys.stderr)
                    sys.exit(70)
                return 
            case "parse":
                parsedExp = parser.parse(parseTokenOnly=True)
                print(ast_to_string(parsedExp))
        if scan_errors:
            for err in scan_errors:
                print(err, file=sys.stderr)
            sys.exit(65)
        
        statements = parser.parse()
        parse_errors = parser.errors()

        if parse_errors:
            for err in parse_errors:
                print(err, file=sys.stderr)
            sys.exit(65)

        resolver = Resolver(self)
        resolver.resolve(statements)

        if resolver.had_error:
            sys.exit(65)

        try:
            for statement in statements:
                self.executeStmt(statement)
        except Exception as e:
            print(e, file=sys.stderr)
            sys.exit(70)

    def resolve(self, expr, depth):
        self.locals[expr] = depth

    def isTruthy(self, obj):
        if obj is None:
            return False
        if isinstance(obj, bool):
            return obj
        return True

    def executeReturn(self, stmt: Return):
        value = self.evaluateNode(stmt.value) if stmt.value != None else None
        raise ReturnExcep(value)

    def executeBlock(self, block: Block, environment: Environment):
        prevEnv = self.environment
        try:
            self.environment = environment
            for statement in block.declarations:
                if statement:
                    self.executeStmt(statement)
        finally:
            self.environment = prevEnv

    def executeIfStmt(self, stmt: IfStmt):
        if (self.isTruthy(self.evaluateNode(stmt.condition))):
            self.executeStmt(stmt.ifBranch)
        elif (stmt.elseBranch != None):
            self.executeStmt(stmt.elseBranch)
        return None

    def executeWhileLoop(self, stmt: WhileStmt):
        while self.isTruthy(self.evaluateNode(stmt.condition)):
            self.executeStmt(stmt.stmt)
        return None

    def executeCall(self, stmt: Call):
        callee = self.evaluateNode(stmt.callee)
        arguments = [self.evaluateNode(arg) for arg in stmt.arguments]
        if not isinstance(callee, LoxCallable):
            raise NameError("can only call functions and classes")

        func = callee
        if (len(arguments) != func.arity()):
            raise RuntimeError(
                f"Expected {func.arity()} arguments but got {len(arguments)}")
        return func.call(self, arguments)

    def executeDeclaration(self, stmt: Function):
        # FIX: Use corrected 'environment'
        loxCallableFunc = LoxFunction(stmt, self.environment)
        self.environment.define(stmt.name.lexeme, loxCallableFunc)
        return None

    def executeStmt(self, stmt):
        # Using a visitor pattern for statements
        method_name = f"visit_{type(stmt).__name__.lower()}"
        visitor = getattr(self, method_name)
        return visitor(stmt)

    def visit_printstmt(self, stmt: PrintStmt):
        value = self.evaluateNode(stmt.expr)
        print(normalize_output(value))

    def visit_exprstmt(self, stmt: ExprStmt):
        self.evaluateNode(stmt.expr)

    def visit_varstmt(self, stmt: VarStmt):
        value = None
        if stmt.value is not None:
            value = self.evaluateNode(stmt.value)
        self.environment.define(str(stmt.identifier.lexeme), value)

    def visit_block(self, stmt: Block):
        self.executeBlock(stmt, Environment(parent=self.environment))

    def visit_ifstmt(self, stmt: IfStmt):
        self.executeIfStmt(stmt)

    def visit_whilestmt(self, stmt: WhileStmt):
        self.executeWhileLoop(stmt)

    def visit_function(self, stmt: Function):
        self.executeDeclaration(stmt)

    def visit_return(self, stmt: Return):
        self.executeReturn(stmt)

    def executeLogicalExpr(self, node: LogicOperators):
        left = self.evaluateNode(node.leftExpr)
        if (node.operator.lexeme == "or"):
            if self.isTruthy(left):
                return left
        else:
            if not self.isTruthy(left):
                return left
        return self.evaluateNode(node.rightExpr)

    def evaluateNode(self, node: Expr):
        # Using a visitor pattern for expressions
        method_name = f"eval_{type(node).__name__.lower()}"
        visitor = getattr(self, method_name)
        return visitor(node)
    
    def eval_literal(self, node: Literal):
        if node.type == "NUMBER":
            return float(node.value)
        if node.type == "IDENTIFIER":
            distance = self.locals.get(node)
            name_token = node.value  # The value is the Token
            if distance is not None:
                # Variable is local, access it via the correct environment ancestor.
                return self.environment.accessVarAt(distance, name_token.lexeme)
            else:
                # Variable is global.
                return self.globals.accessVar(name_token)
        return node.value
    
    def eval_grouping(self, node: Grouping):
        return self.evaluateNode(node.expression)
    
    def eval_unary(self, node: Unary):
        right = self.evaluateNode(node.right)
        op_type = node.operator
        if op_type == "-":
            if not isinstance(right, (int, float)):
                raise RuntimeError("Operand must be a number.")
            elif isinstance(right,bool):
                raise RuntimeError("Operand must be a number.")
            return -float(right)
        if op_type == "!":
            return not self.isTruthy(right)
        return None

    def eval_binary(self, node: Binary):
        left = self.evaluateNode(node.left)
        right = self.evaluateNode(node.right)
        op_type = node.operator

        # FIX: Re-introduced string concatenation and number addition logic for '+'
        if op_type == '+':
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                return float(left) + float(right)
            if isinstance(left,bool) or isinstance(right,bool):
                raise RuntimeError("Operands for '+' must be two numbers or two strings.")
                
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            raise RuntimeError("Operands for '+' must be two numbers or two strings.")

        # Check for numeric operands for other math operators
        if op_type in ('-', '*', '/', '>', '>=', '<', '<='):
            if not isinstance(left, (int, float)) or not isinstance(right, (int, float)):
                raise RuntimeError(f"Operands for '{op_type}' must be numbers.")
            if isinstance(left,bool) or isinstance(right,bool):
                raise RuntimeError(f"Operands for '{op_type}' must be numbers.")
        
        if op_type == '-': return float(left) - float(right)
        if op_type == '*': return float(left) * float(right)
        if op_type == '/': 
            if float(right) == 0.0: raise RuntimeError("Division by zero.")
            return float(left) / float(right)
        
        if op_type == '>': return left > right
        if op_type == '>=': return left >= right
        if op_type == '<': return left < right
        if op_type == '<=': return left <= right

        if op_type == '==': return left == right
        if op_type == '!=': return left != right

        return None # Should be unreachable
        
    def eval_asgin(self, node: Asgin):
        value = self.evaluateNode(node.value)
        distance = self.locals.get(node)
        if distance is not None:
            self.environment.assignAt(distance, node.name, value)
        else:
            self.globals.assign(node.name, value)
        return value
    
    def eval_logicoperators(self, node: LogicOperators):
        return self.executeLogicalExpr(node)

    def eval_call(self, node: Call):
        return self.executeCall(node)


def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh run <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]
    with open(filename) as file:
        file_contents = file.read()

    if command not in ["run","tokenize","evaluate","parse"]:
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)


    interpreter = Interpreter()
    interpreter.interpret(list(file_contents),command)

