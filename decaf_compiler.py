#Name: Austin West
#ID: 114437350
#NetID: awwest
#I used Professor Kane's Grammar and Parser as a basis for completing this homework.

import sys
import ply.lex as lex
import ply.yacc as yacc
import decaf_ast as ast
import decaf_absmc as absmc


fieldTableIndex = 0
methodTableIndex = 0
constructorTableIndex = 0

def just_scan():
    fn = sys.argv[1] if len(sys.argv) > 1 else ""
    if fn == "":
        print("Missing file name for source program.")
        print("USAGE: python3 decaf_checker.py <decaf_source_file_name>")
        sys.exit()
    import decaf_lexer
    lexer = lex.lex(module = decaf_lexer, debug = 1)

    fh = open(fn, 'r')
    source = fh.read()
    lexer.input(source)
    next_token = lexer.token()
    while next_token != None:
        print(next_token)
        next_token = lexer.token()
# end def just_scan()


def main():
    fn = sys.argv[1] if len(sys.argv) > 1 else ""
    if fn == "":
        print("Missing file name for source program.")
        print("USAGE: python3 decaf_checker.py <decaf_source_file_name>")
        sys.exit()
    import decaf_lexer
    import decaf_parser
    lexer = lex.lex(module = decaf_lexer, debug = 0)
    parser = yacc.yacc(module = decaf_parser, debug = 0)

    #INIT AST
    inClass = ast.decafClass("In")
    ast.classTable["In"] = inClass
    ast.DecafMethod("scan_int", "In", "public", "static", "int", inClass.getMethodTable(), {"stmt": {"stmtType": "skip", "low": "-1", "high": "-1"}}, [])
    ast.DecafMethod("scan_float", "In", "public", "static", "float", inClass.getMethodTable(), {"stmt": {"stmtType": "skip", "low": "-1", "high": "-1"}}, [])

    outClass = ast.decafClass("Out")
    ast.classTable["Out"] = outClass
    ast.DecafMethod("print", "Out", "public", "static", None, outClass.getMethodTable(), {"stmt": {"stmtType": "skip", "low": "-1", "high": "-1"}}, [{'type': "int", 'name': "i", 'lineno': "-1"}])
    ast.DecafMethod("print", "Out", "public", "static", None, outClass.getMethodTable(), {"stmt": {"stmtType": "skip", "low": "-1", "high": "-1"}}, [{'type': "float", 'name': "f", 'lineno': "-1"}])
    ast.DecafMethod("print", "Out", "public", "static", None, outClass.getMethodTable(), {"stmt": {"stmtType": "skip", "low": "-1", "high": "-1"}}, [{'type': "boolean", 'name': "b", 'lineno': "-1"}])
    ast.DecafMethod("print", "Out", "public", "static", None, outClass.getMethodTable(), {"stmt": {"stmtType": "skip", "low": "-1", "high": "-1"}}, [{'type': "string", 'name': "s", 'lineno': "-1"}])

    fh = open(fn, 'r')
    source = fh.read()
    fh.close()
    result = parser.parse(source, lexer = lexer, debug = 0)
    #print(result)
    # Parsing Successful
    #print()
    print("YES")
    with open(fn[0:fn.index(".")] + ".ami", 'a') as f:
        for classKey in ast.classTable:
            classRec = ast.classTable[classKey]
            for methodID in classRec.getMethodTableDict():
                methodRec = classRec.getMethodTableDict()[methodID]
                absmc.generateMethodCode(methodRec, f)
    

if __name__ == "__main__":
    just_scan()
    main()
