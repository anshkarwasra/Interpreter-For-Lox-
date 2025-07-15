import sys
from utility import PrintStmt,VarStmt,ExprStmt,Expr,Binary,Unary,Literal,Grouping


class Parser():
    def __init__(self,tokenList,tokenErrs=None):
        self.tokens = tokenList
        self.currentIndex = 0
        self.errList = []
        self.parserErr = False 
        self.tokenErrs = tokenErrs
    
    def peek(self):
        return self.tokens[self.currentIndex]
    
    def advance(self):
        if not self.isAtEnd():
            self.currentIndex += 1
        return self.previous()

    def match(self,*types):
        for type in types:
            if self.check(type):
                self.advance()
                return True
        return False
    
    def isAtEnd(self):
        return self.peek().token_type == 'EOF'    
        
    def previous(self,mag=1):
        return self.tokens[self.currentIndex - mag]
    
    def check(self,type):
        if self.isAtEnd():
            return False
        token = self.peek()
        # print('got the following token:-',token,'\nchecking for the following:- ',type,file=sys.stderr)
        if type in ['false', 'true', 'nil', 'print']:
            return token.lexeme == type
        
        # For operators and other tokens, check token_type
        if token.token_type == type:
            return True
        
        # Also check lexeme for operators
        if token.lexeme == type:
            return True
            
        return False
    
    def consume(self,type,message):
        if self.check(type):
            return self.advance()
        current_token = self.peek()
        self.errList.append(f"{message} Got {current_token.lexeme}")
        self.parserErr = True
        return None

    
    def primary(self):
        if self.parserErr:
            return None
            
        if self.match('nil'):
            return Literal(None,'NIL')
        if self.match('true'):
            return Literal(True,'TRUE')
        if self.match('false'):
            return Literal(False,'FALSE')
        
        if self.match('NUMBER','STRING'):
            return Literal(self.previous().literal,self.previous().token_type)
        if self.match('IDENTIFIER'):
            print('---------------sending following data to Literal---------\n\n',self.previous().literal,file=sys.stderr)
            return Literal(self.previous().literal,'IDENTIFIER')
        
        if self.match('('):
            expr = self.expression()
            self.consume(')',"Expect ')' after expression.")
            return Grouping(expr)
        
        current_token = self.peek()
        self.errList.append(f"[line {current_token.line}] Error at '{current_token.lexeme}': Expect expression.")
        self.parserErr = True
        return None
    

    
    def unary(self):
        if self.match('!','-'):
            operator = self.previous().lexeme
            right = self.unary()
            return Unary(operator,right)
        return self.primary()
    
    def term(self):
        expr = self.factor()
        while (self.match('+','-')):
            operator = self.previous().lexeme
            right = self.factor()
            expr = self.binary(expr,right,operator)
        return expr
    
    def factor(self):
        expr = self.unary()
        while (self.match('/','*')):
            operator = self.previous().lexeme
            right = self.unary()
            expr = self.binary(expr,right,operator)
        return expr
    
    def comparison(self):
        expr = self.term()
        while (self.match('>','<','>=','<=')):
            operator = self.previous().lexeme
            right = self.term()
            expr = self.binary(expr,right,operator)
        return expr

    def equality(self):
        expr = self.comparison()
        while (self.match('==','!=')):
            operator = self.previous().lexeme
            right = self.comparison()
            expr = self.binary(expr,right,operator)
        return expr
    
    def binary(self,left: Expr,right: Expr,operator: str):
        return Binary(left,operator,right)
        


    
    def expression(self):
        return self.equality()
    
    
    
    def statement(self):
        if self.match("print"):
            return self.printStatement()
        return self.expressionStatement()
    
    def varStatement(self):
        identifier = self.consume("IDENTIFIER","expected a variable name").lexeme # how do i consume the identifier? 
        expr = None 
        if self.match('='):
            expr = self.expression()
        self.consume(';','expected ; after variable declaration')
        return VarStmt(expr,identifier)
    
    def declaration(self):
        if self.match("var"):
            return self.varStatement()
        return self.statement()
    
    def printStatement(self):
        expr = self.expression()
        self.consume(';',"Expect ';' after value.")
        return PrintStmt(expr)
    

    def expressionStatement(self):
        expr = self.expression()
        self.consume(';',"Expect ';' after expression.")
        return ExprStmt(expr)
    
    
    
    def parse(self,parseTokenOnly=False):
        if self.tokenErrs is not None:
            return None
        if not parseTokenOnly:
            stmts = []
            while not self.isAtEnd():
                stmts.append(self.declaration())
            return stmts
        return self.expression()
        
    

    def errors(self):
        return self.errList