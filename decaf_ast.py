#Name: Austin West
#ID: 114437350
#NetID: awwest

import decaf_compiler as main
import sys
from copy import deepcopy

classTable = {}

#this will be type1 is a subtype of type2
def isSubType(type1, type2):
    type1 = type1.replace("user(", "").replace(")", "")
    type2 = type2.replace("user(", "").replace(")", "")

    if(type1 == type2): return True
    if(type1 == "int" and type2 == "float"):
        return True
    
    if(type2 in classTable and type1 == "null"):
        return True

    if(type1 in classTable and type2 in classTable):
        while type1 != type2:
            class1Record = classTable[type1]
            if(class1Record.getSuperName() == ""): #there is no super class
                return False
            else:
                type1 = class1Record.getSuperName()
        return True
    
def resolveInstanceFieldName(expr, containingClass):
    fieldName = expr.getFieldAccessName()
    className = expr.getBase().getDataType()
    while className != "":
        className = className.replace("user(", "").replace(")", "")
        classRec = classTable[className]
        if(fieldName in classRec.getFieldTableDict()):
            field = classRec.getFieldTableDict()[fieldName]
            if(field.getApplicability() == "static"): 
                className = classRec.getSuperName()
            else:
                if(field.getVisibility() == "private"):
                    if(className != containingClass):
                        className = classRec.getSuperName()
                    else:
                        expr.setID(field.getID())
                        expr.setDataType(field.getType())
                        break
                else:
                    expr.setID(field.getID())
                    expr.setDataType(field.getType())
                    break
        else:
            className = classRec.getSuperName()

def resolveStaticFieldName(expr, containingClass):
    fieldName = expr.getFieldAccessName()
    className = expr.getBase().getDataType()
    while className != "":
        className = className.replace("class-literal(", "").replace(")", "")
        classRec = classTable[className]
        if(fieldName in classRec.getFieldTableDict()):
            field = classRec.getFieldTableDict()[fieldName]
            if(field.getApplicability() == "instance"): 
                className = classRec.getSuperName()
            else:
                if(field.getVisibility() == "public"):
                    expr.setID(field.getID())
                    expr.setDataType(field.getType())
                    break
                else:
                    className = classRec.getSuperName()
        else:
            className = classRec.getSuperName()
    
def isElementary(type):
    return type == "null" or type == "float" or type == "error" or type == "void" or type == "int" or type == "boolean"

class FieldTable:
    
    def __init__(self):
        self.fieldTable = {}

    def __str__(self):
        rtn = ""
        for fieldName in self.fieldTable:
            field = self.fieldTable[fieldName]
            rtn += "FIELD: " + str(field.getID()) + ", " + fieldName + ", " + field.getContainingClass() 
            rtn += ", " + field.getVisibility() + ", " 
            rtn += field.getApplicability() + "" 
            rtn += "" if field.getType() == None else ", " + field.getType()
            rtn += "\n"
        return rtn

    def getFieldDict(self):
        return self.fieldTable
    
class ConstructorTable:
    
    def __init__(self):
        self.constrTable = {}

    def __str__(self):
        rtn = ""
        for index in self.constrTable:
            constr = self.constrTable[index]
            rtn += str(constr)
        return rtn
    
    def getDict(self):
        return self.constrTable
    
class MethodTable:
    
    def __init__(self):
        self.methodTable = {}

    def __str__(self):
        rtn = ""
        for methodID in self.methodTable:
            methodRecord = self.methodTable[methodID]
            rtn += str(methodRecord)
        return rtn

    def getMethodDict(self):
        return self.methodTable
    
class VariableTable:

    def __init__(self):
        self.varTable = {}
        self.index = 0

    def __str__(self):
        rtn = ""
        for var in self.varTable:
            rtn += str(self.varTable[var]) + "\n"  
        return rtn[:-1]

    def getVariableDict(self):
        return self.varTable


class decafClass:

    def __init__(self, name, superName = "", classConstructors = {}, methods = {}):
        self.name = name
        self.superName = superName
        if(len(superName) != 0):
            self.superClass = classTable[self.superName]
        self.classConstructors = classConstructors
        self.methods = methods
        self.fieldTable = FieldTable()
        self.methodTable = MethodTable()
        self.constructorTable = ConstructorTable()
        classTable[name] = self

    def __str__(self):
        return f"Class name: {self.name}\nSuper class name: {self.superName}\nFields: \n" + str(self.fieldTable)[:-1] + "\nConstructors: \n" + str(self.constructorTable)[:-1] + "\nMethods: \n" + str(self.methodTable)[:-1] 

    def addClassConstructors(self, constructorName):
        self.classConstructors.append(constructorName)

    def getConstructorTable(self):
        return self.constructorTable
    
    def getConstructorTableDict(self):
        return self.constructorTable.getDict()

    def getSuperName(self):
        return self.superName

    def getSuperRecord(self):
        return self.superClass

    def addMethod(self, methodName):
        self.methods.append(methodName)

    def getName(self):
        return self.name
    
    def getFieldTable(self):
        return self.fieldTable
    
    def getFieldTableDict(self):
        return self.fieldTable.getFieldDict()
    
    def getMethodTable(self):
        return self.methodTable
    
    def getMethodTableDict(self):
        return self.methodTable.getMethodDict()

