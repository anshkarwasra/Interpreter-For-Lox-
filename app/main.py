import sys

ignorableChar = [' ','\t','\n']

TokenDict = {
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

#done
def checkForEqualPair(tokenLst):
    operatorsLst = ['!=','==','<=','>=','//']
    parsedLst = []
    i = 0
    
    while i < len(tokenLst):
        if i < len(tokenLst) - 1 and (tokenLst[i]+tokenLst[i+1] in operatorsLst):
            if tokenLst[i]+tokenLst[i+1] == '//':
                break
            parsedLst.append(tokenLst[i]+tokenLst[i+1])
            i+=2
        else:
            parsedLst.append(tokenLst[i])
            i+=1
            
    return parsedLst

def scanner(fileContents):
    error = False
    for content in checkForEqualPair(list(fileContents)):
        try:
            if content in ignorableChar:
                pass
            else:
                print(content,file=sys.stderr)
                print(TokenDict[content])
        except Exception as err:
            print(err,file=sys.stderr)
            error = True
            lineNo = fileContents.count("\n",0,fileContents.find(content)) + 1
            print(f"[line {lineNo}] Error: Unexpected character: {content}",file=sys.stderr)


    print("EOF  null")
    return error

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

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)


    out = scanner(file_contents)
    if out:
        sys.exit(65)
    sys.exit(0)    

if __name__ == "__main__":
    main()
