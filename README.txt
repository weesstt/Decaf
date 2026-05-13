decaf_compiler.py : The main python program which runs both the lexer and the parser against the input file, builds the AST, and then translates the code into assembly
decaf_absmc.py: Generates the proper assembly code.
decaf_lexer.py : The lexer module of the program where the input is turned into a token stream.
decaf_parser.py : The parser module of the program where the token stream is validated against grammar rules. 
decaf_ast.py: Holds the structure for the Abstract Syntax Tree with tables. 