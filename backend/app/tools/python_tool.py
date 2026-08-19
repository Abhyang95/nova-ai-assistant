import ast
import math
import operator


# ============================================================
# SAFE OPERATORS
# ============================================================

BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.FloorDiv: operator.floordiv,
}


UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


# ============================================================
# SAFE FUNCTIONS
# ============================================================

SAFE_FUNCTIONS = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sqrt": math.sqrt,
    "floor": math.floor,
    "ceil": math.ceil,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
}


# ============================================================
# SAFE EVALUATOR
# ============================================================

def _evaluate(node):

    # ========================================================
    # CONSTANT
    # ========================================================

    if isinstance(
        node,
        ast.Constant,
    ):

        if isinstance(
            node.value,
            (
                int,
                float,
            ),
        ):

            return node.value

        raise ValueError(
            "Only numeric values are allowed."
        )

    # ========================================================
    # BINARY OPERATION
    # ========================================================

    if isinstance(
        node,
        ast.BinOp,
    ):

        operator_function = (
            BINARY_OPERATORS.get(
                type(node.op)
            )
        )

        if not operator_function:

            raise ValueError(
                "Operator not allowed."
            )

        left = _evaluate(
            node.left
        )

        right = _evaluate(
            node.right
        )

        # ----------------------------------------------------
        # EXPONENT PROTECTION
        # ----------------------------------------------------

        if isinstance(
            node.op,
            ast.Pow,
        ):

            if abs(right) > 100:

                raise ValueError(
                    "Exponent is too large."
                )

            if abs(left) > 1_000_000:

                raise ValueError(
                    "Base is too large."
                )

        result = operator_function(
            left,
            right,
        )

        # ----------------------------------------------------
        # RESULT PROTECTION
        # ----------------------------------------------------

        if isinstance(
            result,
            (
                int,
                float,
            ),
        ):

            if abs(result) > 1e100:

                raise ValueError(
                    "Result is too large."
                )

        return result

    # ========================================================
    # UNARY OPERATION
    # ========================================================

    if isinstance(
        node,
        ast.UnaryOp,
    ):

        operator_function = (
            UNARY_OPERATORS.get(
                type(node.op)
            )
        )

        if not operator_function:

            raise ValueError(
                "Unary operator not allowed."
            )

        return operator_function(
            _evaluate(
                node.operand
            )
        )

    # ========================================================
    # FUNCTION CALL
    # ========================================================

    if isinstance(
        node,
        ast.Call,
    ):

        if not isinstance(
            node.func,
            ast.Name,
        ):

            raise ValueError(
                "Function not allowed."
            )

        function_name = (
            node.func.id
        )

        function = (
            SAFE_FUNCTIONS.get(
                function_name
            )
        )

        if not function:

            raise ValueError(
                f"Function '{function_name}' "
                "is not allowed."
            )

        arguments = [
            _evaluate(argument)
            for argument in node.args
        ]

        return function(
            *arguments
        )

    raise ValueError(
        "Unsupported Python expression."
    )


# ============================================================
# PYTHON ANALYSIS
# ============================================================

def python_analysis(
    expression: str,
) -> dict:

    expression = (
        expression.strip()
        if expression
        else ""
    )

    if not expression:

        return {
            "success": False,
            "error": "Expression is empty.",
        }

    if len(expression) > 300:

        return {
            "success": False,
            "expression": expression,
            "error": "Expression is too long.",
        }

    try:

        tree = ast.parse(
            expression,
            mode="eval",
        )

        result = _evaluate(
            tree.body
        )

        return {
            "success": True,
            "expression": expression,
            "result": result,
        }

    except ZeroDivisionError:

        return {
            "success": False,
            "expression": expression,
            "error": "Cannot divide by zero.",
        }

    except Exception as error:

        return {
            "success": False,
            "expression": expression,
            "error": str(error),
        }