import sys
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

class Literal():
    def __init__(self,literal):
        self.literal = literal
    
    def __str__(self):
        return self.literal


class Expression:
    def __init__(self, literal=None, unary=None, binary=None, grouping=None):
        self.literal = literal
        self.unary = unary
        self.binary = binary
        self.grouping = grouping

    def __str__(self):
        parts = [f'{value}' for name, value in vars(self).items() if value is not None ]
        return ''.join(parts)


class Grouping():
    def __init__(self,expression):
        self.exp = expression

    def __str__(self):
        return f"(group {self.exp})"

class Parser():
    def __init__(self,tokanisedCode):
        self.tokanisedCode = tokanisedCode
        self.literal = ['NUMBER','STRING']
        self.literalLst = Stack()
        self.groupLst = Stack()
        self.unaryLst =  Stack()
        self.binaryLst = Stack()
        self.parenStack = Stack()


    def parseTokens(self):
        for token in self.tokanisedCode:
            print(token,file=sys.stderr)
            if token.token_type in ["TRUE","FALSE","NIL"]:
                self.literalLst.push(Literal(token.lexeme))
            elif token.token_type in self.literal:
                self.literalLst.push(Literal(token.literal))
            elif token.lexeme == '(' or token.lexeme == ')':
                self.parenStack.push(token.lexeme)
                isValid = self.parenStack.matchParen()
                if isValid:
                    print('found a valid parenthesis',file=sys.stderr)
                    self.groupLst.push(Grouping(self.constructExp()))

        
    def constructExp(self):
        return Expression(literal=self.literalLst.pop(),unary=self.unaryLst.pop(),binary=self.binaryLst.pop(),grouping=self.groupLst.pop())


def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh tokenize <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]
    with open(filename) as file:
        file_contents = file.read()

    if not (command in ["tokenize","parse"]):
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)


    # Create scanner and scan tokens
    scanner = Scanner(file_contents)
    tokens, errors = scanner.scan_tokens()
    
    # Print errors to stderr
    if command == "parse":
        parser = Parser(tokens)
        parser.parseTokens()
        exp = parser.constructExp()
        print(exp)
    else:
        for error in errors:
            print(error, file=sys.stderr)
    
        # Print tokens to stdout
        for token in tokens:
            print(token)
    
    # Exit with appropriate code
    if errors:
        sys.exit(65)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()