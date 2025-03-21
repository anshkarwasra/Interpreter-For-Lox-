import sys


def main():
    bracTokenDict = {
        '(':"LEFT_PAREN ( null",
        ')':"RIGHT_PAREN ) null",
        '{':"LEFT_BRACE { null",
        '}':"RIGHT_BRACE } null",
    }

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


    for content in file_contents:
        try:
            print(bracTokenDict[content])
        except Exception as e:
            print('not a bracket')
    print("EOF  null")

if __name__ == "__main__":
    main()
