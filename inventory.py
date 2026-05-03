class Item:
    def __init__(self, item_id, name, description, icon=None, usable=True, combination=None):
        self.id = item_id
        self.name = name
        self.description = description
        self.icon = icon
        self.usable = usable
        self.combination = combination or {}

    def combine_with(self, other_item_id):
        if other_item_id in self.combination:
            return self.combination[other_item_id]
        return None


class Inventory:
    def __init__(self):
        self.items = {}
        self.selected_item = None

    def add_item(self, item):
        if item.id not in self.items:
            self.items[item.id] = item
            return True
        return False

    def remove_item(self, item_id):
        if item_id in self.items:
            del self.items[item_id]
            if self.selected_item == item_id:
                self.selected_item = None
            return True
        return False

    def has_item(self, item_id):
        return item_id in self.items

    def get_item(self, item_id):
        return self.items.get(item_id)

    def select_item(self, item_id):
        if item_id in self.items:
            self.selected_item = item_id
            return True
        return False

    def get_selected_item(self):
        if self.selected_item:
            return self.items.get(self.selected_item)
        return None

    def clear_selection(self):
        self.selected_item = None

    def to_dict(self):
        item_ids = list(self.items.keys())
        return {
            "items": item_ids,
            "selected_item": self.selected_item
        }

    def from_dict(self, data, all_items_dict):
        self.items = {}
        for item_id in data.get("items", []):
            if item_id in all_items_dict:
                self.items[item_id] = all_items_dict[item_id]
        self.selected_item = data.get("selected_item")
        if self.selected_item not in self.items:
            self.selected_item = None


ALL_ITEMS = {
    "old_key": Item(
        item_id="old_key",
        name="生锈的钥匙",
        description="一把看起来很古老的钥匙，上面布满了锈迹。",
        usable=True
    ),
    "torn_paper": Item(
        item_id="torn_paper",
        name="撕裂的纸条",
        description="一张被撕裂的纸条，上面写着：'真相隐藏在书架后的秘密...'",
        usable=True
    ),
    "magnifying_glass": Item(
        item_id="magnifying_glass",
        name="放大镜",
        description="馆长的放大镜，也许能发现一些微小的线索。",
        usable=True
    ),
    "candle": Item(
        item_id="candle",
        name="蜡烛",
        description="一根未点燃的蜡烛，在黑暗中可能有用。",
        usable=True
    ),
    "matches": Item(
        item_id="matches",
        name="火柴",
        description="一盒火柴，可以用来点燃蜡烛。",
        usable=True,
        combination={"candle": "lit_candle"}
    ),
    "lit_candle": Item(
        item_id="lit_candle",
        name="点燃的蜡烛",
        description="蜡烛正在燃烧，发出温暖的光芒。",
        usable=True
    ),
    "library_card": Item(
        item_id="library_card",
        name="图书馆借阅卡",
        description="一张过期的借阅卡，持卡人是：李明，最后借阅日期：1987年5月3日。",
        usable=True
    ),
    "mystery_book": Item(
        item_id="mystery_book",
        name="神秘古籍",
        description="一本古老的书籍，封面上写着《时间图书馆的秘密》。",
        usable=True
    ),
    "golden_key": Item(
        item_id="golden_key",
        name="金色钥匙",
        description="一把闪闪发光的金色钥匙，看起来非常重要。",
        usable=True
    ),
    "diary_page": Item(
        item_id="diary_page",
        name="日记页",
        description="馆长日记的最后一页：'我终于发现了时间之门的秘密。如果我没有回来，请记住...'",
        usable=True
    ),
    "clock_hand": Item(
        item_id="clock_hand",
        name="时钟指针",
        description="从古老时钟上掉落的指针，似乎缺少了什么。",
        usable=True
    ),
    "small_gear": Item(
        item_id="small_gear",
        name="小齿轮",
        description="一个精密的小齿轮，可能是某种机械的一部分。",
        usable=True,
        combination={"clock_hand": "working_clock"}
    ),
    "working_clock": Item(
        item_id="working_clock",
        name="修复的时钟",
        description="修复后的时钟，指针指向3点15分。",
        usable=True
    ),
    "secret_letter": Item(
        item_id="secret_letter",
        name="密信",
        description="用特殊墨水书写的信件，需要特殊方法才能阅读。",
        usable=True
    ),
    "read_letter": Item(
        item_id="read_letter",
        name="解密的密信",
        description="密信内容：'时间之门在午夜开启，唯有真心守护者方可通过。馆长已前往，但他可能被困在时间的夹缝中...'",
        usable=True
    )
}
