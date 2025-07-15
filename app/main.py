import sys

from Scanner import Scanner
from utility import Enviorment
from Evaluator import Evaluator
from Parser import Parser
from utility import ast_to_string



class Interpreter:
    def __init__(self,inputProgram):

        self.Tokenizer = Scanner(inputProgram)
        self.env = Enviorment()
        self.Evaluator = Evaluator(self.env)
        self.stateMents = None
        self.inp = inputProgram
        self.scannerResult = self.tokanize()
        self.tokens = self.scannerResult['tokens']
        self.errorsInScanning = self.scannerResult['errors']
        self.Parser = Parser(self.tokens)
    
    def tokanize(self):
        return self.Tokenizer.scan_tokens()
    
    def parseTokens(self,parseTokenOnly=False):
        return {
            'parsedTokens' : self.Parser.parse(parseTokenOnly=parseTokenOnly),
            'errors': self.Parser.errors()
        }
        
    def EvaluateParsedTokens(self):
        return self.Evaluator.get_output(self.parseTokens(parseTokenOnly=True)['parsedTokens'])
    
    def run(self):
        """Run the interpreter"""
        parsed_result = self.parseTokens()
        stmt = parsed_result['parsedTokens']
        errors = parsed_result['errors']
        
        if errors:
            for err in errors:
                print(err, file=sys.stderr)
            sys.exit(65)
        
        if stmt:
            self.Evaluator.execute(stmt)


def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh tokenize <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]
    with open(filename) as file:
        file_contents = file.read()

    if not (command in ["tokenize","parse","evaluate","run"]):
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)


    interpreter = Interpreter(list(file_contents))


    match command:
        case "parse":
            # Instead of calling parseTokens() twice, call it once:
            result = interpreter.parseTokens(parseTokenOnly=True)
            parsedExp = result['parsedTokens']
            errorsInScan = result['errors']

            if parsedExp and not errorsInScan:
                print(ast_to_string(parsedExp))
                sys.exit(0)
            else:
                for err in errorsInScan:
                    print(err,file=sys.stderr)
                sys.exit(65)
        case "tokenize":
            tokens =  interpreter.tokens
            errors=  interpreter.errorsInScanning
            for token in tokens:
                print(token)
            if errors:
                for err in errors:
                    print(err,file=sys.stderr)
                sys.exit(65)
            sys.exit(0)
        case "run":
            interpreter.run()
            sys.exit(0)
        case "evaluate":
            print(interpreter.EvaluateParsedTokens())
            sys.exit(0)


if __name__ == "__main__":
    main()