class decafField: 

    def __init__(self, name, containingClass, visibility, applicability, type, fieldTable):
        self.name = name
        self.id = main.fieldTableIndex
        main.fieldTableIndex += 1
        self.containingClass = containingClass
        self.visibility = visibility
        self.applicability = applicability
        self.type = type
        fieldTable.getFieldDict()[name] = self

    def getName(self):
        return self.name
    
    def getContainingClass(self):
        return self.containingClass

    def getVisibility(self):
        return self.visibility
    
    def getApplicability(self):
        return self.applicability
    
    def getType(self):
        return self.type

    def getID(self):
        return self.id

class DecafConstructor():

    def __init__(self, visibility, constrTable, paramsList, constructorRecord, containingClass):
        self.visibility = visibility
        self.constrTable = constrTable
        self.paramsList = paramsList
        self.id = main.constructorTableIndex
        main.constructorTableIndex += 1
        self.constrTable.getDict()[self.id] = self
        self.variableTable = VariableTable()
        self.paramIDs = []
        self.containingClass = containingClass

        scope = DecafScope([], [])
        for param in paramsList: 
            if(DecafVariable.isInInnerScope(param["name"], self.variableTable, scope)):
                print("Syntax error at token, " + param['name'] + " , line " + str(param['lineno']) + ", no 2 formal parameters in a method can have the same name!")
                sys.exit()
            var = DecafVariable(param['name'], "formal", param['type'], self.variableTable)
            self.paramIDs.append(var.getID())
            scope.getInnerScope().append(var.getID())
        constructorRecord["stmt"]["doNotCombineScope"] = True

        self.statement = DecafStatement.getInstance(constructorRecord["stmt"]["stmtType"], constructorRecord["stmt"], self.variableTable, scope, containingClass)

    def getVisibility(self):
        return self.visibility
    
    def getParamIDs(self):
        return self.paramIDs
    
    def getParamsList(self):
        return self.paramsList
    
    def getID(self):
        return self.id
    
    def getVariableTable(self):
        return self.variableTable
    
    def getStatement(self):
        return self.statement
    
    def __str__(self):
        rtn = ""
        rtn += "CONSTRUCTOR: " + str(self.getID()) + ", " + self.getVisibility() + "\n"
        rtn += "Constructor Parameters: " + str(self.paramIDs).replace("[", "").replace("]", "") + "\n"
        rtn += "Variable Table: \n" 
        rtn += str(self.getVariableTable()) + "\n"
        rtn += "Constructor Body: \n"
        rtn += str(self.statement)
        return rtn
    
class DecafMethod:

        def __init__(self, name, containingClass, visibility, applicability, returnType, methodTable, methodRecord, paramsList):
            self.name = name
            self.id = main.methodTableIndex
            main.methodTableIndex += 1
            self.containingClass = containingClass
            self.visibility = visibility
            self.applicability = applicability
            self.returnType = returnType
            self.variableTable = VariableTable()
            methodTable.getMethodDict()[self.id] = self
            self.paramIDs = []
            self.paramsList = paramsList

            scope = DecafScope([], [])
            for param in paramsList: 
                if(DecafVariable.isInInnerScope(param["name"], self.variableTable, scope)):
                    print("Syntax error at token, " + param['name'] +" , line " + str(param['lineno']) + ", no 2 formal parameters in a method can have the same name!")
                    sys.exit()
                var = DecafVariable(param['name'], "formal", param['type'], self.variableTable)
                self.paramIDs.append(var.getID())
                scope.getInnerScope().append(var.getID())
            methodRecord["stmt"]["doNotCombineScope"] = True
            self.statement = DecafStatement.getInstance(methodRecord["stmt"]["stmtType"], methodRecord["stmt"], self.variableTable, scope, containingClass)
            if(self.statement.getType() == "block"):
                stack = [self.statement]
                while(len(stack) != 0):
                    block = stack.pop()
                    for stmt in block.getStmtList():
                        if(stmt.getType() == "return" and stmt.getExpression().getDataType() != returnType):
                            print("Type error at line " + str(stmt.getExpression().getLowLineRange()) + ", method return type mismatch, expected " + returnType + " but found " + stmt.getExpression().getDataType())
                            sys.exit()
                        elif stmt.getType() == "block":
                            stack.append(stmt)
                        elif stmt.getType() == "while" or stmt.getType() == "for" or stmt.getType() == "if":
                            stack.append(stmt.getThen())
                        elif(stmt.getType() == "if-else"):
                            stack.append(stmt.getThen())
                            stack.append(stmt.getElseStmt())
            else:
                if(self.statement.getType() == "return" and self.statement.getExpression().getDataType() != returnType):
                    print("Type error at line " + str(self.statement.getExpression().getLowLineRange()) + ", method return type mismatch, expected " + returnType + " but found " + self.statement.getExpression().getDataType())
                    sys.exit()

        def getName(self):
            return self.name
        
        def getContainingClass(self):
            return self.containingClass

        def getVisibility(self):
            return self.visibility
        
        def getApplicability(self):
            return self.applicability
        
        def getReturnType(self):
            return self.returnType

        def getID(self):
            return self.id
        
        def getVariableTable(self):
            return self.variableTable
        
        def getParamIDs(self):
            return self.paramIDs
        
        def getStatement(self):
            return self.statement
        
        def __str__(self):
            rtn = ""
            rtn += "Method: " + str(self.getID()) + ", " + self.getName() + ", " + self.getContainingClass() 
            rtn += ", " + self.getVisibility() + ", " 
            rtn += self.getApplicability() + "" 
            rtn += "\n" if self.getReturnType() == None else ", " + self.getReturnType() + "\n"
            rtn += "Method Parameters: " + str(self.paramIDs).replace("[", "").replace("]", "") + "\n"
            rtn += "Variable Table: \n" 
            rtn += str(self.getVariableTable()) + "\n"
            rtn += "Method Body: \n"
            rtn += str(self.statement)
            return rtn
        
