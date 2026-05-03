class DialogueNode:
    def __init__(self, node_id, text, speaker="", choices=None, game_flags=None, next_node=None):
        self.id = node_id
        self.text = text
        self.speaker = speaker
        self.choices = choices or []
        self.game_flags = game_flags or {}
        self.next_node = next_node

    def add_choice(self, choice_text, target_node_id, required_flag=None, required_item=None, set_flag=None):
        self.choices.append({
            "text": choice_text,
            "target": target_node_id,
            "required_flag": required_flag,
            "required_item": required_item,
            "set_flag": set_flag
        })

    def get_available_choices(self, game_state):
        available = []
        game_flags = game_state.get("game_flags", {})
        inventory = game_state.get("inventory")

        for choice in self.choices:
            can_choose = True

            if choice.get("required_flag"):
                if not game_flags.get(choice["required_flag"]):
                    can_choose = False

            if choice.get("required_item"):
                if inventory and not inventory.has_item(choice["required_item"]):
                    can_choose = False

            if can_choose:
                available.append(choice)

        return available


class DialogueManager:
    def __init__(self):
        self.dialogues = {}
        self.current_node_id = None
        self.start_node_id = None

    def add_node(self, node):
        self.dialogues[node.id] = node

    def start_dialogue(self, start_node_id):
        if start_node_id in self.dialogues:
            self.start_node_id = start_node_id
            self.current_node_id = start_node_id
            return self.dialogues[start_node_id]
        return None

    def get_current_node(self):
        if self.current_node_id:
            return self.dialogues.get(self.current_node_id)
        return None

    def make_choice(self, choice_index, game_state):
        node = self.get_current_node()
        if not node:
            return None

        available_choices = node.get_available_choices(game_state)
        if 0 <= choice_index < len(available_choices):
            choice = available_choices[choice_index]

            if choice.get("set_flag"):
                game_flags = game_state.get("game_flags", {})
                game_flags[choice["set_flag"]] = True
                game_state["game_flags"] = game_flags

            if choice.get("target"):
                self.current_node_id = choice["target"]
                return self.dialogues.get(choice["target"])
        return None

    def advance(self, game_state):
        node = self.get_current_node()
        if not node:
            return None

        if node.next_node:
            if node.game_flags:
                game_flags = game_state.get("game_flags", {})
                game_flags.update(node.game_flags)
                game_state["game_flags"] = game_flags

            self.current_node_id = node.next_node
            return self.dialogues.get(node.next_node)
        return None

    def is_at_end(self):
        node = self.get_current_node()
        if not node:
            return True
        return len(node.choices) == 0 and node.next_node is None


def create_intro_dialogue():
    manager = DialogueManager()

    node1 = DialogueNode(
        node_id="intro_1",
        text="你是一名私家侦探，在一个阴雨连绵的下午收到了一封神秘的信件。",
        speaker="",
        next_node="intro_2"
    )
    manager.add_node(node1)

    node2 = DialogueNode(
        node_id="intro_2",
        text="信中写道：'尊敬的侦探先生，城市图书馆的馆长在三天前神秘失踪了。警方调查无果，但我相信这背后有更神秘的原因。请您务必帮助我们找到馆长。酬劳从优。'",
        speaker="神秘信件",
        next_node="intro_3"
    )
    manager.add_node(node2)

    node3 = DialogueNode(
        node_id="intro_3",
        text="你决定接受这个委托。第二天早晨，你来到了那座古老的图书馆前...",
        speaker="",
        next_node="intro_4"
    )
    manager.add_node(node3)

    node4 = DialogueNode(
        node_id="intro_4",
        text="图书馆看起来比你想象的更加古老和神秘。厚重的橡木大门紧锁着，门上有一个古老的数字密码锁。",
        speaker=""
    )
    node4.add_choice("尝试打开门", "puzzle_door")
    node4.add_choice("先四处看看", "intro_look_around")
    manager.add_node(node4)

    node5 = DialogueNode(
        node_id="intro_look_around",
        text="你仔细观察周围环境。在门垫下发现了一张撕裂的纸条。",
        speaker="",
        next_node="intro_6",
        game_flags={"found_torn_paper": True}
    )
    manager.add_node(node5)

    node6 = DialogueNode(
        node_id="intro_6",
        text="纸条上写着：'密码是图书馆建立年份的后三位...'",
        speaker="撕裂的纸条",
        next_node="intro_4"
    )
    manager.add_node(node6)

    return manager


