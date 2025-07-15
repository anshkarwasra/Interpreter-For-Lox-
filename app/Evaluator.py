import sys
from utility import Enviorment,PrintStmt,VarStmt,ExprStmt,Expr,Unary,Grouping,Binary,normalize_output,Literal,_NUMERIC

class Evaluator:
    def __init__(self,env: Enviorment):
        self.env = env

    def isTruthy(self,obj):
        if obj is None:
            return False
        if isinstance(obj,bool):
            return obj
        return True
        
    def execute(self, stmts):
        for stmt in stmts:
            if isinstance(stmt, PrintStmt):
                value = self.evaluateNode(stmt.expr)
                print(normalize_output(value))
            elif isinstance(stmt, ExprStmt):
                self.evaluateNode(stmt.expr)
            elif isinstance(stmt,VarStmt):
                print('the value before eval is :- ',stmt.value,file=sys.stderr)
                value = self.evaluateNode(stmt.value)
                print('the value is :- ',value,file=sys.stderr)
                self.env.define(str(stmt.identifier),value)

            
    def evaluateNode(self,node: Expr):

        if isinstance(node,Literal):
            if node.type == 'NUMBER':
                return float(node.value)
            if node.type == 'IDENTIFIER':
                print('the node is :- ',node,' and its value is :- ',node.value,file=sys.stderr)
                val = self.env.accessVar(str(node.value))
                return val
            return node.value 
        if isinstance(node,Grouping):
            return self.evaluateNode(node.expression)
        if isinstance(node,Unary): # handle cases for unary operator
            right = self.evaluateNode(node.right)
            match node.operator:
                case '-':
                    try :
                        if not _NUMERIC.match(str(right)):
                            print('Operand must be a number.',file=sys.stderr)
                            sys.exit(70)
                        return -right
                    except Exception:
                        print('Operand must be a number.',file=sys.stderr)
                        sys.exit(70)
                case '!':
                    return not self.isTruthy(right)
        if isinstance(node,Binary): 
            print('thats a binary!',file=sys.stderr)
            left = self.evaluateNode(node.left)
            right = self.evaluateNode(node.right)
            match node.operator:
                case '+':
                    try:
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left+right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '-':
                    try:
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left-right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '/':
                    try:
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left/right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '*':
                    try:
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left*right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '>':
                    try:
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left>right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '<':
                    try:
                        print('yo',file=sys.stderr)
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left<right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '>=':
                    try:
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left>=right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '<=':
                    try:
                        if isinstance(left,bool) or isinstance(right,bool):
                            print('operands must be numbers',file=sys.stderr)
                            sys.exit(70)
                        return left<=right
                    except:
                        print('operands must be numbers',file=sys.stderr)
                        sys.exit(70)
                case '==':
                    return left == right
                case '!=':
                    return left != right
                    
    def get_output(self,node: Expr):
        evalExpr = self.evaluateNode(node)
        return normalize_output(evalExpr)