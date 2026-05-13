#Name: Austin West
#ID: 114437350
#NetID: awwest
#I used Professor Kane's Grammar and Parser as a basis for completing this homework.

import sys
from decaf_lexer import *
from decaf_ast import *
import decaf_ast

names = {}

precedence = (('right', 'ASSIGN'),
              ('left', 'OR'),
              ('left', 'AND'),
              ('nonassoc', 'EQ', 'NOT_EQ'),
              ('nonassoc', 'LT', 'LTE', 'GT', 'GTE'),
              ('left', 'PLUS', 'MINUS'),
              ('left', 'STAR', 'F_SLASH'),
              ('right', 'UMINUS', 'UPLUS', 'NOT')
              )

def p_program(p):
    'program : class_decl_list'
    return True

def p_class_decl_list(p):
    '''class_decl_list : class_decl class_decl_list
                       | empty'''
    pass

def p_class_decl(p):
    '''class_decl : CLASS ID LEFT_CB class_body_decl_list RIGHT_CB
                  | CLASS ID EXTENDS ID LEFT_CB class_body_decl_list  RIGHT_CB'''
    if(p[2] in decaf_ast.classTable):
        print("Syntax error at token,", p[2], ", line", p.lineno(2), ", no 2 classes can have the same name")
        sys.exit()
    if(p[3] == '{'):
        classRecord = decafClass(p[2])
    else:
        if(p[4] not in decaf_ast.classTable):
            print("Syntax error at token,", p[2], ", line", p.lineno(2), ", no class with name " + p[4] + " that can be subtyped.")
            sys.exit()
        classRecord = decafClass(p[2], p[4])

    class_body_dec_list = p[6] if p[3] == "extends" else p[4]

    for i in range(0, len(class_body_dec_list)):
        class_body_dec = class_body_dec_list[i]
        if(class_body_dec['decType'] == "field_decl"):
            fieldDec = class_body_dec
            vars = fieldDec['vars']
            visibility = "private" if "public" not in fieldDec['modifier'] else "public"
            applicability = "instance" if "static" not in fieldDec['modifier'] else "static"
            containingClass = classRecord.getName()
            fieldType = fieldDec['type']
            if("user(" in fieldType):
                className = fieldType.replace("user(", "").replace(")", "")
                if(className not in classTable):
                    print("Type error at line " + str(fieldDec['high']) + ", there is no user defined type with name " + className)
                    sys.exit()

            for i in range(0, len(vars)):
                name = vars[i]
                if name in classRecord.getFieldTableDict():
                    print("Sytax error at token, " + name + ", line " + str(fieldDec['high']) + ", no 2 fields can have the same name.")
                    sys.exit()
                decafField(name, containingClass, visibility, applicability, fieldType, classRecord.getFieldTable())
        elif(class_body_dec['decType'] == "method_decl"):    
            methodRecord = class_body_dec
            visibility = "private" if "public" not in methodRecord['modifier'] else "public"
            applicability = "instance" if "static" not in methodRecord['modifier'] else "static"
            containingClass = classRecord.getName()
            methodReturnType = methodRecord['type']
            name = methodRecord['methodName']
            method = DecafMethod(name, containingClass, visibility, applicability, methodReturnType, classRecord.getMethodTable(), methodRecord, methodRecord['params'])
            pass
        elif(class_body_dec['decType'] == "constructor_decl"):
            constructorRecord = class_body_dec
            visibility = "private" if "public" not in constructorRecord['modifier'] else "public"
            params = constructorRecord["params"]
            constructor = DecafConstructor(visibility, classRecord.getConstructorTable(), params, constructorRecord, p[2])
            pass
def p_class_body_decl_list(p):
    'class_body_decl_list : class_body_decl class_body_decl_cont'
    p[0] = [p[1]] + p[2]
    pass

def p_class_body_decl_cont(p):
    '''class_body_decl_cont : class_body_decl class_body_decl_cont
                            | empty'''
    if(len(p) == 3):
        if(p[2] == None and p[1] != None):
            p[0] = [p[1]]
        elif(p[2] != None and p[1] != None):
            p[0] = [p[1]] + p[2]
        else:
            p[0] = []
    else:
        p[0] = []

    pass

def p_class_body_decl(p):
    '''class_body_decl : field_decl
                       | method_decl
                       | constructor_decl'''
    p[0] = p[1]
    pass

