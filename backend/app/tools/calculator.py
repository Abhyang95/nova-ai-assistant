import ast
import operator


# ============================================================
# SAFE OPERATORS
# ============================================================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.FloorDiv: operator.floordiv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


# ============================================================
# SAFE EVALUATOR
# ============================================================

def _evaluate(node):

    # ========================================================
    # NUMBER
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
            "Only numbers are allowed."
        )

    # ========================================================
    # BINARY OPERATION
    # ========================================================

    if isinstance(
        node,
        ast.BinOp,
    ):

        operation = OPERATORS.get(
            type(node.op)
        )

        if operation is None:

            raise ValueError(
                "Unsupported operator."
            )

        left = _evaluate(
            node.left
        )

        right = _evaluate(
            node.right
        )

        # ----------------------------------------------------
        # SAFE EXPONENT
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

        result = operation(
            left,
            right,
        )

        # ----------------------------------------------------
        # RESULT SIZE PROTECTION
        # ----------------------------------------------------

        if isinstance(
            result,
            (int, float),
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

        operation = OPERATORS.get(
            type(node.op)
        )

        if operation is None:

            raise ValueError(
                "Unsupported unary operator."
            )

        return operation(
            _evaluate(
                node.operand
            )
        )

    raise ValueError(
        "Invalid mathematical expression."
    )


# ============================================================
# CALCULATOR
# ============================================================

def calculate(
    expression: str,
):

    expression = (
        expression.strip()
        if expression
        else ""
    )

    if not expression:

        raise ValueError(
            "Expression cannot be empty."
        )

    if len(expression) > 200:

        raise ValueError(
            "Expression is too long."
        )

    try:

        tree = ast.parse(
            expression,
            mode="eval",
        )

        result = _evaluate(
            tree.body
        )

        return result

    except ZeroDivisionError:

        raise ValueError(
            "Cannot divide by zero."
        )

    except OverflowError:

        raise ValueError(
            "Calculation result is too large."
        )

    except ValueError:

        raise

    except Exception as error:

        raise ValueError(
            f"Invalid expression: {error}"
        )