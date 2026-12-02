import random


def calculate_conflicts(board):
    """Counts the number of attacking pairs of queens."""
    n = len(board)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            # Same row or same diagonal
            if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
                conflicts += 1
    return conflicts


def get_best_neighbor(board):
    """Finds the neighbor state with the minimum number of conflicts."""
    n = len(board)
    current_conflicts = calculate_conflicts(board)
    best_conflicts = current_conflicts
    best_boards = []

    for col in range(n):
        original_row = board[col]
        for row in range(n):
            if row == original_row:
                continue

            # Temporarily move the queen and evaluate
            board[col] = row
            conflicts = calculate_conflicts(board)

            if conflicts < best_conflicts:
                best_conflicts = conflicts
                best_boards = [list(board)]
            elif conflicts == best_conflicts:
                best_boards.append(list(board))

        # Restore original position before checking next column
        board[col] = original_row

    # Randomly break ties among equally good neighbors
    if best_boards:
        return random.choice(best_boards), best_conflicts
    return board, current_conflicts


def solve_n_queens(n, max_restarts=1000):
    """Solves the N-Queens problem using Random-Restart Hill Climbing."""
    for restart in range(max_restarts):
        # Generate a random initial board
        board = [random.randint(0, n - 1) for _ in range(n)]
        current_conflicts = calculate_conflicts(board)

        while True:
            if current_conflicts == 0:
                return board, restart

            next_board, next_conflicts = get_best_neighbor(board)

            # Local minimum reached (no strictly better move found)
            if next_conflicts >= current_conflicts:
                break

            board = next_board
            current_conflicts = next_conflicts

    return None, max_restarts


def print_board(board):
    """Prints the chessboard visually."""
    n = len(board)
    for row in range(n):
        line = ["Q" if board[col] == row else "." for col in range(n)]
        print(" ".join(line))


# Example Usage
if __name__ == "__main__":
    N = 8
    solution, restarts = solve_n_queens(N)

    if solution:
        print(f"Solution found for {N}-Queens after {restarts} restart(s):")
        print(f"Board state (col -> row): {solution}\n")
        print_board(solution)
    else:
        print(f"Failed to find a solution within the restart limit.")