def p_field_decl(p):
    'field_decl : modifier var_decl'
    p[2]['modifier'] = p[1]["modifier"]
    p[2]['decType'] = "field_decl"
    p[0] = p[2]
    p[0]["low"] = p[1]["lineno"]
    pass    

def p_modifier(p):
    '''modifier : PUBLIC STATIC
                | PRIVATE STATIC
                | PUBLIC
                | PRIVATE
                | STATIC
                | empty'''
    if len(p) == 3:
        p[0] = {"modifier": p[1] + " " + p[2], "lineno": p.lineno(1)}
    elif p[1] != None:
        p[0] = {"modifier": p[1], "lineno": p.lineno(1)}
    else: #empty will be private
        p[0] = {"modifier": "private", "lineno": p.lineno(1)}
    pass    
    

def p_var_decl(p):
    'var_decl : type variables SEMI_COLON'
    p[0] = {'type': p[1][0], 'vars': p[2], 'low': p[1][1], "high": p.lineno(3)}
    pass

def p_type(p):
    '''type : TYPE_INT
            | TYPE_FLOAT
            | TYPE_BOOLEAN
            | ID
            | TYPE_ERROR
            | NULL'''
    p[1] = "user(" + p[1] + ")" if p[1] != "int" and p[1] != "float" and p[1] != "boolean" and p[1] != "error" and p[1] != "null" else p[1]
    p[0] = [p[1], p.lineno(1)]
    pass

def p_variables(p):
    'variables : variable variables_cont'
    p[0] = [p[1]] + p[2]
    pass

def p_variables_cont(p):
    '''variables_cont : COMMA variable variables_cont
                      | empty'''
    if(len(p) == 4):
        p[0] = [p[2]] + p[3]
    else:
        p[0] = []
    pass

def p_variable(p):
    'variable : ID'
    p[0] = p[1]
    pass

def p_method_decl(p):
    '''method_decl : modifier type ID LEFT_PN formals RIGHT_PN block
                   | modifier TYPE_VOID ID LEFT_PN formals RIGHT_PN block'''
    
    p[0] = {}
    p[0]['type'] = p[2] if p[2] == "void" else p[2][0]
    p[0]['low'] = p[1]["lineno"]
    p[0]["high"] = p[7]["high"]
    p[0]['modifier'] = p[1]["modifier"]
    p[0]['decType'] = "method_decl"
    p[0]['methodName'] = p[3]
    p[0]['stmt'] = p[7]
    p[0]['params'] = p[5]
    pass

def p_constructor_decl(p):
    'constructor_decl : modifier ID LEFT_PN formals RIGHT_PN block'
    p[0] = {}
    p[0]['decType'] = "constructor_decl"
    p[0]['modifier'] = p[1]["modifier"]
    p[0]['params'] = p[4]
    p[0]['low'] = p[1]["lineno"]
    p[0]["high"] = p[6]["high"]
    p[0]['stmt'] = p[6]
    pass

def p_formals(p):
    '''formals : formal_param formals_cont
               | empty'''
    if(len(p) == 2):
        p[0] = []
    else:
        p[0] = [p[1]] + p[2]
    pass

def p_formals_cont(p):
    '''formals_cont : COMMA formal_param formals_cont
                    | empty'''
    if len(p) == 2:
        p[0] = []
    else:
        p[0] = [p[2]] + p[3]
    pass

def p_formal_param(p):
    'formal_param : type variable'
    p[0] = {'type': p[1][0], 'name': p[2], 'lineno': p[1][1]}
    pass

def p_block(p):
    'block : LEFT_CB stmt_list RIGHT_CB'
    p[0] = {"stmtType": "block", "stmtList": p[2], "low": p.lineno(1), "high": p.lineno(3)}
    pass

def p_stmt_list(p):
    '''stmt_list : stmt stmt_list
                 | empty'''
    if(len(p) == 2):
        p[0] = []
    else:
        p[0] = [p[1]] + p[2]
    pass

