import itertools
import re


class LogicParser:
    """Parses propositional logic strings into nested tuple ASTs.

    Supported operators (in order of precedence):
      ~   : NOT
      &   : AND
      |   : OR
      ->  : IMPLIES
      <-> : BICONDITIONAL (IFF)
    """

    def __init__(self, expr: str):
        # Tokenize symbols, operators, and parentheses
        self.tokens = re.findall(r"<->|->|[~&|()]|[A-Za-z0-9_]+", expr)
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected=None):
        token = self.peek()
        if expected and token != expected:
            raise ValueError(f"Expected '{expected}', got '{token}'")
        self.pos += 1
        return token

    def parse(self):
        ast = self.parse_iff()
        if self.peek() is not None:
            raise ValueError(f"Unexpected token: {self.peek()}")
        return ast

    def parse_iff(self):
        left = self.parse_implies()
        while self.peek() == "<->":
            self.consume("<->")
            right = self.parse_implies()
            left = ("<->", left, right)
        return left

    def parse_implies(self):
        left = self.parse_or()
        if self.peek() == "->":  # Right-associative
            self.consume("->")
            right = self.parse_implies()
            return ("->", left, right)
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == "|":
            self.consume("|")
            right = self.parse_and()
            left = ("|", left, right)
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek() == "&":
            self.consume("&")
            right = self.parse_not()
            left = ("&", left, right)
        return left

    def parse_not(self):
        if self.peek() == "~":
            self.consume("~")
            return ("~", self.parse_not())
        return self.parse_atom()

    def parse_atom(self):
        token = self.peek()
        if token == "(":
            self.consume("(")
            expr = self.parse_iff()
            self.consume(")")
            return expr
        elif token and re.match(r"^[A-Za-z0-9_]+$", token):
            return self.consume()
        raise ValueError(f"Unexpected token in atom: {token}")


def extract_symbols(ast) -> set:
    """Recursively extracts all propositional variables from an AST."""
    if isinstance(ast, str):
        return {ast}
    symbols = set()
    for child in ast[1:]:
        symbols.update(extract_symbols(child))
    return symbols


def evaluate(ast, model: dict) -> bool:
    """Evaluates an AST against a truth assignment (model)."""
    if isinstance(ast, str):
        return model[ast]
    op = ast[0]
    if op == "~":
        return not evaluate(ast[1], model)
    elif op == "&":
        return evaluate(ast[1], model) and evaluate(ast[2], model)
    elif op == "|":
        return evaluate(ast[1], model) or evaluate(ast[2], model)
    elif op == "->":
        return (not evaluate(ast[1], model)) or evaluate(ast[2], model)
    elif op == "<->":
        return evaluate(ast[1], model) == evaluate(ast[2], model)
    raise ValueError(f"Unknown operator: {op}")


class KnowledgeBase:

    def __init__(self):
        self.sentences = []
        self.asts = []

    def tell(self, sentence: str):
        """Adds a propositional logic statement to the Knowledge Base."""
        self.sentences.append(sentence)
        self.asts.append(LogicParser(sentence).parse())

    def entails(self, query: str, verbose: bool = True) -> bool:
        """Checks if KB |= query using truth-table enumeration."""
        query_ast = LogicParser(query).parse()

        # Gather all unique propositional symbols
        symbols = set()
        for ast in self.asts:
            symbols.update(extract_symbols(ast))
        symbols.update(extract_symbols(query_ast))
        symbols = sorted(symbols)

        if verbose:
            print(f"Symbols: {symbols}")
            print("-" * 55)
            header = f"{' | '.join(symbols)} || KB   | Query"
            print(header)
            print("-" * len(header))

        entailed = True
        valid_models_count = 0

        # Enumerate all 2^n possible truth assignments
        for values in itertools.product([False, True], repeat=len(symbols)):
            model = dict(zip(symbols, values))
            kb_true = all(evaluate(ast, model) for ast in self.asts)
            query_true = evaluate(query_ast, model)

            if kb_true:
                valid_models_count += 1
                if not query_true:
                    entailed = False  # Counterexample found!

            if verbose:
                vals_str = " | ".join("T" if v else "F" for v in values)
                kb_str = "T   " if kb_true else "F   "
                q_str = "T" if query_true else "F"
                marker = " <-- KB Model" if kb_true else ""
                print(f"{vals_str} || {kb_str} | {q_str}{marker}")

        if verbose:
            print("-" * 55)
            print(f"Total models where KB is True: {valid_models_count}")
            print(f"Result: KB |= ({query}) is {entailed}\n")

        return entailed


# ==========================================
# Example Usage: Weather & Commute Scenario
# ==========================================
if __name__ == "__main__":
    kb = KnowledgeBase()

    # Symbols:
    # R: It is raining
    # W: The roads are wet
    # T: Traffic is heavy
    # L: I will be late

    kb.tell("R -> W")  # If it is raining, the roads are wet
    kb.tell("W -> T")  # If the roads are wet, traffic is heavy
    kb.tell("T -> L")  # If traffic is heavy, I will be late
    kb.tell("R")  # Fact: It is raining

    print("=== Query 1: Does KB entail 'L' (I will be late)? ===")
    kb.entails("L")

    print("=== Query 2: Does KB entail '~W' (Roads are NOT wet)? ===")
    kb.entails("~W", verbose=False)
