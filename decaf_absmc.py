#Austin West
#114437350

def generateMethodCode(methodRecord, file):
    methodName = methodRecord.getName()
    procedureName = "M_" + methodName + "_" + str(methodRecord.getID()) + ":"
    print(procedureName, file=file)
    nextFreeReg = 0
    activeList = {}
    depth = "   "
    nextFreeLabel = 0
    argCount = 0
    for id in methodRecord.getVariableTable().getVariableDict():
        var = methodRecord.getVariableTable().getVariableDict()[id]
        if(var.getKind() == "local"):
            activeList[id] = "r" + str(nextFreeReg)
            nextFreeReg += 1
        else:
            activeList[id] = "a" + str(argCount)
            argCount += 1
    generateStatementCode(methodRecord.getStatement(), depth, nextFreeLabel, nextFreeReg, activeList, procedureName[0:-1], methodRecord, file)
                
def generateStatementCode(stmt, depth, nextFreeLabel, nextFreeReg, activeList, procedureName, methodRecord, file):
    if(stmt.getType() == "block"):
        for stmtElement in stmt.getStmtList():
            result = generateStatementCode(stmtElement, depth, nextFreeLabel, nextFreeReg, activeList, procedureName[0:-1], methodRecord, file)
            nextFreeReg = result["nextFreeReg"]
            nextFreeLabel = result["nextFreeLabel"]
    elif(stmt.getType() == "expr_stmt"):
        expression = stmt.getExpression().getExpression()
        exprCodeObj = generateExpressionCode(expression, nextFreeReg, activeList, depth)
        nextFreeReg = exprCodeObj["nextFreeReg"]
        if(len(exprCodeObj["string"]) != 0): 
            print(depth + exprCodeObj["string"][0:-1].strip(), file=file)
        if(expression.getType() == "assign"):
            if(expression.getLHS().getType() == "var"):
                if(expression.getLHS().getID() in activeList and str(exprCodeObj["storedReg"]) != activeList[expression.getLHS().getID()]):
                    print(depth + "move " + str(activeList[expression.getLHS().getID()]) + ", " + str(exprCodeObj["storedReg"]), file=file)
                    nextFreeReg = nextFreeReg - 1
    elif(stmt.getType() == "return"):
        expression = stmt.getExpression()
        exprCodeObj = generateExpressionCode(expression, nextFreeReg, activeList, depth)
        if(exprCodeObj != None):
            print(exprCodeObj["string"][0:-1], file=file)
            print(depth + "move a0, " + str(exprCodeObj["storedReg"]), file=file)
        print(depth + "ret", file=file)
    elif(stmt.getType() == "if"):
        conditionExpression = stmt.getCondition()
        conditionExprCodeObj = generateExpressionCode(conditionExpression, nextFreeReg, activeList, depth)
        nextFreeReg = conditionExprCodeObj['nextFreeReg']
        print(depth + conditionExprCodeObj["string"][0:-1].strip(), file=file)
        print(depth + "bz " + str(conditionExprCodeObj["storedReg"]) + ", " + procedureName + str(nextFreeLabel) + "_0 #branch to false label, this will just be the next statements in the block", file=file)
        print(depth + "bnz " + str(conditionExprCodeObj["storedReg"]) + ", " + procedureName + str(nextFreeLabel) + "_1 #branch to the true label", file=file)
        print(depth + procedureName + str(nextFreeLabel) + "_1:", file=file)
        nextFreeLabel += 1
        thenStatement = stmt.getThen()
        thenResult = generateStatementCode(thenStatement, depth + "  ", nextFreeLabel, nextFreeReg, activeList, procedureName, methodRecord, file)
        print(depth + procedureName + str(nextFreeLabel - 1) + "_0:", file=file)
        nextFreeLabel = thenResult["nextFreeLabel"]
        nextFreeReg = thenResult["nextFreeReg"]
    elif(stmt.getType() == "if-else"):
        conditionExpression = stmt.getCondition()
        conditionExprCodeObj = generateExpressionCode(conditionExpression, nextFreeReg, activeList, depth)
        nextFreeReg = conditionExprCodeObj['nextFreeReg']
        print(depth + conditionExprCodeObj["string"][0:-1].strip(), file=file)
        print(depth + "bz " + str(conditionExprCodeObj["storedReg"]) + ", " + procedureName + str(nextFreeLabel) + "_0 #branch to false label, this will be the else stmt block", file=file)
        print(depth + "bnz " + str(conditionExprCodeObj["storedReg"]) + ", " + procedureName + str(nextFreeLabel) + "_1 #branch to the true label", file=file)
        print(depth + procedureName + str(nextFreeLabel) + "_1:", file=file)
        nextFreeLabel += 1
        thenStatement = stmt.getThen()
        thenResult = generateStatementCode(thenStatement, depth + "    ", nextFreeLabel, nextFreeReg, activeList, procedureName, methodRecord, file)
        skipElseStatementLabel = procedureName + str(nextFreeLabel - 1) + "_skipelse"
        print(depth + "    jmp " + skipElseStatementLabel, file=file)
        print(depth + procedureName + str(nextFreeLabel - 1) + "_0:", file=file)
        nextFreeLabel = thenResult["nextFreeLabel"]
        nextFreeReg = thenResult["nextFreeReg"]
        elseStatement = stmt.getElseStmt()
        elseResult = generateStatementCode(elseStatement, depth + "    ", nextFreeLabel, nextFreeReg, activeList, procedureName, methodRecord, file)
        nextFreeLabel = elseResult["nextFreeLabel"]
        nextFreeReg = elseResult["nextFreeReg"]
        print(depth + skipElseStatementLabel + ":", file=file)
    elif(stmt.getType() == "while"):
        stmtBody = stmt.getThen()
        iterationLabel = procedureName + str(nextFreeLabel) + "_iter"
        print(depth + "jmp " + iterationLabel, file=file)
        topLoopLabel = procedureName + str(nextFreeLabel) + "_while:"
        print(depth + topLoopLabel, file=file)
        nextFreeLabel += 1
        thenResult = generateStatementCode(stmtBody, depth + "    ", nextFreeLabel, nextFreeReg, activeList, procedureName, methodRecord, file)
        nextFreeLabel = thenResult["nextFreeLabel"]
        nextFreeReg = thenResult["nextFreeReg"]
        print(depth + iterationLabel + ":", file=file)
        conditionExpression = stmt.getCondition()
        conditionExprCodeObj = generateExpressionCode(conditionExpression, nextFreeReg, activeList, depth + "   ")
        print(depth + "    " + conditionExprCodeObj["string"][0:-1].strip(), file=file)
        print(depth + "    bnz " + str(conditionExprCodeObj["storedReg"]) + " " + topLoopLabel, file=file)
    elif(stmt.getType() == "for"):
        stmtInit = stmt.getInitalizer()
        initExprCodeObj = generateExpressionCode(stmtInit, nextFreeReg, activeList, depth)
        print(depth + initExprCodeObj['string'][0:-1].strip(), file=file)
        nextFreeReg = initExprCodeObj['nextFreeReg']
        topLoopLabel = procedureName + str(nextFreeLabel) + "_for"
        updateLabel = procedureName + str(nextFreeLabel) + "_for_update"
        conditionLabel = procedureName + str(nextFreeLabel) + "_for_condition"
        print(depth + "jmp " + conditionLabel, file=file)
        print(depth + topLoopLabel + ": #loop body", file=file)
        nextFreeLabel += 1
        stmtBody = stmt.getThen()
        bodyStatement = generateStatementCode(stmtBody, depth + "   ", nextFreeLabel, nextFreeReg, activeList, procedureName, methodRecord, file)
        nextFreeLabel = bodyStatement["nextFreeLabel"]
        nextFreeReg = bodyStatement["nextFreeReg"]
        print(depth + "#forloopupdatecode", file=file)
        updateExpr = stmt.getUpdate()
        updateExprCodeObj = generateExpressionCode(updateExpr, nextFreeReg, activeList, depth)
        print(depth + updateExprCodeObj["string"][0:-1].strip(), file=file)
        nextFreeReg = updateExprCodeObj["nextFreeReg"]
        print(depth + conditionLabel + ":", file=file)
        conditionExpr = stmt.getCondition()
        conditionExprCodeObj = generateExpressionCode(conditionExpr, nextFreeReg, activeList, depth + "    ")
        nextFreeReg = conditionExprCodeObj["nextFreeReg"]
        print(depth + "    " + conditionExprCodeObj["string"][0:-1].strip(), file=file)
        print(depth + "bnz " + str(conditionExprCodeObj["storedReg"]) + " " + topLoopLabel, file=file)
    return {
        'nextFreeLabel': nextFreeLabel,
        'nextFreeReg': nextFreeReg
    }