def checkParams(methodParamIDs, suppliedParams, variableTable):
    varDict = variableTable.getVariableDict()
    index = 0
    if(len(methodParamIDs) != len(suppliedParams)):
        return False
    for id in methodParamIDs:
        expected = varDict[id].getType()
        suppliedType = suppliedParams[index].getDataType()
        if(isSubType(suppliedType, expected)):
            index += 1
            continue
        else:
            return False

    return True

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
        
class DecafExpression:

    def __init__(self, exprType, lowLineRange, highLineRange, scope, containingClass):
        self.type = exprType #internally type will refer to exprType, dataType will refer to the actual type
        self.low = lowLineRange
        self.high = highLineRange
        self.lhs = None
        self.rhs = None
        self.affix = None
        self.operand = None
        self.operation = None
        self.base = None
        self.fieldAccessName = None
        self.operation = None
        self.id = None
        self.expression = None
        self.constVal = None
        self.arguments = None
        self.name = None
        self.scope = scope
        self.dataType = None
        self.containingClass = containingClass

    @staticmethod #variable dic
    def getInstance(dict, variableTable, scope, containingClass): #Given a dict representing a expression, get back an instance of this class. methodrecord is an instance of decafmethod
        if(dict == None or "exprType" not in dict): return None
        if(dict["exprType"] == 'field_access'):
            expr = DecafExpression("field_access", dict['low'], dict['high'], scope, containingClass)
            expr.setBase(DecafExpression.getInstance(dict["baseExpr"], variableTable, scope, containingClass))
            expr.setFieldAccessName(dict["fieldAccessName"])
            if((expr.getBase().getType() != "var" and (expr.getBase().getType() == "field_access" and expr.getBase().getBase().getType() != "this")) or expr.getBase().getType() == "classref"):
                resolveStaticFieldName(expr, containingClass)
            else:
                resolveInstanceFieldName(expr, containingClass)
            return expr
        elif(dict["exprType"] == "expr_stmt"):
            expr = DecafExpression("expr_stmt", dict['low'], dict['high'], scope, containingClass)
            stmt_expr = DecafExpression.getInstance(dict['expr'], variableTable, scope, containingClass)
            expr.setExpression(stmt_expr)
            if(expr.getExpression().getType() == "field_access"):
                if(expr.getExpression().getID() == None):
                    print("Syntax or type error at line " + str(dict["low"]) + ", field with name " + expr.getFieldAccessName() + " cannot be accessed or doesn't exist in type " + expr.getBase().getDataType())
                    sys.exit()
            return expr
        elif(dict['exprType'] == "auto"):
            expr = DecafExpression("auto", dict['low'], dict['high'], scope, containingClass)
            expr.setOperation(dict['operation'])
            expr.setOperand(DecafExpression.getInstance(dict['operand'], variableTable, scope, containingClass))
            if(expr.getOperand().getDataType() != "int" and expr.getOperand().getDataType() != "float"):
                print("Auto type error at line " + str(expr.getLowLineRange()) + ", expected int or float but found " + expr.getOperand().getDataType() + ".")
                exit()
            expr.setAffix(dict['affix'])
            return expr
        elif(dict['exprType'] == "var"):
            if(DecafVariable.isInScope(dict["name"], variableTable, scope)):
                expr = DecafExpression("var", dict['low'], dict['high'], scope, containingClass)
                expr.setID(DecafVariable.getIDScoped(dict["name"], scope, variableTable))
                expr.setDataType(variableTable.getVariableDict()[expr.getID()].getType())
            # elif(dict["name"] in classTable):
            #     expr = DecafExpression("classref", dict['low'], dict['high'], scope, containingClass)
            #     expr.setName(dict["name"])
            else:
                print("Syntax error at token " + dict["name"] + ", line " + str(dict["low"]) + ", variable/class reference not declared within scope.")
                sys.exit()
            return expr

        elif(dict["exprType"] == "this"):
            expr = DecafExpression("this", dict['low'], dict['high'], scope, containingClass)
            expr.setDataType("user(" + containingClass + ")")
            return expr
        elif(dict["exprType"] == "super"):
            expr = DecafExpression("super", dict['low'], dict['high'], scope, containingClass)
            if(classTable[containingClass].getSuperName() == ""):
                print("Type error at line " + str(dict["low"]) + ", current class of method has no super class to access with super expression.")
                sys.exit()
            expr.setDataType("user(" + classTable[containingClass].getSuperName() + ")")
            return expr
        elif(dict["exprType"] == "new_object"):
            expr = DecafExpression("new_object", dict['low'], dict['high'], scope, containingClass)
            expr.setBase(dict['base'])
            arguments = []
            for exprDict in dict["arguments"]:
                arguments.append(DecafExpression.getInstance(exprDict, variableTable, scope, containingClass))
            expr.setArguments(arguments)

            className = expr.getBase()
            if(className not in classTable):
                print("Type error at line " + str(dict["low"]) + ", new object cannot be created because there is no class with name " + className)
                sys.exit()
            
            classRec = classTable[className]
            constructTable = classRec.getConstructorTableDict()
            matchingConstructor = None
            for index in constructTable:
                constructor = constructTable[index]
                if(constructor.getVisibility() == "public"):
                    if not checkParams(constructor.getParamIDs(), expr.getArguments(), constructor.getVariableTable()): continue
                    expr.setID(index)
                    matchingConstructor = constructor
                    break
                else:
                    if(containingClass != expr.getBase()): continue
                    if not checkParams(constructor.getParamIDs(), expr.getArguments(), constructor.getVariableTable()): continue
                    expr.setID(index)
                    matchingConstructor = constructor
                    break

            if(expr.getID() == None):
                print("Cannot create new object at line " + str(dict["low"]) + " because there is no matching constructor!")
                sys.exit()
            
            expr.setDataType("user(" + className + ")")
            return expr
        elif(dict['exprType'] == "const"):
            expr = DecafExpression("const", dict['low'], dict['high'], scope, containingClass)
            expr.setConstValue(dict["value"])
            expr.setDataType(dict['type'])
            return expr
        elif(dict['exprType'] == "method_call"):
            expr = DecafExpression("method_call", dict['low'], dict['high'], scope, containingClass)
            expr.setBase(DecafExpression.getInstance(dict['baseExpr'], variableTable, scope, containingClass))
            args = []
            for exprDict in dict["arguments"]:
                args.append(DecafExpression.getInstance(exprDict, variableTable, scope, containingClass))
            expr.setArguments(args)

            #name resolution   
            searchClass = expr.getBase().getBase().getDataType().replace("user(", "").replace("class-literal(", "").replace(")", "")
            saveClassName = expr.getBase().getBase().getDataType().replace("user(", "").replace("class-literal(", "").replace(")", "")
            access = "static" if "class-literal" in expr.getBase().getBase().getDataType() else "instance"
            while(searchClass != ""): 
                classRec = classTable[searchClass]
                for index in classRec.getMethodTableDict():
                    method = classRec.getMethodTableDict()[index]
                    if(method.getName() == expr.getBase().getFieldAccessName() and method.getApplicability() == access):
                        if(method.getVisibility() == "public"):
                            if checkParams(method.getParamIDs(), expr.getArguments(), variableTable):
                                expr.setID(index)
                                saveClassName = searchClass
                                searchClass = ""
                                break
                        else: #private method so we must access from same class
                            if(method.getContainingClass() == containingClass):
                                if checkParams(method.getParamIDs(), expr.getArguments(), variableTable):
                                    expr.setID(index)
                                    saveClassName = searchClass
                                    searchClass = ""
                                    break
                            else:
                                continue
                searchClass = classRec.getSuperName()
            if(expr.getID() == None):
                print("Type error at line " + str(dict['low']) + ", method invocation failed to resolve name " + expr.getBase().getFieldAccessName())
                sys.exit()

            method = classTable[saveClassName].getMethodTableDict()[expr.getID()]
            expr.setDataType(method.getReturnType())
            return expr
        elif(dict['exprType'] == "assign"):
            expr = DecafExpression("assign", dict["low"], dict["high"], scope, containingClass)
            expr.setLHS(DecafExpression.getInstance(dict['lhsExpr'], variableTable, scope, containingClass))
            expr.setRHS(DecafExpression.getInstance(dict['rhsExpr'], variableTable, scope, containingClass))
            if(not isSubType(expr.getRHS().getDataType(), expr.getLHS().getDataType())):
                print("Type error at line " + str(dict["low"]) + ", assignment statement RHS is not a subtype of LHS.")
                sys.exit()
            expr.setDataType(expr.getRHS())
            return expr
        elif(dict['exprType'] == "return"):
            expr = DecafExpression("return", dict["low"], dict["high"], scope, containingClass)
            expr.setExpression(DecafExpression.getInstance(dict["expr"], variableTable, scope, containingClass) if dict["expr"] != None else None)
            return expr
        elif(dict['exprType'] == "binary"):
            expr = DecafExpression("binary", dict['low'], dict['high'], scope, containingClass)
            expr.setLHS(DecafExpression.getInstance(dict['lhsExpr'], variableTable, scope, containingClass))
            expr.setRHS(DecafExpression.getInstance(dict['rhsExpr'], variableTable, scope, containingClass))
            operation = None
            if(dict['operation'] == "+"):
                expr.setDataType(checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"]))
                operation = "add"
            elif(dict['operation'] == "-"):
                expr.setDataType(checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"]))
                operation = "sub"
            elif(dict['operation'] == "*"):
                expr.setDataType(checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"]))
                operation = "multiply"
            elif(dict['operation'] == "/"):
                expr.setDataType(checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"]))
                operation = "divide"
            elif(dict['operation'] == "&&"):
                expr.setDataType(checkBooleanCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"]))
                operation = "and"
            elif(dict['operation'] == "||"):
                expr.setDataType(checkBooleanCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"]))
                operation = "or"
            elif(dict['operation'] == "=="):
                operation = "equality"
                if(not isSubType(expr.getLHS().getDataType(), expr.getRHS().getDataType()) and not isSubType(expr.getRHS().getDataType(), expr.getLHS().getDataType())):
                    print("Type equality error at line " + str(expr.getLowLineRange()) + ".")
                    sys.exit()
                expr.setDataType("boolean")
            elif(dict['operation'] == "!="):
                operation = "non-equality"
                if(not isSubType(expr.getLHS().getDataType(), expr.getRHS().getDataType()) and not isSubType(expr.getRHS().getDataType(), expr.getLHS().getDataType())):
                    print("Type equality error at line " + str(expr.getLowLineRange()) + ".")
                    sys.exit()
                expr.setDataType("boolean")
            elif(dict['operation'] == "<"):
                checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"])
                expr.setDataType("boolean")
                operation = "less-than"
            elif(dict['operation'] == ">"):
                checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"])
                expr.setDataType("boolean")
                operation = "greater-than"
            elif(dict['operation'] == "<="):
                checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"])
                expr.setDataType("boolean")
                operation = "less-than-equal"
            elif(dict['operation'] == ">="):
                checkIntFloatTypeCompatability(expr.getLHS().getDataType(), expr.getRHS().getDataType(), dict["low"])
                operation = "greater-than-equal"
                expr.setDataType("boolean")
            expr.setOperation(operation)
            expr.high = dict["high"]
            expr.low = dict["low"]
            return expr
        elif(dict["exprType"] == "unary"):
            expr = DecafExpression("unary", dict["low"], dict["high"], scope, containingClass)
            expr.setOperation(dict["unaryOperation"])
            expr.setExpression(DecafExpression.getInstance(dict["expr"], variableTable, scope, containingClass))
            expr.setDataType(expr.getExpression().getDataType())
            if(expr.getOperation() == "negate"):
                if(expr.getDataType() != "boolean"):
                    print("Type error at line " + str(dict["low"]) + ", expected boolean with unary negation operator but found " + expr.getDataType())
                    sys.exit()
            else:
                if(expr.getDataType() != "int" and expr.getDataType() != "float"):
                    print("Type error at line " + str(dict["low"]) + ", expected int/float with unary plus/minus operator but found " + expr.getDataType()) 
            return expr
        elif(dict["exprType"] == "literal"):
            if(not dict["type"] in classTable):
                dict["exprType"] = "var"
                dict["name"] = dict["type"]
                return DecafExpression.getInstance(dict, variableTable, scope, containingClass)
            else:
                expr = DecafExpression("classref", dict["low"], dict["high"], scope, containingClass)
                if(dict["type"] not in classTable):
                    print("Syntax error at line " + str(dict["low"]) + ", unknown token " + dict["type"])
                    sys.exit()
                expr.setDataType("class-literal(" + dict["type"] + ")")
                expr.setName(dict["type"])
                return expr

        
    def getContainingClass(self):
        return self.containingClass

    def getScope(self):
        return self.scope
    
    def getDataType(self):
        return self.dataType

    def setDataType(self, val):
        self.dataType = val

    def getOperation(self):
        return self.operation
    
    def setOperation(self, val):
        self.oepration = val

    def getName(self):
        return self.name
    
    def setName(self, val):
        self.name = val

    def getConstValue(self):
        return self.constVal
    
    def setConstValue(self, val):
        self.constVal = val

    def getLowLineRange(self):
        return self.low
    
    def getHighLineRange(self):
        return self.high
    
    def setLHS(self, lhs):
        self.lhs = lhs

    def setRHS(self, rhs):
        self.rhs = rhs

    def getLHS(self):
        return self.lhs
    
    def getArguments(self):
        return self.arguments
    
    def setArguments(self, val):
        self.arguments = val

    def getRHS(self):
        return self.rhs
    
    def getAffix(self):
        return self.affix
    
    def setAffix(self, affix):
        self.affix = affix

    def getOperand(self):
        return self.operand
    
    def setOperand(self, operand):
        self.operand = operand

    def getBase(self):
        return self.base 
    
    def setBase(self, base):
        self.base = base

    def getFieldAccessName(self):
        return self.fieldAccessName
    
    def setFieldAccessName(self, fieldAccessName):
        self.fieldAccessName = fieldAccessName 

    def getOperation(self):
        return self.operation

    def setOperation(self, operation):
        self.operation = operation
    
    def getExpression(self):
        return self.expression
    
    def setExpression(self, val):
        self.expression = val

    def getID(self): #this will refer to the id of the var being references if expr represents lhs of ID
        return self.id

    def setID(self, val):
        self.id = val

    def getType(self):
        return self.type

    def prettyPrintArguments(self):
        rtn = ""
        for expr in self.arguments:
            rtn += str(expr) + ", "
        return rtn[:-2]
        
    def __str__(self):
        if(self.type == "auto"):
            return "Auto(" + str(self.operand ) + ", " + self.operation + ", " + self.affix + ")"
        elif(self.type == "field_access"):
            # if(self.base == "This"):
            #     return "This"
            # elif(self.base == "Super"):
            #     return "Super"
            # else:
                return "Field-access(" + str(self.base) + ", " + self.fieldAccessName + ", " + str(self.id) + ")"
        elif(self.type == "method_call"):
            return "Method-call(" + str(self.base.base) + ", " + self.base.fieldAccessName + ", [" + self.prettyPrintArguments() + "], " + str(self.id) + ")"
        elif(self.type == "this"):
            return "This"
        elif(self.type == "super"):
            return "Super"
        elif(self.type == "var"):
            return "Variable(" + str(self.id) + ")"
        elif(self.type == "const"):
            rtn = "Constant("
            if(type(self.constVal) == int):
                rtn += "Integer-constant(" + str(self.constVal) + ")"
            elif(type(self.constVal) == float):
                rtn += "Float-constant(" + str(self.constVal) + ")"
            elif(type(self.constVal) == type("")):
                rtn += "String-constant(" + str(self.constVal) + ")"
            elif(type(self.constVal) == bool):
                rtn += "Boolean-constant(" + str(self.constVal) + ")"
            elif(self.constVal == None):
                return "Null-constant()" 
            return rtn + ")"
        elif(self.type == "assign"):
            return "Assign(" + str(self.lhs) + ", " + str(self.rhs) + ", " + self.lhs.getDataType() + ", " + self.rhs.getDataType() + ")"
        elif(self.type == "expr_stmt"):
            return "Expr(" + str(self.expression) + ")"
        elif(self.type == "return"):
            return "Return(" + (str(self.expression) if self.expression != None else "") + ")"
        elif(self.type == "binary"):
            return "Binary(" + self.operation + ", " + str(self.lhs) + ", " + str(self.rhs) + ")"
        elif(self.type == "unary"):
            return "Unary(" + self.getOperation() + ", " + str(self.expression) + ")"
        elif(self.type == "classref"):
            return "Class-Reference(" + self.name + ")"
        elif(self.type == "new_object"):
            rtn = "New-Object(" + self.base + ", [" + self.prettyPrintArguments() + "], " + str(self.id) + ")"
            return rtn
        elif(self.type == "void"):
            return "Void"

        


        
class DecafStatement:

    def __init__(self, type, scope, containingClass, depth = 0, stmtList = []):
        self.type = type
        self.stmtList = stmtList
        self.expression = None
        self.condition = None
        self.then = None
        self.elseStmt = None
        self.depth = depth
        self.initalizer = None
        self.update = None
        self.high = None
        self.low = None
        self.scope = scope
        self.typeCorrect = True
        self.containingClass = containingClass #class name

    @staticmethod
    def getInstance(type, dict, variableTable, scope, containingClass, depth = 0):
        if(type == "if"):
            statement = DecafStatement(type, scope, containingClass, depth)
            statement.condition = DecafExpression.getInstance(dict["condition"], variableTable, scope, containingClass)
            statement.then = DecafStatement.getInstance(dict["then"]["stmtType"], dict["then"], variableTable, scope, containingClass, depth + 1) if dict["then"] != None else DecafStatement("skip", scope, containingClass, depth + 1)
            statement.low = dict["low"]
            statement.high = dict["high"]
            if(statement.condition.getDataType() != "boolean"):
                print("Type error at line " + str(dict["condition"]["low"]) + ", if statement condition type error.")
                sys.exit()
            return statement
        elif(type == "if-else"):
            statement = DecafStatement(type, scope, containingClass, depth)
            statement.condition = DecafExpression.getInstance(dict["condition"], variableTable, scope, containingClass)
            statement.then = DecafStatement.getInstance(dict["then"]["stmtType"], dict["then"], variableTable, scope, containingClass, depth + 1) if dict["then"] != None else DecafStatement("skip", scope, containingClass, depth + 1)
            statement.elseStmt = DecafStatement.getInstance(dict["else"]["stmtType"], dict["else"], variableTable, scope, containingClass, depth + 1) if dict["else"] != None else DecafStatement("skip", scope, containingClass, depth + 1)
            statement.low = dict["low"]
            statement.high = dict["high"]
            if(statement.condition.getDataType() != "boolean"):
                print("Type error at line " + str(dict["condition"]["low"]) + ", if statement condition type error.")
                sys.exit()
            return statement
        elif(type == "return"):
            statement = DecafStatement(type, scope, containingClass, depth)
            expression = DecafExpression.getInstance(dict["expr"], variableTable, scope, containingClass)
            if(expression == None):
                expression = DecafExpression("void", dict["low"], dict["high"], scope, containingClass)
                expression.setDataType("void")
            statement.expression = expression
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        elif(type == "expr_stmt"):
            statement = DecafStatement(type, scope, containingClass, depth)
            dict["exprType"] = "expr_stmt"
            expression = DecafExpression.getInstance(dict, variableTable, scope, containingClass)
            statement.expression = expression
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        elif(type == "block"):
            statement = deepcopy(DecafStatement(type, scope, containingClass, depth))
            if("doNotCombineScope" not in dict):
                statement.getScope().setOuterScope(scope.getOuterScope() + scope.getInnerScope())
                statement.getScope().setInnerScope([])
            for i in range(0, len(dict["stmtList"])):
                stmt = dict["stmtList"][i]
                if(stmt["stmtType"] == "var_decl"):
                    for varName in stmt['vars']:
                        if(DecafVariable.isInInnerScope(varName, variableTable, statement.getScope())):
                            print("Syntax error at token, " + varName + " , line " + str(stmt['low']) + ", no 2 variables in the same block can have the same name!")
                            sys.exit()  
                        type = stmt['type']
                        if(not isElementary(type)):
                            if(type.replace("user(", "").replace(")", "") not in classTable):
                                print("Type error at line " + str(dict["low"]) + ", declaring variable with unknown type " + type)
                                sys.exit()
                        var = DecafVariable(varName, stmt['kind'], stmt['type'], variableTable)
                        statement.getScope().getInnerScope().append(var.getID())
                else:
                    append = DecafStatement.getInstance(stmt["stmtType"], stmt, variableTable, statement.getScope(), containingClass, depth + 1) 
                    if(append.getType() == "expr_stmt"):
                        if(append.getExpression().getType() == "this"):
                            append.getExpression().setDataType("user(" + containingClass + ")")
                    statement.stmtList.append(append)
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        elif(type == "break"):
            statement = DecafStatement("break", scope, containingClass, depth)
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        elif(type == "continue"):
            statement = DecafStatement("continue", scope, containingClass, depth)
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        elif(type == "skip"):
            statement = DecafStatement("skip", scope, containingClass, depth)
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        elif(type == "while"):
            statement = DecafStatement("while", scope, containingClass, depth)
            statement.then = DecafStatement.getInstance(dict["then"]["stmtType"], dict["then"], variableTable, scope, containingClass, depth + 1) if dict["then"] != None else DecafStatement("skip", scope, containingClass, depth + 1)
            statement.condition = DecafExpression.getInstance(dict["condition"], variableTable, scope, containingClass)
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        elif(type == "for"):
            statement = DecafStatement("for", scope, containingClass, depth)
            statement.initalizer = DecafExpression.getInstance(dict["initalizer"], variableTable, scope, containingClass)
            statement.condition = DecafExpression.getInstance(dict["condition"], variableTable, scope, containingClass)
            statement.update = DecafExpression.getInstance(dict["update"], variableTable, scope, containingClass)
            statement.then = DecafStatement.getInstance(dict["then"]["stmtType"], dict["then"], variableTable, scope, containingClass, depth + 1) if dict["then"] != None else DecafStatement("skip", scope, containingClass, depth + 1)
            statement.low = dict["low"]
            statement.high = dict["high"]
            return statement
        
    def getScope(self):
        return self.scope

    def setScope(self, val):
        self.scope = val 

    def getHighLineRange(self):
        return self.high
    
    def setHighLineRange(self, val):
        self.high = val

    def getLowLineRange(self):
        return self.low
    
    def setLowLineRange(self, val):
        self.low = val

    def getInitalizer(self):
        return self.initalizer
    
    def setInitalizer(self, val):
        self.initalizer = val

    def getUpdate(self):
        return self.update
    
    def setUpdate(self, val):
        self.update = val

    def getCondition(self):
        return self.condition
    
    def getDepth(self):
        return self.depth

    def setCondition(self, val):
        self.condition = val

    #serve as both the then in if else or the body of a for/while loop
    def getThen(self):
        return self.then

    def setThen(self, val):
        self.then = val

    def getElseStmt(self):
        return self.elseStmt

    def setElseStmt(self, val):
        self.elseStmt = val

    def getType(self):
        return self.type 

    def getStmtList(self):
        return self.stmtList
    
    def getExpression(self):
        return self.expression
    
    def setExpression(self, expr):
        self.expression = expr 

    def __str__(self):
        rtn = ""
        if(self.type == "block"):
            rtn = deepcopy(rtn)
            rtn += (self.depth * "  ") + "Block([\n"
            for stmt in self.stmtList:
                rtn += str(stmt)[:-1] + ",\n"
            rtn = rtn[:-2] + "\n"
            rtn += (self.depth * "  ") + "])\n"
            return rtn
        elif(self.type == "var_decl"): return ""
        elif self.type == "expr_stmt":
            rtn += (self.depth * "  ") + str(self.expression) + "\n"
            return rtn
        elif self.type == "return_stmt":
            rtn += (self.depth * "  ") + str(self.expression) + "\n"
            return rtn
        elif self.type == "if":
            rtn += (self.depth * "  ") + "If(" + str(self.condition) + ",\n" + (str(self.then)) + (self.depth * "  ") + ")\n"
            return rtn
        elif self.type == "if-else":
            rtn += (self.depth * "  ") + "If(" + str(self.condition) + ",\n" + (str(self.then))[:-1] + ",\n" + (str(self.elseStmt)) + (self.depth * "  ") + ")\n"    
            return rtn
        elif self.type == "return":
            rtn += (self.depth * "  ") + "Return(" + str(self.expression) + ")\n"
            return rtn
        elif self.type == "break":
            rtn += (self.depth * "  ") + "Break\n"
            return rtn
        elif self.type == "continue":
            rtn += (self.depth * "  ") + "Continue\n"
            return rtn
        elif self.type == "skip":
            rtn += (self.depth * "  ") + "Block([\n"
            rtn += ((self.depth + 1) * "  ") + "Skip\n"
            rtn += (self.depth * "  ") + "])\n"
            return rtn
        elif self.type == "while":
            rtn += (self.depth * "  ") + "While(" + str(self.condition) + ", \n" + str(self.then) + ((self.depth) * "  ") + ")\n"
            return rtn
        elif self.type == "for":
            rtn += (self.depth * "  ") + "For(" + str(self.initalizer) + ", " + str(self.condition) + ", " + str(self.update) + ",\n" + str(self.then) + ((self.depth) * "  ") + ")\n"
            return rtn

class DecafVariable:

    def __init__(self, name, kind, type, variableTable):
        self.name = name
        self.kind = kind
        self.type = type
        self.id = variableTable.index
        variableTable.index += 1
        variableTable.getVariableDict()[self.id] = self

    @staticmethod
    def isInInnerScope(varName, variableTable, scope):
        for varID in scope.getInnerScope():
            if(variableTable.getVariableDict()[varID].getName() == varName):
                return True
        return False
    
    @staticmethod
    def isInScope(varName, variableTable, scope):
        for varID in scope.getInnerScope():
            if(variableTable.getVariableDict()[varID].getName() == varName):
                return True
            
        for varID in scope.getOuterScope():
            if(variableTable.getVariableDict()[varID].getName() == varName):
                return True
        return False

    @staticmethod
    def getIDScoped(name, scope, variableTable):
        for id in scope.getInnerScope():
            if variableTable.getVariableDict()[id].getName() == name:
                return id
            
        for id in scope.getOuterScope():
            if variableTable.getVariableDict()[id].getName() == name:
                return id

    def getVariableTable(self):
        return self.variableTable

    def getName(self):
        return self.name
    
    def getKind(self):
        return self.kind
    
    def getType(self):
        return self.type

    def getID(self):
        return self.id 
    
    def getDepth(self):
        return self.depth

    def setDepth(self, val):
        self.depth = val 
    
    def getShorthand(self):
        return "Variable(" + str(self.id) + ")"

    def __str__(self):
        return "VARIABLE " + str(self.id) + ", " + self.name + ", " + self.kind + ", " + self.type


class DecafScope:

    def __init__(self, innerScope, outerScope):
        self.innerScope = innerScope
        self.outerScope = outerScope

    def getInnerScope(self):
        return self.innerScope
    
    def getOuterScope(self):
        return self.outerScope
    
    def setInnerScope(self, val):
        self.innerScope = val

    def setOuterScope(self, val):
        self.outerScope = val