def p_stmt(p):
    '''stmt : IF LEFT_PN expr RIGHT_PN stmt 
            | IF LEFT_PN expr RIGHT_PN stmt ELSE stmt
            | WHILE LEFT_PN expr RIGHT_PN stmt
            | FOR LEFT_PN for_cond1 SEMI_COLON for_cond2 SEMI_COLON for_cond3 RIGHT_PN stmt
            | RETURN return_val SEMI_COLON
            | stmt_expr SEMI_COLON
            | BREAK SEMI_COLON
            | CONTINUE SEMI_COLON
            | block
            | var_decl
            | SEMI_COLON'''
    if "vars" in p[1]:
        p[1]["stmtType"] = "var_decl"
        p[1]['kind'] = "local"
        p[0] = p[1]
    elif ";" in p[1]:
        p[0] = {"low": p.lineno(1), "high": p.lineno(1)}
    elif("exprType" in p[1]): #stmt_expr
        p[0] = {"stmtType": "expr_stmt", "expr": p[1], "low": p[1]["low"], "high": p[1]["high"]}
    elif("return" in p[1]):
        p[0] = p[2]
    elif(p[1] == "if"):
        if(len(p) == 6):
            p[0] = {"stmtType": "if", "condition": p[3], "then": p[5]}
            p[0]["low"] = p.lineno(1)
            p[0]["high"] = p[5]["high"]
        else: #we are in an if else
            p[0] = {"stmtType": "if-else", "condition": p[3], "then": p[5], "else": p[7]}
            p[0]["low"] = p.lineno(1)
            p[0]["high"] = p[7]["high"]
    elif(p[1] == "break"):
        p[0] = {"stmtType": "break", "low": p.lineno(1), "high": p.lineno(1)}
    elif(p[1] == "continue"):
        p[0] = {"stmtType": "continue", "low": p.lineno(1), "high": p.lineno(1)}
    elif(p[1] == "while"):
        p[0] = {"stmtType": "while", "condition": p[3], "then": p[5], "low": p.lineno(1), "high": p[5]["high"]}
    elif(p[1] == "for"):
        p[0] = {"stmtType": "for", "initalizer": p[3], "condition": p[5], "update": p[7], "then": p[9], "low": p.lineno(1), "high": p[9]["high"]}
    else: #this must be a block
        if(len(p[1]["stmtList"])) != 0:
            p[0] = p[1]
        else:
            p[0] = {"stmtType": "skip", "low": p[1]["low"], "high": p[1]["high"]}
    pass

def p_for_cond1(p):
    '''for_cond1 : stmt_expr
                 | empty'''
    p[0] = p[1]
    pass

def p_for_cond2(p):
    '''for_cond2 : expr
                 | empty'''
    p[0] = p[1]
    pass

def p_for_cond3(p):
    '''for_cond3 : stmt_expr
                 | empty'''
    p[0] = p[1]
    pass

def p_return_val(p):
    '''return_val : expr
                  | empty'''
    if(p[1] != None):
        p[0] = {'stmtType': "return", "expr": p[1]}
        p[0]["low"] = p[1]["low"]
        p[0]["high"] = p[1]["high"]
    else:
        p[0] = {'stmtType': "return", "expr": None, "low": p.lineno(1), "high": p.lineno(1)}
    pass

def p_literal(p):
    '''literal : INT_CONST
               | FLOAT_CONST
               | STRING_CONST
               | NULL
               | TRUE
               | FALSE
               | ID'''
    val = None
    type = None

    if p[1] == "null":
        type = "null"
        val = None
    elif p[1] == "true":
        type = "boolean"
        val = True
    elif p[1] == "false":
        type = "boolean"
        val = False
    else:
        val = p[1]
        if(isinstance(p[1], str) and "\"" in p[1]):
            type = "string"
        elif(isinstance(p[1], int)):
            type = "int"
        elif(isinstance(p[1], float)):
            type = "float" 
        else:
            p[0] = {'exprType': "literal", "low": p.lineno(1), "high": p.lineno(1), "type": p[1]}
            return

    p[0] = {'exprType': "const", "value": val, "low": p.lineno(1), "high": p.lineno(1), "type": type}
    pass

def p_primary(p):
    '''primary : literal
               | THIS
               | SUPER
               | LEFT_PN expr RIGHT_PN
               | NEW ID LEFT_PN arguments RIGHT_PN
               | lhs
               | method_invocation'''

    if("exprType" in p[1] and p[1]["exprType"] == "const"): #literal
        p[0] = p[1]
    elif(p[1] == "this"):
        p[0] = {'exprType': "this", "low": p.lineno(1), "high": p.lineno(1)}
    elif(p[1] == "super"):
        p[0] = p[0] = {'exprType': "super", "low": p.lineno(1), "high": p.lineno(1)}
    elif(p[1] == "("):
        p[0] = p[2]
    elif(p[1] == "new"):
        p[0] = {'exprType': "new_object", "base": p[2], "low": p.lineno(1), "high": p.lineno(5), "arguments": p[4]}
    else: #method invoke or new object or lhs
        p[0] = p[1]
    pass

