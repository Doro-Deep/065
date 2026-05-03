from enum import Enum, auto


class SceneType(Enum):
    TITLE = auto()
    INTRO = auto()
    LIBRARY_ENTRANCE = auto()
    MAIN_HALL = auto()
    BOOKSHELF_AREA = auto()
    DIRECTOR_OFFICE = auto()
    SECRET_ROOM = auto()
    TIME_GATE = auto()
    ENDING_GOOD = auto()
    ENDING_BAD = auto()
    ENDING_NEUTRAL = auto()
    PUZZLE_SCREEN = auto()
    INVENTORY_SCREEN = auto()
    SAVE_LOAD_SCREEN = auto()


class Scene:
    def __init__(self, scene_id, name, description, scene_type):
        self.id = scene_id
        self.name = name
        self.description = description
        self.scene_type = scene_type
        self.connections = {}
        self.interactions = {}
        self.required_puzzles = []
        self.available_items = []
        self.dialogue_start = 0

    def add_connection(self, direction, target_scene_id, required_puzzle=None, required_item=None):
        self.connections[direction] = {
            "target": target_scene_id,
            "required_puzzle": required_puzzle,
            "required_item": required_item
        }

    def add_interaction(self, interaction_name, action_type, data):
        self.interactions[interaction_name] = {
            "type": action_type,
            "data": data
        }

    def add_required_puzzle(self, puzzle_id):
        if puzzle_id not in self.required_puzzles:
            self.required_puzzles.append(puzzle_id)

    def add_available_item(self, item_id, condition_flag=None):
        self.available_items.append({
            "item_id": item_id,
            "condition_flag": condition_flag
        })

    def can_enter(self, game_state):
        puzzle_manager = game_state.get("puzzle_manager")
        for puzzle_id in self.required_puzzles:
            if puzzle_manager and not puzzle_manager.is_solved(puzzle_id):
                return False
        return True

    def get_available_exits(self, game_state):
        available = {}
        puzzle_manager = game_state.get("puzzle_manager")
        inventory = game_state.get("inventory")

        for direction, connection in self.connections.items():
            can_go = True

            if connection.get("required_puzzle"):
                if puzzle_manager and not puzzle_manager.is_solved(connection["required_puzzle"]):
                    can_go = False

            if connection.get("required_item"):
                if inventory and not inventory.has_item(connection["required_item"]):
                    can_go = False

            if can_go:
                available[direction] = connection["target"]

        return available


class SceneManager:
    def __init__(self):
        self.scenes = {}
        self.current_scene_id = None

    def add_scene(self, scene):
        self.scenes[scene.id] = scene

    def get_scene(self, scene_id):
        return self.scenes.get(scene_id)

    def get_current_scene(self):
        if self.current_scene_id:
            return self.scenes.get(self.current_scene_id)
        return None

    def change_scene(self, scene_id, game_state=None):
        scene = self.scenes.get(scene_id)
        if scene:
            if game_state:
                if not scene.can_enter(game_state):
                    return False, "无法进入该区域，还有谜题未解开或缺少道具。"

                visited_scenes = game_state.get("visited_scenes", [])
                if scene_id not in visited_scenes:
                    visited_scenes.append(scene_id)
                    game_state["visited_scenes"] = visited_scenes

            self.current_scene_id = scene_id
            return True, f"进入了 {scene.name}"
        return False, "场景不存在。"

    def to_dict(self):
        return {
            "current_scene_id": self.current_scene_id
        }

    def from_dict(self, data):
        self.current_scene_id = data.get("current_scene_id")