def create_clock_dialogue():
    manager = DialogueManager()

    node1 = DialogueNode(
        node_id="clock_1",
        text="大厅西侧立着一面巨大的古老时钟。但时钟已经停止转动了，指针不见了。",
        speaker=""
    )
    node1.add_choice("仔细检查时钟", "clock_check")
    node1.add_choice("先记住这个发现，稍后再来", "clock_leave")
    manager.add_node(node1)

    node2 = DialogueNode(
        node_id="clock_check",
        text="你仔细检查时钟，发现时钟底座有一个小抽屉。",
        speaker="",
        next_node="clock_2a"
    )
    manager.add_node(node2)

    node2a = DialogueNode(
        node_id="clock_2a",
        text="抽屉里有一些东西：一个小齿轮，还有一张便签。",
        speaker="",
        next_node="clock_3",
        game_flags={"found_clock_gear": True, "found_clock_note": True}
    )
    manager.add_node(node2a)

    node3 = DialogueNode(
        node_id="clock_3",
        text="便签上写着：'时钟需要指针和齿轮才能运转。修复后，它会告诉你正确的时间——那个重要的时刻。'",
        speaker="便签",
        next_node="clock_4"
    )
    manager.add_node(node3)

    node4 = DialogueNode(
        node_id="clock_4",
        text="（提示：如果你有时钟指针和小齿轮，可以尝试组合它们来修复时钟。）",
        speaker=""
    )
    manager.add_node(node4)

    node5 = DialogueNode(
        node_id="clock_leave",
        text="你决定稍后再来调查时钟。",
        speaker=""
    )
    manager.add_node(node5)

    return manager


def create_diary_dialogue():
    manager = DialogueManager()

    node1 = DialogueNode(
        node_id="diary_1",
        text="馆长的日记摊开在桌面上。最后几页的内容引起了你的注意...",
        speaker=""
    )
    node1.add_choice("阅读日记", "diary_read")
    node1.add_choice("先检查其他物品", "diary_leave")
    manager.add_node(node1)

    node2 = DialogueNode(
        node_id="diary_read",
        text="4月28日：我终于破解了古籍中的密码。时间之门真的存在！",
        speaker="馆长日记",
        next_node="diary_2a"
    )
    manager.add_node(node2)

    node2a = DialogueNode(
        node_id="diary_2a",
        text="4月30日：我找到了入口，就在书架区后面。但我需要正确的咒语才能通过时间之门。",
        speaker="馆长日记",
        next_node="diary_3"
    )
    manager.add_node(node2a)

    node3 = DialogueNode(
        node_id="diary_3",
        text="5月1日：密信中说，只有'真心守护者'才能安全通过。但我已经等不及了...",
        speaker="馆长日记",
        next_node="diary_4",
        game_flags={"read_diary": True}
    )
    manager.add_node(node3)

    node4 = DialogueNode(
        node_id="diary_4",
        text="日记在这里中断了。最后一页的日期是5月2日，但只有一行字：'我去了时间之门。如果我没有回来，请记住...'",
        speaker="",
        game_flags={"found_diary_page": True}
    )
    manager.add_node(node4)

    node5 = DialogueNode(
        node_id="diary_leave",
        text="你决定稍后再读日记。",
        speaker=""
    )
    manager.add_node(node5)

    return manager