def p_arguments(p):
    '''arguments : expr arguments_cont
                 | empty'''
    if(p[1] == None):
        p[0] = []
    else:
        p[0] = [p[1]] + p[2]
    pass

def p_arguments_cont(p):
    '''arguments_cont : COMMA expr arguments_cont
                      | empty'''
    if(p[1] == ","):
        p[0] = [p[2]] + p[3]
    else:
        p[0] = []
    pass

def p_lhs(p):
    'lhs : field_access'
    p[0] = p[1]
    pass

def p_field_access(p):
    '''field_access : primary DOT ID
                    | ID'''
    if(len(p) == 2):
        p[0] = {"exprType": "var", "high": p.lineno(1), "low": p.lineno(1), "name": p[1]}
    else:
        if("type" in p[1]):
            p[0] = {"exprType": "field_access", 'high': p[1]["high"], 'low': p.lineno(3), 'fieldAccessName': p[3], "baseExpr": p[1], "type": p[1]["type"]}
        else:
            p[0] = {"exprType": "field_access", 'high': p[1]["high"], 'low': p.lineno(3), 'fieldAccessName': p[3], "baseExpr": p[1]}
    pass

def p_method_invocation(p):
    'method_invocation : field_access LEFT_PN arguments RIGHT_PN'
    p[0] = {"exprType": "method_call", 'high': p.lineno(4), 'low': p[1]["low"], 'baseExpr': p[1], "arguments": p[3]}
    pass

def p_expr(p):
    '''expr : primary
            | assign'''
    p[0] = p[1]
    pass
    
#def p_expr(p):
#   '''expr : primary
#            | assign
#            | expr arith_op expr
#            | expr bool_op expr
#            | unary_op expr'''
#    pass

def p_assign(p):
    '''assign : lhs ASSIGN expr
              | lhs INCREMENT
              | INCREMENT lhs
              | lhs DECREMENT
              | DECREMENT lhs'''
    if(len(p) == 3):
        operand = p[1] if p[2] == "++" or p[2] == "--" else p[2]
        operation = "inc" if "++" in p[1] or "++" in p[2] else "dec"
        affix = "pre" if "++" in p[1] or "--" in p[1] else "post"
        low = p.lineno(2) if affix == "post" else p.lineno(1)
        p[0] = {'exprType': "auto", 'low': low, "high": low, "operation": operation, 'affix': affix, "operand": operand}
    else:
        p[0] = {'exprType': "assign", "low": p.lineno(2), "high": p.lineno(2), "lhsExpr": p[1], "rhsExpr": p[3]}
    pass

#def p_assign(p):
#    '''assign : lhs ASSIGN expr
#              | lhs PLUS PLUS
#              | PLUS PLUS lhs
#              | lhs MINUS MINUS
#              | MINUS MINUS lhs'''
#    pass

def p_add_expr(p):
    'expr : expr PLUS expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #p[0]["type"] = checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"])
    pass

def p_sub_expr(p):
    'expr : expr MINUS expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #p[0]["type"] = checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"])
    pass

def p_mult_exp(p):
    'expr : expr STAR expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #p[0]["type"] = checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"])
    pass

def p_div_expr(p):
    'expr : expr F_SLASH expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #p[0]["type"] = checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"])
    pass

def p_conj_expr(p):
    'expr : expr AND expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #p[0]["type"] = checkBooleanCompatability(lhsType, rhsType, p[0]["low"])
    pass

def p_disj_expr(p):
    'expr : expr OR expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #p[0]["type"] = checkBooleanCompatability(lhsType, rhsType, p[0]["low"])
    pass

def p_equals_expr(p):
    'expr : expr EQ expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    
    pass

def p_notequals_expr(p):
    'expr : expr NOT_EQ expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    pass

def p_lt_expr(p):
    'expr : expr LT expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"]) #this will exit if not compatible
    p[0]["type"] = "boolean"
    pass

