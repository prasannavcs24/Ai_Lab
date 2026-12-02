import math


class TreeNode:
    def __init__(self, name: str, children=None, value=None):
        self.name = name
        self.children = children if children is not None else []
        self.value = value  # Score for leaf nodes; None for internal nodes


class NodeTreeGame:
    def is_terminal(self, node: TreeNode) -> bool:
        return node.value is not None or len(node.children) == 0

    def evaluate(self, node: TreeNode) -> float:
        return float(node.value)

    def get_children(self, node: TreeNode):
        return node.children

    def get_move_child_pairs(self, node: TreeNode):
        return [(child.name, child) for child in node.children]


def alpha_beta(node: TreeNode, depth: int, alpha: float, beta: float, maximizing: bool, game) -> float:
    if depth == 0 or game.is_terminal(node):
        return game.evaluate(node)

    if maximizing:
        best_value = -math.inf
        for child in game.get_children(node):
            value = alpha_beta(child, depth - 1, alpha, beta, False, game)
            best_value = max(best_value, value)
            alpha = max(alpha, best_value)
            if alpha >= beta:
                break
        return best_value
    else:
        best_value = math.inf
        for child in game.get_children(node):
            value = alpha_beta(child, depth - 1, alpha, beta, True, game)
            best_value = min(best_value, value)
            beta = min(beta, best_value)
            if beta <= alpha:
                break
        return best_value


def find_best_move(root: TreeNode, max_depth: int, game):
    best_move = None
    best_score = -math.inf
    alpha = -math.inf
    beta = math.inf

    for move, child in game.get_move_child_pairs(root):
        score = alpha_beta(child, max_depth - 1, alpha, beta, False, game)
        if score > best_score:
            best_score = score
            best_move = move
        alpha = max(alpha, best_score)

    return best_move, best_score


if __name__ == "__main__":
    m1 = TreeNode("M1", children=[
        TreeNode("L1", value=3),
        TreeNode("L2", value=12),
        TreeNode("L3", value=8),
    ])
    m2 = TreeNode("M2", children=[
        TreeNode("L4", value=2),
        TreeNode("L5", value=4),
        TreeNode("L6", value=6),
    ])
    root = TreeNode("Root", children=[m1, m2])

    game = NodeTreeGame()
    best_move, best_score = find_best_move(root, max_depth=3, game=game)
    print(f"Best move: {best_move}, Best score: {best_score}")