import sys

# from LinkedList import convertTolinkedList

import sys
# class linkedList():
#     def __init__(self,head):
#         self.List = []
#         self.head = head
#         self.currentPtr = 0 # head node 

#     def addNode(self,value):
#         '''
#             adds a node to the linked list 
#         '''    
#         self.List.append(value)
#         self.currentPtr+=1 # increament the current pointer by one 
#     def getCurrentValue(self):
#         return self.List[self.currentPtr]
    
#     def removeNode(self):
#         '''
#             removes the current node
#         '''
#         self.List.pop()
#         self.currentPtr -= 1
    
#     def traverseBack(self):
#         '''
#             traverses current pointer backward in the linked list 
#         '''
#         if (self.List[self.currentPtr] == self.head):
#             print('currently at head node cant traverse backwards',file=sys.stderr)
#             return False
#         self.currentPtr -= 1
#         return True
    
#     def traverseForward(self):
#         if (self.List[self.currentPtr+1]):
#             self.currentPtr +=1
#             return True
#         print('cant traverse further(at the end of list) ')
#         return False


# def convertTolinkedList(lst):
#     lnkedLst = linkedList(lst[0])
#     linkedList.List = lst
#     return lnkedLst

    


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

class Token():
    def __init__(self, token_type, lexeme, literal, line):
        self.token_type = token_type
        self.lexeme = lexeme
        self.literal = literal
        self.line = line
    
    def __str__(self):
        return f"{self.token_type} {self.lexeme} {self.literal}"




class Scanner():
    def __init__(self, source):
        self.source = source
        self.tokens = []
        self.error_logs = []
        self.current_line = 1
        
        # Define token types
        self.token_types = {
            '(': "LEFT_PAREN",
            ')': "RIGHT_PAREN",
            '{': "LEFT_BRACE",
            '}': "RIGHT_BRACE",
            ',': "COMMA",
            '.': "DOT",
            '-': "MINUS",
            '+': "PLUS",
            ';': "SEMICOLON",
            '/': "SLASH",
            '*': "STAR",
            '=': "EQUAL",
            '==': "EQUAL_EQUAL",
            '!': "BANG",
            '!=': "BANG_EQUAL",
            '<': "LESS",
            '>': "GREATER",
            '>=': "GREATER_EQUAL",
            '<=': "LESS_EQUAL"
        }
        self.reservedKeywords = ['and','class','else','false','for','fun','if','nil','or','print','return','super','this','true','var','while']
        self.ignorable_chars = [' ', '\t', '\n']
        self.operators_list = ['!=', '==', '<=', '>=', '//']
    
    @staticmethod
    def isDigit(char):
        return char >= '0' and char <= '9'
    
    

    def scan_tokens(self):
        """Scan the source and produce tokens"""
        i = 0
        
        while i < len(self.source):
            # Check for two-character operators
            if i < len(self.source) - 1 and (self.source[i] + self.source[i+1] in self.operators_list):
                if self.source[i] + self.source[i+1] == '//':
                    # Skip comments
                    i += 2
                    while i < len(self.source) and self.source[i] != '\n':
                        i += 1
                    if i < len(self.source) and self.source[i] == '\n':
                        self.current_line += 1
                        i += 1
                    continue
                
                # Handle two-character tokens
                self.add_token(self.source[i] + self.source[i+1])
                i += 2
            else:
                # Handle single character tokens 
                if self.isDigit(self.source[i]):
                    num = ''
                    while i < len(self.source) and  self.isDigit(self.source[i]):
                        num += self.source[i]
                        i +=1
                    if i < len(self.source) - 1 and (self.source[i] == '.' and self.isDigit(self.source[i+1])):
                        num += '.'
                        i+=1
                        while i < len(self.source) and  self.isDigit(self.source[i]):
                            num += self.source[i]
                            i +=1
                    if i < len(self.source) and self.source[i] == '\n':
                        self.current_line +=1
                        i +=1
                    self.add_token(num)
                

                elif self.source[i] == '"':
                    strLetral = f'{self.source[i]}'
                    i+=1
                    while i < len(self.source) and self.source[i] != '"':
                        strLetral += self.source[i]
                        i+=1
                    try:
                        strLetral += self.source[i]
                        if i < len(self.source) and self.source[i] == '\n':
                            self.current_line +=1
                        self.add_token(strLetral)
                        i+=1
                    except Exception as err:
                        self.error_logs.append(f"[line {self.current_line}] Error: Unterminated string.")
                    
                elif self.source[i].lower() in 'abcdefghijklmnopqrstuvwxyz_':
                    identifier = ''
                    while i < len(self.source) and (self.source[i].isalnum() or self.source[i] == '_'):
                        identifier += self.source[i]
                        i +=1
                    self.add_token(identifier)

                else:
                    if self.source[i] == '\n':
                        self.current_line += 1
                    self.add_token(self.source[i])
                    i += 1
        
        # Add EOF token
        self.tokens.append(Token("EOF", "", "null", self.current_line))
        
        return self.tokens, self.error_logs
    
    def add_token(self, lexeme):
        """Add a token to the tokens list or add an error if token is not recognized"""
        if lexeme in self.ignorable_chars:
            return

        if lexeme in self.reservedKeywords:
            self.tokens.append(Token(f'{lexeme.upper()}',lexeme,"null",self.current_line))
            return
        if self.isDigit(lexeme[0]):
            if '.' in lexeme:
                self.tokens.append(Token("NUMBER",lexeme,f"{handleTrailingZeros(lexeme)}",self.current_line))
            else:
                self.tokens.append(Token("NUMBER",lexeme,f"{lexeme}.0",self.current_line))
            return

        if lexeme[0] == '"':
            if lexeme[0] == lexeme[len(lexeme)-1]:
                token_type = "STRING"
                self.tokens.append(Token(token_type,lexeme,f"{lexeme[1:len(lexeme)-1]}",self.current_line))  
            else:   
                self.error_logs.append(f"[line {self.current_line}] Error: Unterminated string")
            return 

        if lexeme in self.token_types:
            token_type = self.token_types[lexeme]
            self.tokens.append(Token(token_type, lexeme, "null", self.current_line))
        else:
            if lexeme[0] in 'ABCDEFGHIJKLNMOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_':
                self.tokens.append(Token("IDENTIFIER",lexeme,"null",self.current_line))
            else:


                self.error_logs.append(f"[line {self.current_line}] Error: Unexpected character: {lexeme}")



