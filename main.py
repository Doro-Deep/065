import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import *
from scenes import create_all_scenes, SceneType
from inventory import Inventory, ALL_ITEMS
from puzzles import PuzzleManager, ALL_PUZZLES
from save_load import SaveManager
from story import ALL_DIALOGUES


class GameState:
    def __init__(self):
        self.scene_manager = create_all_scenes()
        self.inventory = Inventory()
        self.puzzle_manager = PuzzleManager()
        self.save_manager = SaveManager(SAVE_FILE)
        self.game_flags = {}
        self.visited_scenes = []
        self.discovered_clues = []
        self.current_dialogue = None
        self.current_puzzle = None
        self.typing_text = ""
        self.typing_index = 0
        self.typing_timer = 0
        self.sequence_input = []
        self.message = ""
        self.message_timer = 0

        for puzzle_id, puzzle in ALL_PUZZLES.items():
            self.puzzle_manager.add_puzzle(puzzle)

        self.scene_manager.change_scene("title")

    def show_message(self, text):
        self.message = text
        self.message_timer = 120

    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer <= 0:
                self.message = ""

        if self.typing_text and self.typing_index < len(self.typing_text):
            self.typing_timer += 1
            if self.typing_timer >= TEXT_DELAY:
                self.typing_timer = 0
                self.typing_index += 1

    def start_typing(self, text):
        self.typing_text = text
        self.typing_index = 0
        self.typing_timer = 0

    def skip_typing(self):
        if self.typing_text:
            self.typing_index = len(self.typing_text)

    def is_typing_complete(self):
        if not self.typing_text:
            return True
        return self.typing_index >= len(self.typing_text)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.fonts = {}
        self._load_fonts()
        self.game_state = GameState()
        self.running = True
        self.show_inventory = False
        self.show_puzzle = False
        self.puzzle_input = ""
        self.hovered_button = None
        self.buttons = []

    def _load_fonts(self):
        print("\n" + "=" * 75)
        print("【字体系统初始化 - 智能检测】")
        print("=" * 75)

        pygame.font.init()

        font_loaded = False
        selected_font_name = None
        using_chinese_font = False

        current_dir = os.path.dirname(os.path.abspath(__file__))
        print(f"\n📂 游戏目录: {current_dir}")

        print("\n【步骤1】智能扫描游戏目录下的所有字体文件")
        print("-" * 75)

        all_font_files = []

        for ext in ['*.ttf', '*.ttc', '*.otf']:
            pattern = os.path.join(current_dir, ext)
            try:
                import glob
                found = glob.glob(pattern)
                all_font_files.extend(found)
                if found:
                    print(f"  发现 {len(found)} 个 {ext} 文件")
            except Exception as e:
                print(f"  搜索 {ext} 时出错: {e}")

        font_files_to_check = [
            "msyh.ttc", "msyh.ttf", "微软雅黑.ttc", "微软雅黑.ttf",
            "simhei.ttf", "simhei.ttc", "黑体.ttf", "黑体.ttc",
            "simsun.ttc", "simsun.ttf", "宋体.ttc", "宋体.ttf",
            "simkai.ttf", "simkai.ttc", "楷体.ttf", "楷体.ttc",
            "SourceHanSansCN-Regular.ttf", "SourceHanSansCN-Regular.otf",
            "NotoSansSC-Regular.ttf", "NotoSansSC-Regular.otf",
            "wqy-microhei.ttc", "wqy-zenhei.ttc",
            "arialuni.ttf", "Arial Unicode.ttf",
        ]

        font_files_to_check = [f.lower() for f in font_files_to_check]

        found_in_dir = []
        for font_file in all_font_files:
            basename = os.path.basename(font_file).lower()
            if basename in font_files_to_check:
                found_in_dir.append(font_file)
                print(f"  ✅ 找到候选字体: {os.path.basename(font_file)}")

        for font_path in found_in_dir:
            try:
                font_file = os.path.basename(font_path)
                print(f"\n  🔍 尝试加载: {font_file}")

                test_font = pygame.font.Font(font_path, 32)

                test_chars = ["中", "文", "测", "试", "你", "好", "世", "界"]
                all_supported = True
                for char in test_chars:
                    try:
                        metrics = test_font.metrics(char)
                        if not metrics or metrics[0] is None:
                            all_supported = False
                            break
                    except:
                        all_supported = False
                        break

                test_text = "中文测试"
                test_surface = test_font.render(test_text, True, WHITE)

                if test_surface and all_supported:
                    self.fonts["large"] = pygame.font.Font(font_path, FONT_SIZE_LARGE)
                    self.fonts["medium"] = pygame.font.Font(font_path, FONT_SIZE_MEDIUM)
                    self.fonts["small"] = pygame.font.Font(font_path, FONT_SIZE_SMALL)
                    self.fonts["tiny"] = pygame.font.Font(font_path, FONT_SIZE_TINY)

                    selected_font_name = font_file
                    font_loaded = True
                    using_chinese_font = True
                    print(f"  🎉 成功！从文件加载中文字体: {font_file}")
                    break
                else:
                    print(f"  ⚠️  字体可能不支持中文，跳过")
            except Exception as e:
                print(f"  ❌ 加载失败: {type(e).__name__}: {e}")
                continue

        if not font_loaded:
            print("\n【步骤2】尝试从系统字体目录复制（仅适用于 Windows）")
            print("-" * 75)

            windows_font_dirs = [
                "C:\\Windows\\Fonts",
                os.path.expandvars("%SystemRoot%\\Fonts"),
            ]

            system_fonts_to_try = [
                "msyh.ttc", "msyh.ttf",
                "simhei.ttf", "simhei.ttc",
                "simsun.ttc", "simsun.ttf",
            ]

            copied = False
            for font_dir in windows_font_dirs:
                if os.path.exists(font_dir):
                    print(f"  检查系统字体目录: {font_dir}")
                    for font_name in system_fonts_to_try:
                        src_path = os.path.join(font_dir, font_name)
                        if os.path.exists(src_path):
                            dst_path = os.path.join(current_dir, font_name)
                            try:
                                import shutil
                                print(f"  📋 复制系统字体: {font_name} -> 游戏目录")
                                shutil.copy2(src_path, dst_path)

                                test_font = pygame.font.Font(dst_path, 32)
                                test_surface = test_font.render("中文测试", True, WHITE)

                                if test_surface:
                                    self.fonts["large"] = pygame.font.Font(dst_path, FONT_SIZE_LARGE)
                                    self.fonts["medium"] = pygame.font.Font(dst_path, FONT_SIZE_MEDIUM)
                                    self.fonts["small"] = pygame.font.Font(dst_path, FONT_SIZE_SMALL)
                                    self.fonts["tiny"] = pygame.font.Font(dst_path, FONT_SIZE_TINY)

                                    selected_font_name = font_name
                                    font_loaded = True
                                    using_chinese_font = True
                                    copied = True
                                    print(f"  🎉 成功！已复制并加载系统字体: {font_name}")
                                    break
                            except Exception as e:
                                print(f"  ❌ 复制失败: {type(e).__name__}: {e}")
                                continue
                    if copied:
                        break

        if not font_loaded:
            print("\n【步骤3】尝试加载系统字体（SysFont）")
            print("-" * 75)

            CHINESE_FONT_NAMES = [
                "simhei", "microsoftyahei", "msyh",
                "simsun", "simkai", "stkaiti",
                "microsoftjhenghei", "pmingliu",
            ]

            for font_name in CHINESE_FONT_NAMES:
                try:
                    print(f"  🔍 尝试系统字体: {font_name}... ", end="")

                    test_font = pygame.font.SysFont(font_name, 32)

                    if test_font:
                        test_text = "中文测试"
                        test_surface = test_font.render(test_text, True, WHITE)

                        test_chars = ["中", "文", "测", "试"]
                        all_supported = True
                        for char in test_chars:
                            try:
                                metrics = test_font.metrics(char)
                                if not metrics or metrics[0] is None:
                                    all_supported = False
                                    break
                            except:
                                all_supported = False
                                break

                        if test_surface and all_supported:
                            self.fonts["large"] = pygame.font.SysFont(font_name, FONT_SIZE_LARGE)
                            self.fonts["medium"] = pygame.font.SysFont(font_name, FONT_SIZE_MEDIUM)
                            self.fonts["small"] = pygame.font.SysFont(font_name, FONT_SIZE_SMALL)
                            self.fonts["tiny"] = pygame.font.SysFont(font_name, FONT_SIZE_TINY)

                            selected_font_name = font_name
                            font_loaded = True
                            using_chinese_font = True
                            print("✅ 成功！")
                            break
                        else:
                            print("⚠️  可能不支持中文")
                    else:
                        print("❌ 加载失败")
                except Exception as e:
                    print(f"❌ 异常: {type(e).__name__}")
                    continue

        if not font_loaded:
            print("\n【步骤4】使用默认字体（最后后备方案）")
            print("-" * 75)
            print("  ⚠️  警告：默认字体不支持中文，中文将显示为方框（□□□）")
            print("")
            print("  📌 【立即解决方案】")
            print("  " + "=" * 60)
            print("")
            print("  方法1：从 Windows 系统复制字体（推荐，30秒完成）")
            print("  ------------------------------------------------------------")
            print("  1. 打开文件资源管理器")
            print("  2. 进入: C:\\Windows\\Fonts")
            print("  3. 找到以下文件之一：")
            print("     - msyh.ttc （微软雅黑，推荐）")
            print("     - simhei.ttf （黑体）")
            print("     - simsun.ttc （宋体）")
            print("  4. 右键点击 -> 复制")
            print(f"  5. 粘贴到游戏目录: {current_dir}")
            print("  6. 重新运行游戏")
            print("")
            print("  方法2：下载开源中文字体")
            print("  ------------------------------------------------------------")
            print("  推荐下载（免费可商用）：")
            print("  - 思源黑体 (Source Han Sans)")
            print("  - 思源宋体 (Source Han Serif)")
            print("  - 站酷高端黑")
            print("  - 文泉驿微米黑")
            print("")
            print("  下载地址：")
            print("  - GitHub: https://github.com/adobe-fonts/source-han-sans")
            print("  - 或搜索: \"思源黑体 ttf 下载\"")
            print("")
            print("  方法3：在你自己的 Windows 电脑上运行")
            print("  ------------------------------------------------------------")
            print("  Windows 10/11 默认都有微软雅黑字体")
            print("  直接复制整个游戏文件夹到你的电脑运行即可")
            print("")
            print("  " + "=" * 60)

            try:
                self.fonts["large"] = pygame.font.Font(None, FONT_SIZE_LARGE)
                self.fonts["medium"] = pygame.font.Font(None, FONT_SIZE_MEDIUM)
                self.fonts["small"] = pygame.font.Font(None, FONT_SIZE_SMALL)
                self.fonts["tiny"] = pygame.font.Font(None, FONT_SIZE_TINY)

                selected_font_name = "Pygame 默认字体"
                font_loaded = True
                using_chinese_font = False
                print("  ✅ 默认字体加载成功（但不支持中文）")
            except Exception as e:
                print(f"  ❌ 默认字体也失败: {e}")

        if not font_loaded:
            print("\n❌【严重错误】无法加载任何字体！")
            print("请确保 Pygame 正确安装。")
            raise Exception("Font initialization failed completely")

        print("\n" + "=" * 75)
        print("【字体初始化完成】")
        print("=" * 75)
        print(f"  📝 使用字体: {selected_font_name}")

        if using_chinese_font:
            print(f"  ✅ 状态: 中文字体已加载，中文应该能正常显示")
            print(f"  🎮 现在可以开始游戏了！")
        else:
            print(f"  ❌ 状态: 使用默认字体，中文显示为方框")
            print(f"  📌 请按照上面的【方法1】操作，30秒即可解决！")
        print("=" * 75 + "\n")

    def draw_text(self, text, x, y, color=WHITE, font_size="medium", center=False):
        font = self.fonts.get(font_size, self.fonts["medium"])
        text_surface = font.render(str(text), True, color)
        text_rect = text_surface.get_rect()

        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)

        self.screen.blit(text_surface, text_rect)
        return text_rect

    def draw_button(self, text, x, y, width, height, button_id, color=BROWN, hover_color=GOLD):
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = (x <= mouse_pos[0] <= x + width) and (y <= mouse_pos[1] <= y + height)

        if is_hovered:
            self.hovered_button = button_id
            current_color = hover_color
            text_color = BLACK
        else:
            current_color = color
            text_color = WHITE

        button_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, current_color, button_rect)
        pygame.draw.rect(self.screen, GOLD, button_rect, 2)

        text_x = x + width // 2
        text_y = y + height // 2
        self.draw_text(text, text_x, text_y, text_color, "small", center=True)

        return button_rect

    def draw_text_box(self, text, x, y, width, height, color=DARK_BROWN):
        box_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, color, box_rect)
        pygame.draw.rect(self.screen, GOLD, box_rect, 2)

        if text:
            displayed_text = text[:self.game_state.typing_index] if not self.game_state.is_typing_complete() else text

            words = displayed_text.split(' ')
            lines = []
            current_line = ""

            for word in words:
                test_line = current_line + word + " "
                text_surface = self.fonts["small"].render(test_line, True, WHITE)

                if text_surface.get_width() > width - 40:
                    lines.append(current_line)
                    current_line = word + " "
                else:
                    current_line = test_line

            if current_line:
                lines.append(current_line)

            line_y = y + 20
            for line in lines:
                if line_y < y + height - 20:
                    self.draw_text(line, x + 20, line_y, WHITE, "small")
                    line_y += 35

        return box_rect

    def draw_title_screen(self):
        self.screen.fill(BLACK)

        self.draw_text("神秘图书馆失踪案", WINDOW_WIDTH // 2, 200, GOLD, "large", center=True)
        self.draw_text("一个文字冒险解谜游戏", WINDOW_WIDTH // 2, 280, WHITE, "medium", center=True)

        button_width = 300
        button_height = 60
        button_x = WINDOW_WIDTH // 2 - button_width // 2

        self.buttons = []

        new_game_rect = self.draw_button("开始新游戏", button_x, 400, button_width, button_height, "new_game")
        self.buttons.append(("new_game", new_game_rect))

        if self.game_state.save_manager.has_save():
            load_game_rect = self.draw_button("继续游戏", button_x, 480, button_width, button_height, "load_game")
            self.buttons.append(("load_game", load_game_rect))

        quit_rect = self.draw_button("退出游戏", button_x, 560, button_width, button_height, "quit")
        self.buttons.append(("quit", quit_rect))

    def draw_scene_screen(self):
        current_scene = self.game_state.scene_manager.get_current_scene()

        if current_scene is None:
            return

        self.screen.fill(DARK_GRAY)

        self.draw_text(current_scene.name, WINDOW_WIDTH // 2, 50, GOLD, "medium", center=True)

        scene_desc = current_scene.description
        if self.game_state.typing_text:
            displayed_text = self.game_state.typing_text[:self.game_state.typing_index]
        else:
            displayed_text = scene_desc

        self.draw_text_box(displayed_text, 50, 100, WINDOW_WIDTH - 100, 200, DARK_BROWN)

        y_offset = 350
        self.buttons = []

        if current_scene.interactions:
            self.draw_text("可交互对象：", 70, y_offset - 30, GOLD, "small")
            for name, interaction in current_scene.interactions.items():
                button_rect = self.draw_button(name, 70, y_offset, 350, 40, f"interaction_{name}")
                self.buttons.append((f"interaction_{name}", button_rect, name, interaction))
                y_offset += 50

        y_offset = 350
        exits = current_scene.get_available_exits(self.game_state.__dict__)
        if exits:
            self.draw_text("可前往的地点：", 500, y_offset - 30, GOLD, "small")
            for direction, target in exits.items():
                target_scene = self.game_state.scene_manager.get_scene(target)
                button_text = f"{direction}"
                if target_scene:
                    button_text = f"{direction} -> {target_scene.name}"
                button_rect = self.draw_button(button_text, 500, y_offset, 400, 40, f"exit_{direction}")
                self.buttons.append((f"exit_{direction}", button_rect, direction, target))
                y_offset += 50

        y_offset = 550
        available_items = []
        for item_data in current_scene.available_items:
            item_id = item_data["item_id"]
            condition_flag = item_data.get("condition_flag")

            if condition_flag and not self.game_state.game_flags.get(condition_flag):
                continue

            if not self.game_state.inventory.has_item(item_id):
                item = ALL_ITEMS.get(item_id)
                if item:
                    available_items.append(item)

        if available_items:
            self.draw_text("发现的物品：", 70, y_offset - 30, GOLD, "small")
            for item in available_items:
                button_rect = self.draw_button(f"拾取 {item.name}", 70, y_offset, 350, 40, f"pickup_{item.id}")
                self.buttons.append((f"pickup_{item.id}", button_rect, item))
                y_offset += 50

        self.buttons.append(("inventory", self.draw_button("物品栏 [I]", WINDOW_WIDTH - 200, 20, 180, 40, "inventory")))
        self.buttons.append(("save", self.draw_button("保存 [S]", 20, 20, 150, 40, "save")))

        if self.game_state.message:
            self.draw_text(self.game_state.message, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50, GREEN, "medium", center=True)

    def draw_dialogue_screen(self):
        current_node = self.game_state.current_dialogue.get_current_node() if self.game_state.current_dialogue else None

        if current_node is None:
            return

        self.screen.fill(DARK_GRAY)

        if current_node.speaker:
            self.draw_text(f"【{current_node.speaker}】", WINDOW_WIDTH // 2, 50, GOLD, "medium", center=True)

        displayed_text = current_node.text[:self.game_state.typing_index] if not self.game_state.is_typing_complete() else current_node.text
        self.draw_text_box(displayed_text, 50, 100, WINDOW_WIDTH - 100, 250, DARK_BROWN)

        y_offset = 400
        self.buttons = []

        choices = current_node.get_available_choices(self.game_state.__dict__)

        if choices:
            for i, choice in enumerate(choices):
                button_rect = self.draw_button(f"{i+1}. {choice['text']}", 70, y_offset, WINDOW_WIDTH - 140, 45, f"choice_{i}")
                self.buttons.append((f"choice_{i}", button_rect, i, choice))
                y_offset += 55
        else:
            if current_node.next_node or self.game_state.current_dialogue.is_at_end():
                button_rect = self.draw_button("继续 [空格/点击]", WINDOW_WIDTH // 2 - 200, y_offset, 400, 50, "continue")
                self.buttons.append(("continue", button_rect))

    def draw_puzzle_screen(self):
        puzzle = self.game_state.current_puzzle

        if puzzle is None:
            return

        self.screen.fill(DARK_GRAY)

        self.draw_text(f"谜题：{puzzle.name}", WINDOW_WIDTH // 2, 50, GOLD, "medium", center=True)

        self.draw_text_box(puzzle.description, 50, 100, WINDOW_WIDTH - 100, 150, DARK_BROWN)

        self.buttons = []

        if puzzle.puzzle_type == "number" or puzzle.puzzle_type == "password":
            input_box_rect = pygame.Rect(WINDOW_WIDTH // 2 - 200, 300, 400, 50)
            pygame.draw.rect(self.screen, WHITE, input_box_rect)
            pygame.draw.rect(self.screen, GOLD, input_box_rect, 2)

            display_text = self.puzzle_input if self.puzzle_input else "点击此处输入答案..."
            self.draw_text(display_text, input_box_rect.centerx, input_box_rect.centery,
                          BLACK if self.puzzle_input else GRAY, "small", center=True)
            self.buttons.append(("input_box", input_box_rect))

            confirm_rect = self.draw_button("确认答案", WINDOW_WIDTH // 2 - 150, 380, 300, 50, "confirm")
            self.buttons.append(("confirm", confirm_rect))

        elif puzzle.puzzle_type == "sequence":
            sequence_colors = ["red", "blue", "green", "yellow"]
            color_display = {
                "red": (255, 0, 0),
                "blue": (0, 0, 255),
                "green": (0, 255, 0),
                "yellow": (255, 255, 0)
            }
            color_names = {
                "red": "红色",
                "blue": "蓝色",
                "green": "绿色",
                "yellow": "黄色"
            }

            button_width = 150
            button_height = 50
            start_x = (WINDOW_WIDTH - len(sequence_colors) * (button_width + 20)) // 2

            for i, color in enumerate(sequence_colors):
                x = start_x + i * (button_width + 20)
                y = 300
                button_rect = pygame.Rect(x, y, button_width, button_height)
                pygame.draw.rect(self.screen, color_display[color], button_rect)
                pygame.draw.rect(self.screen, GOLD, button_rect, 2)
                self.draw_text(color_names[color], button_rect.centerx, button_rect.centery,
                              BLACK, "small", center=True)
                self.buttons.append((f"sequence_{color}", button_rect, color))

            current_input_display = " -> ".join([color_names.get(c, c) for c in self.game_state.sequence_input])
            if current_input_display:
                self.draw_text(f"当前输入: {current_input_display}", WINDOW_WIDTH // 2, 380, WHITE, "small", center=True)

            reset_rect = self.draw_button("重置", WINDOW_WIDTH // 2 - 200, 430, 180, 50, "reset_sequence")
            self.buttons.append(("reset_sequence", reset_rect))

            confirm_rect = self.draw_button("确认", WINDOW_WIDTH // 2 + 20, 430, 180, 50, "confirm_sequence")
            self.buttons.append(("confirm_sequence", confirm_rect))

        elif puzzle.puzzle_type == "item_required":
            required_item = ALL_ITEMS.get(puzzle.required_item_id)
            if required_item:
                if self.game_state.inventory.has_item(puzzle.required_item_id):
                    self.draw_text(f"你需要: {required_item.name}", WINDOW_WIDTH // 2, 300, GREEN, "medium", center=True)
                    use_rect = self.draw_button(f"使用 {required_item.name}", WINDOW_WIDTH // 2 - 150, 380, 300, 50, "use_item")
                    self.buttons.append(("use_item", use_rect))
                else:
                    self.draw_text(f"你需要: {required_item.name}", WINDOW_WIDTH // 2, 300, RED, "medium", center=True)
                    self.draw_text("你目前没有这个物品...", WINDOW_WIDTH // 2, 360, GRAY, "small", center=True)

        elif puzzle.puzzle_type == "combination":
            item1 = ALL_ITEMS.get(puzzle.required_item1)
            item2 = ALL_ITEMS.get(puzzle.required_item2)

            has_item1 = self.game_state.inventory.has_item(puzzle.required_item1)
            has_item2 = self.game_state.inventory.has_item(puzzle.required_item2)

            if item1 and item2:
                self.draw_text(f"需要: {item1.name} + {item2.name}", WINDOW_WIDTH // 2, 280, WHITE, "medium", center=True)

                status1 = "✓ 已获得" if has_item1 else "✗ 未获得"
                status2 = "✓ 已获得" if has_item2 else "✗ 未获得"

                self.draw_text(f"{item1.name}: {status1}", WINDOW_WIDTH // 2, 330, GREEN if has_item1 else RED, "small", center=True)
                self.draw_text(f"{item2.name}: {status2}", WINDOW_WIDTH // 2, 370, GREEN if has_item2 else RED, "small", center=True)

                if has_item1 and has_item2:
                    combine_rect = self.draw_button("组合物品", WINDOW_WIDTH // 2 - 150, 440, 300, 50, "combine")
                    self.buttons.append(("combine", combine_rect))

        if puzzle.hint:
            self.draw_text(f"提示: {puzzle.hint}", WINDOW_WIDTH // 2, 520, LIGHT_GRAY, "tiny", center=True)

        back_rect = self.draw_button("返回 [ESC]", 20, 20, 150, 40, "back")
        self.buttons.append(("back", back_rect))

        if self.game_state.message:
            self.draw_text(self.game_state.message, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50, GREEN, "medium", center=True)

    def draw_inventory_screen(self):
        self.screen.fill(DARK_GRAY)

        self.draw_text("物品栏", WINDOW_WIDTH // 2, 50, GOLD, "large", center=True)

        items = list(self.game_state.inventory.items.values())

        if not items:
            self.draw_text("物品栏为空", WINDOW_WIDTH // 2, 300, GRAY, "medium", center=True)
        else:
            cols = 3
            item_width = 280
            item_height = 150
            start_x = (WINDOW_WIDTH - cols * item_width) // 2
            start_y = 120

            self.buttons = []

            for i, item in enumerate(items):
                col = i % cols
                row = i // cols
                x = start_x + col * item_width
                y = start_y + row * (item_height + 20)

                is_selected = self.game_state.inventory.selected_item == item.id
                color = GOLD if is_selected else DARK_BROWN

                item_rect = pygame.Rect(x, y, item_width, item_height)
                pygame.draw.rect(self.screen, color, item_rect)
                pygame.draw.rect(self.screen, GOLD if is_selected else BROWN, item_rect, 2)

                self.draw_text(item.name, item_rect.centerx, y + 25, WHITE, "small", center=True)

                desc_lines = []
                max_width = item_width - 20
                current_line = ""

                for char in item.description:
                    test_line = current_line + char
                    text_surface = self.fonts["tiny"].render(test_line, True, WHITE)

                    if text_surface.get_width() > max_width:
                        if current_line:
                            desc_lines.append(current_line)
                        current_line = char
                    else:
                        current_line = test_line

                if current_line:
                    desc_lines.append(current_line)

                line_y = y + 55
                max_lines = 3
                available_height = item_height - 65

                for idx, line in enumerate(desc_lines[:max_lines]):
                    if idx == max_lines - 1 and len(desc_lines) > max_lines:
                        test_surface = self.fonts["tiny"].render(line, True, WHITE)
                        while test_surface.get_width() > max_width - 30:
                            line = line[:-1]
                            test_surface = self.fonts["tiny"].render(line + "...", True, WHITE)
                        line = line + "..."

                    if line_y < y + item_height - 10:
                        self.draw_text(line, x + 10, line_y, LIGHT_GRAY, "tiny")
                        line_y += 22

                self.buttons.append((f"item_{item.id}", item_rect, item))

            selected_item = self.game_state.inventory.get_selected_item()
            if selected_item:
                self.draw_text(f"已选择: {selected_item.name}", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 100, GOLD, "small", center=True)

        close_rect = self.draw_button("关闭 [I]", WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT - 60, 200, 50, "close_inventory")
        self.buttons.append(("close_inventory", close_rect))

    def draw_save_screen(self):
        self.screen.fill(DARK_GRAY)

        self.draw_text("游戏菜单", WINDOW_WIDTH // 2, 50, GOLD, "large", center=True)

        button_width = 300
        button_height = 60
        button_x = WINDOW_WIDTH // 2 - button_width // 2

        self.buttons = []

        save_rect = self.draw_button("保存游戏", button_x, 200, button_width, button_height, "save_game")
        self.buttons.append(("save_game", save_rect))

        load_rect = self.draw_button("读取存档", button_x, 280, button_width, button_height, "load_game")
        self.buttons.append(("load_game", load_rect))

        return_rect = self.draw_button("返回游戏", button_x, 360, button_width, button_height, "return")
        self.buttons.append(("return", return_rect))

        title_rect = self.draw_button("返回标题", button_x, 440, button_width, button_height, "title")
        self.buttons.append(("title", title_rect))

        if self.game_state.message:
            self.draw_text(self.game_state.message, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50, GREEN, "medium", center=True)

    def draw_ending_screen(self, ending_type):
        self.screen.fill(BLACK)

        current_scene = self.game_state.scene_manager.get_current_scene()

        if ending_type == "good":
            title_text = "完美结局"
            title_color = GOLD
        elif ending_type == "bad":
            title_text = "坏结局"
            title_color = RED
        else:
            title_text = "普通结局"
            title_color = WHITE

        self.draw_text(title_text, WINDOW_WIDTH // 2, 150, title_color, "large", center=True)

        if current_scene:
            self.draw_text_box(current_scene.description, 50, 250, WINDOW_WIDTH - 100, 200, DARK_BROWN)

        self.draw_text("感谢游玩《神秘图书馆失踪案》", WINDOW_WIDTH // 2, 500, WHITE, "medium", center=True)

        button_width = 250
        self.buttons = []
        title_rect = self.draw_button("返回标题", WINDOW_WIDTH // 2 - button_width // 2, 580, button_width, 60, "title")
        self.buttons.append(("title", title_rect))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_click()

            elif event.type == pygame.KEYDOWN:
                self.handle_key_press(event.key, event.unicode if hasattr(event, 'unicode') else '')

    def handle_click(self):
        mouse_pos = pygame.mouse.get_pos()

        current_scene = self.game_state.scene_manager.get_current_scene()
        if not current_scene:
            return

        scene_type = current_scene.scene_type

        if scene_type == SceneType.TITLE:
            self.handle_title_click(mouse_pos)
        elif scene_type in [SceneType.ENDING_GOOD, SceneType.ENDING_BAD, SceneType.ENDING_NEUTRAL]:
            self.handle_ending_click(mouse_pos)
        elif self.show_puzzle:
            self.handle_puzzle_click(mouse_pos)
        elif self.show_inventory:
            self.handle_inventory_click(mouse_pos)
        elif self.game_state.current_dialogue:
            self.handle_dialogue_click(mouse_pos)
        else:
            self.handle_scene_click(mouse_pos)

    def handle_title_click(self, mouse_pos):
        for button_data in self.buttons:
            if len(button_data) >= 2:
                button_id = button_data[0]
                button_rect = button_data[1]

                if button_rect.collidepoint(mouse_pos):
                    if button_id == "new_game":
                        self.game_state = GameState()
                        self.start_new_game()
                    elif button_id == "load_game":
                        self.load_game()
                    elif button_id == "quit":
                        self.running = False

    def handle_ending_click(self, mouse_pos):
        for button_data in self.buttons:
            button_id = button_data[0]
            button_rect = button_data[1]

            if button_rect.collidepoint(mouse_pos):
                if button_id == "title":
                    self.game_state = GameState()
                    self.game_state.scene_manager.change_scene("title")

    def handle_scene_click(self, mouse_pos):
        for button_data in self.buttons:
            if len(button_data) >= 2:
                button_id = button_data[0]
                button_rect = button_data[1]

                if button_rect.collidepoint(mouse_pos):
                    if button_id == "inventory":
                        self.show_inventory = True
                    elif button_id == "save":
                        scene_id = self.game_state.scene_manager.current_scene_id
                        game_state_data = {
                            "current_scene": scene_id,
                            "inventory": self.game_state.inventory,
                            "puzzles": self.game_state.puzzle_manager.to_dict(),
                            "game_flags": self.game_state.game_flags,
                            "visited_scenes": self.game_state.visited_scenes,
                            "discovered_clues": self.game_state.discovered_clues
                        }
                        success, message = self.game_state.save_manager.save_game(game_state_data)
                        self.game_state.show_message(message)

                    elif button_id.startswith("interaction_"):
                        if len(button_data) >= 4:
                            name = button_data[2]
                            interaction = button_data[3]
                            self.handle_interaction(name, interaction)

                    elif button_id.startswith("exit_"):
                        if len(button_data) >= 4:
                            direction = button_data[2]
                            target = button_data[3]
                            self.change_scene(target)

                    elif button_id.startswith("pickup_"):
                        if len(button_data) >= 3:
                            item = button_data[2]
                            if self.game_state.inventory.add_item(item):
                                self.game_state.show_message(f"获得了 {item.name}！")
                            else:
                                self.game_state.show_message("你已经拥有这个物品了。")

    def handle_interaction(self, name, interaction):
        interaction_type = interaction.get("type")
        data = interaction.get("data")

        if interaction_type == "puzzle":
            puzzle = self.game_state.puzzle_manager.get_puzzle(data)
            if puzzle:
                if puzzle.solved:
                    self.game_state.show_message("这个谜题已经解开了。")
                else:
                    self.game_state.current_puzzle = puzzle
                    self.show_puzzle = True
                    self.puzzle_input = ""
                    self.game_state.sequence_input = []

        elif interaction_type == "dialogue":
            if data in ALL_DIALOGUES:
                dialogue_creator = ALL_DIALOGUES[data]
                dialogue_manager = dialogue_creator()
                start_node = dialogue_manager.start_dialogue(list(dialogue_manager.dialogues.keys())[0])

                if start_node:
                    self.game_state.current_dialogue = dialogue_manager
                    self.game_state.start_typing(start_node.text)

    def change_scene(self, target_scene_id):
        success, message = self.game_state.scene_manager.change_scene(
            target_scene_id,
            self.game_state.__dict__
        )

        if success:
            target_scene = self.game_state.scene_manager.get_scene(target_scene_id)
            if target_scene:
                self.game_state.start_typing(target_scene.description)

                if target_scene.scene_type == SceneType.INTRO:
                    if "intro" in ALL_DIALOGUES:
                        dialogue_creator = ALL_DIALOGUES["intro"]
                        dialogue_manager = dialogue_creator()
                        start_node = dialogue_manager.start_dialogue(list(dialogue_manager.dialogues.keys())[0])
                        if start_node:
                            self.game_state.current_dialogue = dialogue_manager
                            self.game_state.start_typing(start_node.text)
        else:
            self.game_state.show_message(message)

    def handle_dialogue_click(self, mouse_pos):
        if not self.game_state.current_dialogue:
            return

        current_node = self.game_state.current_dialogue.get_current_node()
        if not current_node:
            return

        if not self.game_state.is_typing_complete():
            self.game_state.skip_typing()
            return

        for button_data in self.buttons:
            button_id = button_data[0]
            button_rect = button_data[1]

            if button_rect.collidepoint(mouse_pos):
                if button_id.startswith("choice_"):
                    if len(button_data) >= 4:
                        choice_index = button_data[2]
                        choice = button_data[3]

                        next_node = self.game_state.current_dialogue.make_choice(choice_index, self.game_state.__dict__)

                        if next_node:
                            if next_node.id == "ending_good":
                                self.game_state.scene_manager.change_scene("ending_good")
                                self.game_state.current_dialogue = None
                            elif next_node.id == "ending_bad":
                                self.game_state.scene_manager.change_scene("ending_bad")
                                self.game_state.current_dialogue = None
                            else:
                                self.game_state.start_typing(next_node.text)

                elif button_id == "continue":
                    if current_node.next_node:
                        next_node = self.game_state.current_dialogue.advance(self.game_state.__dict__)
                        if next_node:
                            self.game_state.start_typing(next_node.text)
                    elif self.game_state.current_dialogue.is_at_end():
                        self.game_state.current_dialogue = None

    def handle_puzzle_click(self, mouse_pos):
        if not self.game_state.current_puzzle:
            return

        puzzle = self.game_state.current_puzzle

        for button_data in self.buttons:
            button_id = button_data[0]
            button_rect = button_data[1]

            if button_rect.collidepoint(mouse_pos):
                if button_id == "back":
                    self.show_puzzle = False
                    self.game_state.current_puzzle = None
                    self.puzzle_input = ""
                    self.game_state.sequence_input = []

                elif button_id == "input_box":
                    pass

                elif button_id == "confirm":
                    if self.puzzle_input:
                        result = self.game_state.puzzle_manager.solve_puzzle(
                            puzzle.id,
                            answer=self.puzzle_input
                        )

                        if result is not None:
                            self.game_state.show_message("谜题解开了！")
                            self.show_puzzle = False
                            self.game_state.current_puzzle = None
                            self.puzzle_input = ""
                        else:
                            self.game_state.show_message("答案不正确，再试试看...")
                    else:
                        self.game_state.show_message("请先输入答案。")

                elif button_id.startswith("sequence_"):
                    if len(button_data) >= 3:
                        color = button_data[2]
                        if len(self.game_state.sequence_input) < 4:
                            self.game_state.sequence_input.append(color)

                elif button_id == "reset_sequence":
                    self.game_state.sequence_input = []

                elif button_id == "confirm_sequence":
                    if len(self.game_state.sequence_input) == 4:
                        result = self.game_state.puzzle_manager.solve_puzzle(
                            puzzle.id,
                            answer=self.game_state.sequence_input
                        )

                        if result is not None:
                            self.game_state.show_message("谜题解开了！")
                            self.show_puzzle = False
                            self.game_state.current_puzzle = None
                            self.game_state.sequence_input = []
                        else:
                            self.game_state.show_message("顺序不正确，再试试看...")
                            self.game_state.sequence_input = []
                    else:
                        self.game_state.show_message(f"请选择4个颜色（已选{len(self.game_state.sequence_input)}个）")

                elif button_id == "use_item":
                    result = self.game_state.puzzle_manager.solve_puzzle(
                        puzzle.id,
                        inventory=self.game_state.inventory
                    )

                    if result is not None:
                        self.game_state.show_message("谜题解开了！")
                        self.show_puzzle = False
                        self.game_state.current_puzzle = None
                    else:
                        self.game_state.show_message("无法使用该物品...")

                elif button_id == "combine":
                    result = self.game_state.puzzle_manager.solve_puzzle(
                        puzzle.id,
                        inventory=self.game_state.inventory
                    )

                    if result:
                        new_item = ALL_ITEMS.get(result)
                        if new_item:
                            self.game_state.inventory.add_item(new_item)
                            self.game_state.show_message(f"组合成功！获得了 {new_item.name}！")
                            self.show_puzzle = False
                            self.game_state.current_puzzle = None
                    else:
                        self.game_state.show_message("无法组合这些物品...")

    def handle_inventory_click(self, mouse_pos):
        for button_data in self.buttons:
            button_id = button_data[0]
            button_rect = button_data[1]

            if button_rect.collidepoint(mouse_pos):
                if button_id == "close_inventory":
                    self.show_inventory = False
                elif button_id.startswith("item_"):
                    if len(button_data) >= 3:
                        item = button_data[2]
                        if self.game_state.inventory.selected_item == item.id:
                            self.game_state.inventory.clear_selection()
                        else:
                            self.game_state.inventory.select_item(item.id)

    def handle_key_press(self, key, unicode_char=''):
        if key == pygame.K_ESCAPE:
            if self.show_puzzle:
                self.show_puzzle = False
                self.game_state.current_puzzle = None
            elif self.show_inventory:
                self.show_inventory = False
            elif self.game_state.current_dialogue:
                pass
            else:
                pass

        elif key == pygame.K_i:
            self.show_inventory = not self.show_inventory

        elif key == pygame.K_s:
            if not self.show_puzzle and not self.show_inventory and not self.game_state.current_dialogue:
                scene_id = self.game_state.scene_manager.current_scene_id
                game_state_data = {
                    "current_scene": scene_id,
                    "inventory": self.game_state.inventory,
                    "puzzles": self.game_state.puzzle_manager.to_dict(),
                    "game_flags": self.game_state.game_flags,
                    "visited_scenes": self.game_state.visited_scenes,
                    "discovered_clues": self.game_state.discovered_clues
                }
                success, message = self.game_state.save_manager.save_game(game_state_data)
                self.game_state.show_message(message)

        elif key == pygame.K_SPACE or key == pygame.K_RETURN:
            if self.game_state.current_dialogue:
                if not self.game_state.is_typing_complete():
                    self.game_state.skip_typing()
                else:
                    current_node = self.game_state.current_dialogue.get_current_node()
                    if current_node:
                        choices = current_node.get_available_choices(self.game_state.__dict__)
                        if not choices and (current_node.next_node or self.game_state.current_dialogue.is_at_end()):
                            if current_node.next_node:
                                next_node = self.game_state.current_dialogue.advance(self.game_state.__dict__)
                                if next_node:
                                    self.game_state.start_typing(next_node.text)
                            elif self.game_state.current_dialogue.is_at_end():
                                self.game_state.current_dialogue = None

        elif self.show_puzzle:
            puzzle = self.game_state.current_puzzle
            if puzzle and (puzzle.puzzle_type == "number" or puzzle.puzzle_type == "password"):
                if key == pygame.K_BACKSPACE:
                    self.puzzle_input = self.puzzle_input[:-1]
                elif key == pygame.K_RETURN:
                    pass
                else:
                    if unicode_char and len(unicode_char) == 1:
                        if puzzle.puzzle_type == "number":
                            if unicode_char.isdigit():
                                self.puzzle_input += unicode_char
                        else:
                            self.puzzle_input += unicode_char

    def start_new_game(self):
        self.game_state.scene_manager.change_scene("intro")
        intro_scene = self.game_state.scene_manager.get_scene("intro")
        if intro_scene:
            self.game_state.start_typing(intro_scene.description)

    def load_game(self):
        success, message, loaded_state = self.game_state.save_manager.load_game()

        if success and loaded_state:
            self.game_state.inventory = loaded_state.get("inventory", Inventory())

            puzzles_data = loaded_state.get("puzzles_data", {})
            self.game_state.puzzle_manager.from_dict(puzzles_data)

            self.game_state.game_flags = loaded_state.get("game_flags", {})
            self.game_state.visited_scenes = loaded_state.get("visited_scenes", [])
            self.game_state.discovered_clues = loaded_state.get("discovered_clues", [])

            current_scene_id = loaded_state.get("current_scene", "title")
            self.game_state.scene_manager.change_scene(current_scene_id)

            current_scene = self.game_state.scene_manager.get_current_scene()
            if current_scene:
                self.game_state.start_typing(current_scene.description)

            self.game_state.show_message(message)
        else:
            self.game_state.show_message(message)

    def update(self):
        self.game_state.update()

    def draw(self):
        current_scene = self.game_state.scene_manager.get_current_scene()

        if current_scene is None:
            self.screen.fill(BLACK)
            return

        scene_type = current_scene.scene_type

        if scene_type == SceneType.TITLE:
            self.draw_title_screen()
        elif scene_type == SceneType.ENDING_GOOD:
            self.draw_ending_screen("good")
        elif scene_type == SceneType.ENDING_BAD:
            self.draw_ending_screen("bad")
        elif scene_type == SceneType.ENDING_NEUTRAL:
            self.draw_ending_screen("neutral")
        elif self.show_puzzle:
            self.draw_puzzle_screen()
        elif self.show_inventory:
            self.draw_inventory_screen()
        elif self.game_state.current_dialogue:
            self.draw_dialogue_screen()
        else:
            self.draw_scene_screen()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
