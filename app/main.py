import sys

class parseTokens():
    def __init__(self,fileOut):
        self.tokenisedLst = []
        self.rawFileContent = fileOut
        self.logLst = []
        self.errorLogs = []
        self.TokenDict = {
        '(':"LEFT_PAREN ( null",
        ')':"RIGHT_PAREN ) null",
        '{':"LEFT_BRACE { null",
        '}':"RIGHT_BRACE } null",
        ',':"COMMA , null",
        '.':"DOT . null",
        '-':"MINUS - null",
        '+':"PLUS + null",
        ';':"SEMICOLON ; null",
        '/':"SLASH / null",
        '*':"STAR * null",
        "=":"EQUAL = null",
        "==":"EQUAL_EQUAL == null",
        "!":"BANG ! null",
        "!=":"BANG_EQUAL != null",
        "<":"LESS < null",
        ">":"GREATER > null",
        ">=":"GREATER_EQUAL >= null",
        "<=":"LESS_EQUAL <= null",
        "/":"SLASH / null"
    }
        self.ignorableChar = [' ','\t','\n']
        # Store token positions with line numbers
        self.tokenPositions = []
    
    def prepareLogs(self):
        for i, token in enumerate(self.tokenisedLst):
            try:
                if token in self.ignorableChar:
                    pass
                else:
                    self.logLst.append(self.TokenDict[token])
            except Exception as e:
                # Use the stored line number instead of calculating it here
                lineNo = self.tokenPositions[i]
                self.errorLogs.append(f"[line {lineNo}] Error: Unexpected character: {token}")
        self.logLst.append("EOF  null")

    def prepareTokens(self):
        operatorsLst = ['!=','==','<=','>=','//']
        i = 0
        current_line = 1
        
        while i < len(self.rawFileContent):
            # Track the current line number for each token
            if i < len(self.rawFileContent) - 1 and (self.rawFileContent[i]+self.rawFileContent[i+1] in operatorsLst):
                if self.rawFileContent[i]+self.rawFileContent[i+1] == '//':
                    # ignoring the comments 
                    i += 2
                    while i < len(self.rawFileContent) and self.rawFileContent[i] != '\n':
                        i += 1
                    if i < len(self.rawFileContent) and self.rawFileContent[i] == '\n':
                        current_line += 1
                        i += 1
                    continue
                self.tokenisedLst.append(self.rawFileContent[i]+self.rawFileContent[i+1])
                self.tokenPositions.append(current_line)
                i += 2
            else:
                # Track newlines to maintain correct line count
                if self.rawFileContent[i] == '\n':
                    current_line += 1
                
                self.tokenisedLst.append(self.rawFileContent[i])
                self.tokenPositions.append(current_line)
                i += 1

    def printLogs(self):
        for err in self.errorLogs:
            print(err,file=sys.stderr)
        
        for logs in self.logLst:
            print(logs)
        if len(self.errorLogs) > 0:
            sys.exit(65)
        else:
            sys.exit(0)

def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh tokenize <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command != "tokenize":
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)

    with open(filename) as file:
        file_contents = file.read()

    scanInstance = parseTokens(file_contents)
    scanInstance.prepareTokens()
    scanInstance.prepareLogs()
    scanInstance.printLogs()

if __name__ == "__main__":
    main()