# implementing AST for Parsing 
class Expr: # base super class for all Expressions
    pass

class Literal(Expr):
    def __init__(self,value):
        self.value = value
    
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

def normalize_output(value):
    if isinstance(value, bool):
        return str(value).lower()   # 'true' or 'false'
    if value is None:
        return 'nil'
    return str(value)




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
        if token.token_type == type:
            return True
        if token.lexeme  == type:
            return True
        return False
    
    def consume(self,type,message):
        if self.check(type):
            return self.advance()
        self.errList.append(f"{message} Got {self.peek().lexeme}")
        self.parserErr = True

    
    def primary(self):
        if self.parserErr:
            return
        if self.match('nil'):
            return Literal(None)
        if self.match('true'):
            return Literal(True)
        if self.match('false'):
            return Literal(False)
        
        if self.match('NUMBER','STRING'):
            return Literal(self.previous().literal)
        
        if self.match('('):
            expr = self.expression()
            self.consume(')',"Except ')' after expression")
            return Grouping(expr)
        
        self.errList.append(f"[line {self.peek().line}] Error at '{self.peek().lexeme}': Expect expression.")
        self.parserErr = True
    

    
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
    
    def parse(self):
        if self.tokenErrs is not None:
            return
        return self.expression()
        
    

    def errors(self):
        return self.errList

# A Visitor Pattern Printer for AST
def ast_to_string(node: Expr) -> str:
    if isinstance(node,Literal):
        return normalize_output(node.value)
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

class Evaluator:
    def __init__(self):
        pass

    def isTruthy(self,obj):
        if obj is None or obj == 'nil':
            return False
        if obj == 'true':
            return True
        if obj == 'false':
            return False
        return True
    def evaluateNode(self,node: Expr):
        print("got the following shit :- ",node,file=sys.stderr)
        if isinstance(node,Literal):
            print(type(node.value),file=sys.stderr)
            if isinstance(node.value,bool):
                return str(node.value).lower()
            if node.value is None:
                return "nil"
            try:
                if float(node.value):
                    return format_number(float(node.value))
            except:
                pass
            return node.value   
        if isinstance(node,Grouping):
            return self.evaluateNode(node.expression)
        if isinstance(node,Unary): # handle cases for unary operator
            right = self.evaluateNode(node.right)
            match node.operator:
                case '-':
                    return '-'+right
                case '!':
                    return not self.isTruthy(right)
        if isinstance(node,Binary):
            left = self.evaluateNode(node.left)
            right = self.evaluateNode(node.right)
            match node.operator:
                case '+':
                    return left + right
                case '-':
                    return left - right
                case '/':
                    return left/right
                case '*':
                    return left*right
    def get_output(self,node: Expr):
        evalExpr = self.evaluateNode(node)
        return normalize_output(evalExpr)
# why always a change

def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh tokenize <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]
    with open(filename) as file:
        file_contents = file.read()

    if not (command in ["tokenize","parse","evaluate"]):
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)


    scanner = Scanner(file_contents)
    tokens, errors = scanner.scan_tokens()
    # done some shit 
    parser = Parser(tokens)
    parsedExp = parser.parse()
    evaluator = Evaluator()
    errorsInScan = parser.errors()

    match command:
        case "parse":
            if parsedExp and not parser.parserErr:
                print(ast_to_string(parsedExp))
                sys.exit(0)
            else:
                for err in errorsInScan:
                    print(err,file=sys.stderr)
                sys.exit(65)
        case "tokenize":
            for token in tokens:
                print(token)
            if errors:
                for err in errors:
                    print(err,file=sys.stderr)
                sys.exit(65)
            sys.exit(0)

        case "evaluate":
            print('the parsedExp is :- ',parsedExp,file=sys.stderr)
            print(evaluator.get_output(parsedExp))
            sys.exit(0)

   
        

   

if __name__ == "__main__":
    main()