import pygame
import sys
import os

print("=" * 70)
print("Pygame 中文字体测试工具")
print("=" * 70)

pygame.init()

print("\n【阶段1】检查 Pygame 版本和字体系统状态")
print("-" * 70)
print(f"Pygame 版本: {pygame.version.ver}")
print(f"Python 版本: {sys.version}")

try:
    pygame.font.init()
    print("✓ pygame.font.init() 成功")
except Exception as e:
    print(f"✗ pygame.font.init() 失败: {e}")

print("\n【阶段2】测试默认字体")
print("-" * 70)

try:
    default_font = pygame.font.Font(None, 32)
    print("✓ 默认字体加载成功")

    test_text = "中文测试 ABC 123"
    test_surface = default_font.render(test_text, True, (255, 255, 255))

    print(f"  渲染文本: '{test_text}'")
    print(f"  渲染成功: {test_surface is not None}")
    print("  ⚠️  注意: 默认字体可能不支持中文，中文可能显示为方框")

except Exception as e:
    print(f"✗ 默认字体测试失败: {e}")

print("\n【阶段3】查找系统中的中文字体")
print("-" * 70)

chinese_font_names = [
    "simhei",
    "microsoftyahei",
    "msyh",
    "simsun",
    "simkai",
    "simli",
    "stkaiti",
    "stsong",
    "arialunicode",
    "mingliu",
    "pmingliu",
]

print("\n尝试查找常见中文字体...")

working_fonts = []

for font_name in chinese_font_names:
    print(f"\n测试字体: {font_name}")
    try:
        test_font = pygame.font.SysFont(font_name, 32)

        if test_font:
            test_text = "你好世界"
            try:
                test_surface = test_font.render(test_text, True, (255, 255, 255))

                if test_surface:
                    print(f"  ✓ 字体加载成功，能够渲染文本")

                    all_supported = True
                    for char in "你好世界中文测试":
                        try:
                            metrics = test_font.metrics(char)
                            if not metrics or metrics[0] is None:
                                all_supported = False
                                break
                        except:
                            all_supported = False
                            break

                    if all_supported:
                        print(f"  ✓ 字体支持中文字形！")
                        working_fonts.append(font_name)
                    else:
                        print(f"  ⚠️  字体可能不完整支持中文")

            except Exception as e:
                print(f"  ✗ 渲染测试失败: {e}")
        else:
            print(f"  ✗ 字体加载返回 None")

    except Exception as e:
        print(f"  ✗ 字体加载失败: {type(e).__name__}: {e}")

print("\n" + "=" * 70)
print("【测试结果总结】")
print("=" * 70)

if working_fonts:
    print(f"\n✓ 找到 {len(working_fonts)} 个可用的中文字体:")
    for font_name in working_fonts:
        print(f"  - {font_name}")

    print("\n【建议】")
    print(f"请在 main.py 的 _load_fonts 方法中使用以下字体之一:")
    for font_name in working_fonts:
        print(f"  pygame.font.SysFont('{font_name}', size)")
else:
    print("\n✗ 未能找到可用的中文字体。")
    print("\n【可能的原因】")
    print("1. 当前环境是沙盒环境，限制了访问系统字体")
    print("2. 系统中没有安装常见的中文字体")
    print("3. Pygame 版本与系统不兼容")

    print("\n【解决方案】")
    print("方案1: 在你自己的计算机上运行游戏（非沙盒环境）")
    print("方案2: 下载中文字体文件（.ttf/.otf），放在游戏目录下，然后直接加载:")
    print("        font = pygame.font.Font('msyh.ttf', 32)")
    print("方案3: 安装微软雅黑或宋体等中文字体到系统中")

print("\n" + "=" * 70)
pygame.quit()
print("测试完成！")