def create_files_dialogue():
    manager = DialogueManager()

    node1 = DialogueNode(
        node_id="files_1",
        text="办公桌上堆满了文件。大部分是图书馆的日常管理记录，但有一些文件引起了你的注意...",
        speaker=""
    )
    node1.add_choice("查看旧档案", "files_old")
    node1.add_choice("查看借阅记录", "files_checkout")
    node1.add_choice("先查看其他物品", "files_leave")
    manager.add_node(node1)

    node2 = DialogueNode(
        node_id="files_old",
        text="你发现了一些关于图书馆历史的档案。图书馆建于187年...",
        speaker="",
        next_node="files_old_2",
        game_flags={"know_library_year": True}
    )
    manager.add_node(node2)

    node2a = DialogueNode(
        node_id="files_old_2",
        text="（提示：前门的密码锁可能需要三位数字...）",
        speaker=""
    )
    manager.add_node(node2a)

    node3 = DialogueNode(
        node_id="files_checkout",
        text="借阅记录显示，馆长最后借阅的是一本名为《时间图书馆的秘密》的古籍。",
        speaker="",
        next_node="files_checkout_2",
        game_flags={"know_mystery_book": True}
    )
    manager.add_node(node3)

    node3a = DialogueNode(
        node_id="files_checkout_2",
        text="记录还显示，这本书应该在书架区...",
        speaker=""
    )
    manager.add_node(node3a)

    node4 = DialogueNode(
        node_id="files_leave",
        text="你决定稍后再查看这些文件。",
        speaker=""
    )
    manager.add_node(node4)

    return manager


def create_final_dialogue():
    manager = DialogueManager()

    node1 = DialogueNode(
        node_id="final_1",
        text="时间之门就在眼前。你看到馆长被困在时间的夹缝中，他看起来既苍老又年轻，仿佛同时存在于多个时间点。",
        speaker=""
    )
    node1.add_choice("尝试用咒语解救馆长", "final_try_save", required_flag="know_password")
    node1.add_choice("强行进入时间之门", "final_rush")
    node1.add_choice("先仔细观察周围", "final_look")
    manager.add_node(node1)

    node2 = DialogueNode(
        node_id="final_try_save",
        text="你大声念出密信中提到的咒语：'守护者！'",
        speaker="",
        next_node="final_try_save_2",
        game_flags={"used_correct_password": True}
    )
    manager.add_node(node2)

    node2a = DialogueNode(
        node_id="final_try_save_2",
        text="时间之门缓缓打开，一道温暖的光芒照耀在馆长身上。他开始恢复正常，时间的束缚被解除了！",
        speaker="",
        next_node="ending_good"
    )
    manager.add_node(node2a)

    node3 = DialogueNode(
        node_id="final_rush",
        text="你决定不等了，直接冲入时间之门！",
        speaker="",
        next_node="final_rush_2",
        game_flags={"rushed_in": True}
    )
    manager.add_node(node3)

    node3a = DialogueNode(
        node_id="final_rush_2",
        text="没有正确的咒语保护，你和馆长都被卷入了时间的漩涡。你们永远被困在了时间的夹缝中...",
        speaker="",
        next_node="ending_bad"
    )
    manager.add_node(node3a)

    node4 = DialogueNode(
        node_id="final_look",
        text="你仔细观察周围，发现门旁有一块刻字的石板。",
        speaker="",
        next_node="final_look_2"
    )
    manager.add_node(node4)

    node4a = DialogueNode(
        node_id="final_look_2",
        text="石板上写着：'唯有真心守护者，方能解除时间之锁。咒语：守护者'",
        speaker="石板",
        next_node="final_1",
        game_flags={"know_password": True}
    )
    manager.add_node(node4a)

    return manager


ALL_DIALOGUES = {
    "intro": create_intro_dialogue,
    "clock_dialogue": create_clock_dialogue,
    "diary_dialogue": create_diary_dialogue,
    "files_dialogue": create_files_dialogue,
    "final_dialogue": create_final_dialogue
}
