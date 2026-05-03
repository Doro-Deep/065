class Puzzle:
    def __init__(self, puzzle_id, name, description, puzzle_type, solved=False):
        self.id = puzzle_id
        self.name = name
        self.description = description
        self.puzzle_type = puzzle_type
        self.solved = solved
        self.reward = None
        self.hint = ""

    def solve(self):
        self.solved = True
        return self.reward

    def check_solution(self, answer):
        return False

    def to_dict(self):
        return {
            "id": self.id,
            "solved": self.solved
        }

    def from_dict(self, data):
        if data.get("id") == self.id:
            self.solved = data.get("solved", False)


class NumberPuzzle(Puzzle):
    def __init__(self, puzzle_id, name, description, correct_answer, hint="", solved=False):
        super().__init__(puzzle_id, name, description, "number", solved)
        self.correct_answer = str(correct_answer)
        self.hint = hint

    def check_solution(self, answer):
        return str(answer) == self.correct_answer


class PasswordPuzzle(Puzzle):
    def __init__(self, puzzle_id, name, description, correct_password, hint="", solved=False):
        super().__init__(puzzle_id, name, description, "password", solved)
        self.correct_password = correct_password
        self.hint = hint

    def check_solution(self, answer):
        return answer.lower() == self.correct_password.lower()


class SequencePuzzle(Puzzle):
    def __init__(self, puzzle_id, name, description, correct_sequence, hint="", solved=False):
        super().__init__(puzzle_id, name, description, "sequence", solved)
        self.correct_sequence = correct_sequence
        self.hint = hint
        self.current_sequence = []

    def check_solution(self, sequence):
        self.current_sequence = sequence
        return sequence == self.correct_sequence

    def add_to_sequence(self, item):
        if len(self.current_sequence) < len(self.correct_sequence):
            self.current_sequence.append(item)
            if len(self.current_sequence) == len(self.correct_sequence):
                result = self.current_sequence == self.correct_sequence
                if result:
                    self.solved = True
                self.current_sequence = []
                return result
        return None


class ItemRequiredPuzzle(Puzzle):
    def __init__(self, puzzle_id, name, description, required_item_id, hint="", solved=False):
        super().__init__(puzzle_id, name, description, "item_required", solved)
        self.required_item_id = required_item_id
        self.hint = hint

    def check_solution(self, inventory):
        return inventory.has_item(self.required_item_id)

    def solve(self, inventory):
        if self.check_solution(inventory):
            self.solved = True
            return self.reward
        return None


class CombinationPuzzle(Puzzle):
    def __init__(self, puzzle_id, name, description, required_item1, required_item2, result_item_id, hint="", solved=False):
        super().__init__(puzzle_id, name, description, "combination", solved)
        self.required_item1 = required_item1
        self.required_item2 = required_item2
        self.result_item_id = result_item_id
        self.hint = hint

    def check_solution(self, inventory):
        return inventory.has_item(self.required_item1) and inventory.has_item(self.required_item2)

    def solve(self, inventory):
        if self.check_solution(inventory):
            inventory.remove_item(self.required_item1)
            inventory.remove_item(self.required_item2)
            self.solved = True
            return self.result_item_id
        return None


class PuzzleManager:
    def __init__(self):
        self.puzzles = {}

    def add_puzzle(self, puzzle):
        self.puzzles[puzzle.id] = puzzle

    def get_puzzle(self, puzzle_id):
        return self.puzzles.get(puzzle_id)

    def is_solved(self, puzzle_id):
        puzzle = self.puzzles.get(puzzle_id)
        return puzzle.solved if puzzle else False

    def solve_puzzle(self, puzzle_id, answer=None, inventory=None):
        puzzle = self.puzzles.get(puzzle_id)
        if not puzzle or puzzle.solved:
            return None

        if puzzle.puzzle_type == "number" or puzzle.puzzle_type == "password":
            if answer and puzzle.check_solution(answer):
                return puzzle.solve()
        elif puzzle.puzzle_type == "sequence":
            if answer and puzzle.check_solution(answer):
                return puzzle.solve()
        elif puzzle.puzzle_type == "item_required":
            if inventory and puzzle.check_solution(inventory):
                return puzzle.solve()
        elif puzzle.puzzle_type == "combination":
            if inventory and puzzle.check_solution(inventory):
                return puzzle.solve(inventory)
        return None

    def to_dict(self):
        result = {}
        for puzzle_id, puzzle in self.puzzles.items():
            result[puzzle_id] = puzzle.to_dict()
        return result

    def from_dict(self, data):
        for puzzle_id, puzzle_data in data.items():
            if puzzle_id in self.puzzles:
                self.puzzles[puzzle_id].from_dict(puzzle_data)


ALL_PUZZLES = {
    "front_door_lock": NumberPuzzle(
        puzzle_id="front_door_lock",
        name="前门密码锁",
        description="一个古老的数字密码锁，需要输入正确的三位数字密码。",
        correct_answer="187",
        hint="密码似乎与图书馆的建立年份有关..."
    ),
    "bookshelf_puzzle": SequencePuzzle(
        puzzle_id="bookshelf_puzzle",
        name="书架谜题",
        description="书架上的书似乎可以按特定顺序排列。按照：红、蓝、绿、黄 的顺序排列。",
        correct_sequence=["red", "blue", "green", "yellow"],
        hint="看看墙上的四幅画的颜色顺序..."
    ),
    "candle_combination": CombinationPuzzle(
        puzzle_id="candle_combination",
        name="蜡烛与火柴",
        description="需要点燃蜡烛才能看清黑暗中的东西。",
        required_item1="candle",
        required_item2="matches",
        result_item_id="lit_candle",
        hint="火柴可以点燃蜡烛。"
    ),
    "clock_repair": CombinationPuzzle(
        puzzle_id="clock_repair",
        name="修复时钟",
        description="古老的时钟缺少零件，需要修复才能知道时间。",
        required_item1="clock_hand",
        required_item2="small_gear",
        result_item_id="working_clock",
        hint="时钟指针需要齿轮才能转动。"
    ),
    "secret_door_key": ItemRequiredPuzzle(
        puzzle_id="secret_door_key",
        name="秘密房间门锁",
        description="书架后的秘密房间门被锁住了，需要找到钥匙。",
        required_item_id="old_key",
        hint="也许在馆长的办公室里能找到钥匙。"
    ),
    "final_door_lock": PasswordPuzzle(
        puzzle_id="final_door_lock",
        name="时间之门",
        description="通往时间维度的大门，需要输入正确的咒语。",
        correct_password="守护者",
        hint="密信中提到了进入时间之门的条件。"
    ),
    "read_secret_letter": ItemRequiredPuzzle(
        puzzle_id="read_secret_letter",
        name="解密密信",
        description="密信需要特殊方法才能阅读。",
        required_item_id="magnifying_glass",
        hint="用放大镜仔细观察密信，也许能发现隐藏的文字。"
    )
}