def create_all_scenes():
    manager = SceneManager()

    title_scene = Scene(
        scene_id="title",
        name="标题",
        description="神秘图书馆失踪案",
        scene_type=SceneType.TITLE
    )
    manager.add_scene(title_scene)

    intro_scene = Scene(
        scene_id="intro",
        name="序章",
        description="你是一名侦探，收到了一封神秘的求助信。信中说，城市图书馆的馆长在三天前神秘失踪了。",
        scene_type=SceneType.INTRO
    )
    intro_scene.add_connection("继续", "library_entrance")
    manager.add_scene(intro_scene)

    library_entrance = Scene(
        scene_id="library_entrance",
        name="图书馆入口",
        description="你站在古老图书馆的入口前。厚重的木门紧锁着，门上有一个古老的数字密码锁。",
        scene_type=SceneType.LIBRARY_ENTRANCE
    )
    library_entrance.add_interaction("检查门锁", "puzzle", "front_door_lock")
    library_entrance.add_connection("进入图书馆", "main_hall", required_puzzle="front_door_lock")
    library_entrance.add_available_item("torn_paper")
    manager.add_scene(library_entrance)

    main_hall = Scene(
        scene_id="main_hall",
        name="图书馆大厅",
        description="图书馆大厅宽敞而昏暗。你看到：北边是通往书架区的走廊，东边是馆长办公室的门，西边是一面巨大的古钟。",
        scene_type=SceneType.MAIN_HALL
    )
    main_hall.add_connection("前往书架区", "bookshelf_area")
    main_hall.add_connection("前往馆长办公室", "director_office")
    main_hall.add_interaction("检查古钟", "dialogue", "clock_dialogue")
    main_hall.add_available_item("matches")
    main_hall.add_available_item("clock_hand")
    manager.add_scene(main_hall)

    bookshelf_area = Scene(
        scene_id="bookshelf_area",
        name="书架区",
        description="成排的书架高耸入云，大部分书籍都积满了灰尘。你注意到有一排书架似乎可以移动。",
        scene_type=SceneType.BOOKSHELF_AREA
    )
    bookshelf_area.add_connection("返回大厅", "main_hall")
    bookshelf_area.add_interaction("检查可移动书架", "puzzle", "bookshelf_puzzle")
    bookshelf_area.add_connection("进入秘密房间", "secret_room", required_puzzle="bookshelf_puzzle")
    bookshelf_area.add_available_item("candle")
    bookshelf_area.add_available_item("magnifying_glass")
    bookshelf_area.add_available_item("mystery_book")
    manager.add_scene(bookshelf_area)

    director_office = Scene(
        scene_id="director_office",
        name="馆长办公室",
        description="馆长的办公室虽然有些凌乱，但保存完好。桌上有一盏台灯、一些文件和一本打开的日记。",
        scene_type=SceneType.DIRECTOR_OFFICE
    )
    director_office.add_connection("返回大厅", "main_hall")
    director_office.add_interaction("阅读日记", "dialogue", "diary_dialogue")
    director_office.add_interaction("检查文件", "dialogue", "files_dialogue")
    director_office.add_available_item("old_key")
    director_office.add_available_item("library_card")
    director_office.add_available_item("diary_page")
    director_office.add_available_item("secret_letter")
    director_office.add_available_item("small_gear")
    manager.add_scene(director_office)

    secret_room = Scene(
        scene_id="secret_room",
        name="秘密房间",
        description="书架后隐藏着一个小小的秘密房间。房间中央有一扇奇怪的门，门上刻着奇异的符号。这扇门似乎通向另一个维度...",
        scene_type=SceneType.SECRET_ROOM
    )
    secret_room.add_connection("返回书架区", "bookshelf_area")
    secret_room.add_interaction("检查奇怪的门", "puzzle", "secret_door_key")
    secret_room.add_connection("进入时间之门", "time_gate", required_puzzle="secret_door_key")
    manager.add_scene(secret_room)

    time_gate = Scene(
        scene_id="time_gate",
        name="时间之门",
        description="门后是一个令人惊叹的空间。时间在这里似乎凝固了。你看到馆长被困在时间的夹缝中，正在等待救援。",
        scene_type=SceneType.TIME_GATE
    )
    time_gate.add_interaction("尝试解救馆长", "puzzle", "final_door_lock")
    time_gate.add_connection("返回秘密房间", "secret_room")
    manager.add_scene(time_gate)

    ending_good = Scene(
        scene_id="ending_good",
        name="完美结局",
        description="你成功解救了馆长！时间恢复了正常。馆长向你揭示了图书馆的全部秘密，并感谢你的帮助。",
        scene_type=SceneType.ENDING_GOOD
    )
    manager.add_scene(ending_good)

    ending_bad = Scene(
        scene_id="ending_bad",
        name="坏结局",
        description="你做出了错误的选择，时间之门关闭了。馆长永远被困在时间的夹缝中，而你也迷失在了图书馆的走廊里...",
        scene_type=SceneType.ENDING_BAD
    )
    manager.add_scene(ending_bad)

    ending_neutral = Scene(
        scene_id="ending_neutral",
        name="普通结局",
        description="你找到了馆长，但无法完全解开时间之谜。馆长虽然回来了，但失去了部分记忆。图书馆的秘密仍然是个谜...",
        scene_type=SceneType.ENDING_NEUTRAL
    )
    manager.add_scene(ending_neutral)

    return manager
