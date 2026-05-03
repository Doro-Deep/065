import json
import os
from datetime import datetime
from inventory import Inventory, ALL_ITEMS
from puzzles import PuzzleManager, ALL_PUZZLES


class SaveManager:
    def __init__(self, save_file):
        self.save_file = save_file

    def save_game(self, game_state):
        save_data = {
            "save_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "current_scene": game_state.get("current_scene", "title"),
            "inventory": game_state.get("inventory", Inventory()).to_dict(),
            "puzzles": game_state.get("puzzles", {}),
            "game_flags": game_state.get("game_flags", {}),
            "current_dialogue_index": game_state.get("current_dialogue_index", 0),
            "visited_scenes": game_state.get("visited_scenes", []),
            "discovered_clues": game_state.get("discovered_clues", [])
        }

        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            return True, "游戏已保存！"
        except Exception as e:
            return False, f"保存失败: {str(e)}"

    def load_game(self):
        if not os.path.exists(self.save_file):
            return False, "没有找到存档文件！", None

        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)

            inventory = Inventory()
            inventory.from_dict(save_data.get("inventory", {}), ALL_ITEMS)

            puzzles_data = save_data.get("puzzles", {})

            game_state = {
                "current_scene": save_data.get("current_scene", "title"),
                "inventory": inventory,
                "puzzles_data": puzzles_data,
                "game_flags": save_data.get("game_flags", {}),
                "current_dialogue_index": save_data.get("current_dialogue_index", 0),
                "visited_scenes": save_data.get("visited_scenes", []),
                "discovered_clues": save_data.get("discovered_clues", [])
            }

            return True, f"成功读取存档！保存时间: {save_data.get('save_time', '未知')}", game_state
        except Exception as e:
            return False, f"读取存档失败: {str(e)}", None

    def has_save(self):
        return os.path.exists(self.save_file)

    def delete_save(self):
        if os.path.exists(self.save_file):
            try:
                os.remove(self.save_file)
                return True, "存档已删除！"
            except Exception as e:
                return False, f"删除存档失败: {str(e)}"
        return False, "没有存档文件！"

    def get_save_info(self):
        if not os.path.exists(self.save_file):
            return None

        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)

            return {
                "save_time": save_data.get("save_time", "未知"),
                "current_scene": save_data.get("current_scene", "title"),
                "inventory_items": len(save_data.get("inventory", {}).get("items", [])),
                "game_flags": save_data.get("game_flags", {})
            }
        except Exception:
            return None