def generateExpressionCode(expression, nextFreeReg, activeList, depth=""):
    if(expression.getType() == "binary"):
        return generateBinaryExpressionCode(expression, nextFreeReg, activeList, depth)
    elif(expression.getType() == "const"):
        if(expression.getDataType() == "float"):
            return {
                'string': depth + "move_immed_f r" + str(nextFreeReg) + ", " + str(expression.getConstValue()) + "\n",
                'nextFreeReg': nextFreeReg + 1,
                'storedReg': "r" + str(nextFreeReg)
            }
        elif(expression.getDataType() == "int"):
            return {
                'string': depth + "move_immed_i r" + str(nextFreeReg) + ", " + str(expression.getConstValue()) + "\n",
                'nextFreeReg': nextFreeReg + 1,
                'storedReg': "r" + str(nextFreeReg)
            }
        elif(expression.getDataType() == "boolean"):
            return {
                'string': depth + "move_immed_i r" + str(nextFreeReg) + ", " + str(1 if expression.getConstValue() == True else 0) + "\n",
                'nextFreeReg': nextFreeReg + 1,
                'storedReg': "r" + str(nextFreeReg)
            }
    elif(expression.getType() == "assign"):
        lhs = generateExpressionCode(expression.getLHS(), nextFreeReg, activeList, depth)
        nextFreeReg = lhs["nextFreeReg"]
        rhs = generateExpressionCode(expression.getRHS(), nextFreeReg, activeList, depth)
        nextFreeReg = rhs["nextFreeReg"]
        return {
            'string': lhs["string"] + rhs["string"],
            'nextFreeReg': nextFreeReg,
            'storedReg': rhs["storedReg"]
        }
    elif(expression.getType() == "var"):
        return {
                'string': "",
                "nextFreeReg": nextFreeReg,
                "storedReg": activeList[expression.getID()]
            }
    elif(expression.getType() == "unary"):
        if(expression.getOperation() == "minus"):
            unaryExpression = expression.getExpression()
            exprCodeObj = generateExpressionCode(expression.getExpression(), nextFreeReg, activeList, depth)
            nextFreeReg = exprCodeObj["nextFreeReg"]
            if(unaryExpression.getDataType() == "int"):
                return {
                    'string': exprCodeObj["string"] + depth + "move_immed_i r" + str(nextFreeReg) + ", 0\n" + depth + "isub r" + str(nextFreeReg) + ", r" + str(nextFreeReg) + ", " + str(exprCodeObj["storedReg"]) + "\n",
                    'nextFreeReg': nextFreeReg + 1,
                    'storedReg': "r" + str(nextFreeReg)
                }
            elif(unaryExpression.getDataType() == "float"):
                return {
                    'string': exprCodeObj["string"] + depth + "move_immed_f r" + str(nextFreeReg) + ", 0.0\n" + depth + "fsub r" + str(nextFreeReg) + ", r" + str(nextFreeReg) + ", " + str(exprCodeObj["storedReg"]) + "\n",
                    'nextFreeReg': nextFreeReg + 1,
                    'storedReg': "r" + str(nextFreeReg)
                }
        elif(expression.getOperation() == "negate"):
            unaryExpression = expression.getExpression()
            exprCodeObj = generateExpressionCode(expression.getExpression(), nextFreeReg, activeList, depth)
            nextFreeReg = exprCodeObj["nextFreeReg"]
            string = ""
            string += exprCodeObj["string"]
            string += depth + "move_immed_i r" + str(nextFreeReg) + ", 0\n"
            string += depth + "ileq r" + str(nextFreeReg) + ", " + str(exprCodeObj["storedReg"]) + ", r" + str(nextFreeReg) + "\n"
            return {
                'string': string,
                'nextFreeReg': nextFreeReg + 1,
                'storedReg': "r" + str(nextFreeReg)
            }
    elif(expression.getType() == "auto"):
        exprCodeObj = generateExpressionCode(expression.getOperand(), nextFreeReg, activeList, depth)
        nextFreeReg = exprCodeObj["nextFreeReg"]
        string = ""
        string += exprCodeObj["string"]
        string += depth + "move_immed_i r" + str(nextFreeReg) + ", 1\n"
        if(expression.getOperation() == "inc"):
            string += depth + "iadd " + str(exprCodeObj["storedReg"]) + ", " + str(exprCodeObj["storedReg"]) + ", r" + str(nextFreeReg) + "\n"
        elif(expression.getOperation() == "dec"):
            string += depth + "isub " + str(exprCodeObj["storedReg"]) + ", " + str(exprCodeObj["storedReg"]) + ", r" + str(nextFreeReg) + "\n"
        return {
            'string': string,
            'nextFreeReg': nextFreeReg,
            'storedReg': exprCodeObj["storedReg"]
        }