def p_lte_expr(p):
    'expr : expr LTE expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"]) #this will exit if not compatible
    p[0]["type"] = "boolean"
    pass

def p_gt_expr(p):
    'expr : expr GT expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"]) #this will exit if not compatible
    p[0]["type"] = "boolean"
    pass

def p_gte_expr(p):
    'expr : expr GTE expr'
    p[0] = {"exprType": "binary", "operation": p[2], "low": p[1]["low"], "high": p[3]["high"], "lhsExpr": p[1], "rhsExpr": p[3]}
    # lhsType = p[0]["lhsExpr"]["type"]
    # rhsType = p[0]["rhsExpr"]["type"]
    #checkIntFloatTypeCompatability(lhsType, rhsType, p[0]["low"]) #this will exit if not compatible
    p[0]["type"] = "boolean"
    pass

def p_pos_expr(p):
    'expr : PLUS expr %prec UPLUS'
    p[0] = {}
    p[0]["low"] = p.lineno(1)
    p[0]["high"] = p[2]["high"]
    p[0]["exprType"] = "unary"
    p[0]["unaryOperation"] = "plus"
    p[0]["expr"] = p[2]
    # if(p[0]["expr"]["type"] != "int" and p[0]["expr"]["type"] != "float"):
    #     print("Type error at line " + str(p[2]["low"]) + ", unary operation type error. Expected int or float but found " + p[0]["expr"]["type"])
    #     sys.exit()
    pass

def p_minus_expr(p):
    'expr : MINUS expr %prec UMINUS'
    p[0] = {"low": p.lineno(1), "high": p[2]["high"]}
    p[0]["exprType"] = "unary"
    p[0]["unaryOperation"] = "minus"
    p[0]["expr"] = p[2]
    # if(p[0]["expr"]["type"] != "int" and p[0]["expr"]["type"] != "float"):
    #     print("Type error at line " + str(p[2]["low"]) + ", unary operation type error. Expected int or float but found " + p[0]["expr"]["type"])
    #     sys.exit()
    pass

def p_not_expr(p):
    'expr : NOT expr'
    p[0] = {}
    p[0]["exprType"] = "unary"
    p[0]["unaryOperation"] = "negate"
    p[0]["expr"] = p[2]
    p[0]["low"] = p.lineno(1)
    p[0]["high"] = p[2]["high"]
    # if(p[0]["expr"]["type"] != "boolean"):
    #     print("Type error at line " + str(p[2]["low"]) + ", unary operation type error. Expected boolean but found " + p[0]["expr"]["type"])
    #     sys.exit()
    pass

#def p_arith_op(p):
#    '''arith_op : PLUS
#                | MINUS
#                | STAR
#                | F_SLASH'''
#    pass

#def p_bool_op(p):
#    '''bool_op : AND
#               | OR
#               | EQ
#               | NOT_EQ
#               | LT
#               | GT
#               | LTE
#               | GTE'''
#    pass

#def p_unary_op(p):
#    '''unary_op : PLUS
#                | MINUS
#                | NOT'''
#    pass

def p_stmt_expr(p):
    '''stmt_expr : assign
                 | method_invocation'''
    p[0] = p[1]
    pass

def p_empty(p):
    'empty :'
    pass

def p_error(p):
    print()
    if p:
        print("Syntax error at token,", p.type, ", line", p.lineno)
    else:
        print("Syntax error at EOF")
    print()
    sys.exit()

#Given the type of the lhs expr and rhs expr, check for int/float compatability and return which type it would be. 
#Exit if error. Low is for error reporting.
def checkIntFloatTypeCompatability(lhsType, rhsType, low):
    if(lhsType == "int" and rhsType == "int"):
        return "int"
    elif((lhsType == "float" or lhsType == "int") and (rhsType == "float" or rhsType == "int")):
        return "float"
    else:
        print("Type error at line " + str(low) + ", Expected int/float and int/float but found " + lhsType + " and " + rhsType)
        sys.exit()

#Given the type of the lhs expr and rhs expr, check for boolean/boolean compatability and return boolean if compatible
#Exit if error. Low is for error reporting.
def checkBooleanCompatability(lhsType, rhsType, low):
    if(lhsType == "boolean" and rhsType == "boolean"):
        return "boolean"
    else:
        print("Type error at line " + str(low) + ", Expected boolean and boolean but found " + lhsType + " and " + rhsType)
        sys.exit()