def generateBinaryExpressionCode(expression, nextFreeReg, activeList, depth=""): #tempReg will refer to the least number register that can be used
    lhs = expression.getLHS()
    rhs = expression.getRHS()
    operation = expression.getOperation()
    string = ""
    lhsCodeObj = generateExpressionCode(lhs, nextFreeReg, activeList, depth)
    nextFreeReg = lhsCodeObj['nextFreeReg']
    rhsCodeObj = generateExpressionCode(rhs, nextFreeReg, activeList, depth)
    nextFreeReg = rhsCodeObj['nextFreeReg']
    string += lhsCodeObj["string"] + "\n"
    string += rhsCodeObj["string"] + "\n"
    # if(operation == "add" or operation == "sub"):
    #     if(lhs.getDataType() == "float" and rhs.getDataType() == "int" and operation == "add"):
    #         string += depth + "itof r" + str(rhsCodeObj["storedReg"]) + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #         string += depth + "fadd r" + str(nextFreeReg) + ", r" +  str(lhsCodeObj["storedReg"])  + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #     elif(lhs.getDataType() == "int" and rhs.getDataType() == "float" and operation == "add"):
    #         string += depth + "itof r" + str(lhsCodeObj["storedReg"]) + ", r" + str(lhsCodeObj["storedReg"]) + "\n"
    #         string += depth + "fadd r" + str(nextFreeReg) + ", r" +  str(lhsCodeObj["storedReg"])  + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #     elif(lhs.getDataType() == "float" and rhs.getDataType() == "int" and operation == "sub"):
    #         string += depth + "itof r" + str(rhsCodeObj["storedReg"]) + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #         string += depth + "fsub r" + str(nextFreeReg) + ", r" +  str(lhsCodeObj["storedReg"])  + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #     elif(lhs.getDataType() == "int" and rhs.getDataType() == "float" and operation == "sub"):
    #         string += depth + "itof r" + str(lhsCodeObj["storedReg"]) + ", r" + str(lhsCodeObj["storedReg"]) + "\n"
    #         string += depth + "fsub r" + str(nextFreeReg) + ", r" +  str(lhsCodeObj["storedReg"])  + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #     else:
    #         if(lhs.getDataType() == "int" and operation == "add"):
    #             string += depth + "iadd r" + str(nextFreeReg) + ", r" + str(lhsCodeObj["storedReg"]) + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #         elif(lhs.getDataType() == "float" and operation == "add"):
    #             string += depth + "fadd r" + str(nextFreeReg) + ", r" +  str(lhsCodeObj["storedReg"])  + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #         elif(lhs.getDataType() == "int" and operation == "sub"):
    #             string += depth + "isub r" + str(nextFreeReg) + ", r" + str(lhsCodeObj["storedReg"]) + ", r" + str(rhsCodeObj["storedReg"]) + "\n"
    #         elif(lhs.getDataType() == "float" and operation == "sub"):
    #             string += depth + "fsub r" + str(nextFreeReg) + ", r" + str(lhsCodeObj["storedReg"]) + ", r" + str(rhsCodeObj["storedReg"]) + "\n" 
    if(operation == "add"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "fadd r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "fadd r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "iadd r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "fadd r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    elif(operation == "sub"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "fsub r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "fsub r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "isub r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "fsub r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    elif(operation == "multiply"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "fmul r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "fmul r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "imul r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "fmul r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    elif(operation == "divide"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "fdiv r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "fdiv r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "idiv r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "fdiv r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    elif(operation == "and"):
        string += depth + "move_immed_i r" + str(nextFreeReg) + ", 1\n"
        nextFreeReg += 1
        string += depth + "iadd r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        nextFreeReg += 1
        string += depth + "igt r" + str(nextFreeReg - 2) + ", r" + str(nextFreeReg - 1) + ", r" + str(nextFreeReg - 2)
        nextFreeReg -= 2
    elif(operation == "or"):
        string += depth + "move_immed_i r" + str(nextFreeReg) + ", 1\n"
        nextFreeReg += 1
        string += depth + "iadd r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        nextFreeReg += 1
        string += depth + "igeq r" + str(nextFreeReg - 2) + ", r" + str(nextFreeReg - 1) + ", r" + str(nextFreeReg - 2)
        nextFreeReg -= 2
    elif(operation == "less-than"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "flt r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "flt r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "ilt r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "flt r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    elif(operation == "less-than-equal"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "fleq r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "fleq r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "ileq r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "fleq r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    elif(operation == "greater-than"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "fgt r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "fgt r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "igt r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "fgt r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    elif(operation == "greater-than-equal"):
        if(lhs.getDataType() == "float" and rhs.getDataType() == "int"):
            string += depth + "itof " + str(rhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
            string += depth + "fgeq r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "float"):
            string += depth + "itof " + str(lhsCodeObj["storedReg"]) + ", " + str(lhsCodeObj["storedReg"]) + "\n"
            string += depth + "fgeq r" + str(nextFreeReg) + ", " +  str(lhsCodeObj["storedReg"])  + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "int" and rhs.getDataType() == "int"):
            string += depth + "iqeg r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
        elif(lhs.getDataType() == "float" and rhs.getDataType() == "float"):
            string += depth + "fgeq r" + str(nextFreeReg) + ", " + str(lhsCodeObj["storedReg"]) + ", " + str(rhsCodeObj["storedReg"]) + "\n"
    
    
    return {
        'string': string,
        'storedReg': "r" + str(nextFreeReg),
        'nextFreeReg': nextFreeReg + 1
    }


