import os
import sys
import time
import random

try:
    import msvcrt  # чтение клавиш на Windows
except ImportError:
    print("Эта версия работает на Windows (нужен модуль msvcrt).")
    sys.exit(1)

WIDTH, HEIGHT = 40, 20
TOTAL_LEVELS = 5
MAX_HEALTH = 5
MAX_MONSTERS = 3

player_x, player_y = 1, 1
potions = 0
health = MAX_HEALTH
has_key = False
under_player = '.'
level = 1

monster_x = [0] * MAX_MONSTERS
monster_y = [0] * MAX_MONSTERS
monster_alive = [False] * MAX_MONSTERS
monster_count = 0

move_delay = 6
tick_counter = 0

message = ""
message_timer = 0

game_map = [['.'] * WIDTH for _ in range(HEIGHT)]


def show_message(text, duration=10):
    global message, message_timer
    message = text
    message_timer = duration


def alive_count():
    return sum(1 for i in range(monster_count) if monster_alive[i])


def health_bar():
    return '\u2665' * health + '\u2661' * (MAX_HEALTH - health)


def draw_map():
    os.system('cls')
    print("=== ВЕРСИЯ PYTHON ===")
    for row in game_map:
        print(''.join(row))
    print(f"Уровень: {level} из {TOTAL_LEVELS} | Монстров осталось: {alive_count()}")
    print(f"Здоровье: {health}/{MAX_HEALTH} {health_bar()} | Аптечки про запас: {potions} | Ключ: {'есть' if has_key else 'нет'}")
    print("WASD — движение | E — подобрать | ПРОБЕЛ — удар мечом | H — выпить аптечку | X — выход")
    if message_timer > 0:
        print(f">>> {message} <<<")
        globals()['message_timer'] = message_timer - 1


def place_item(item):
    while True:
        cx = random.randint(1, WIDTH - 2)
        cy = random.randint(1, HEIGHT - 2)
        if game_map[cy][cx] == '.':
            game_map[cy][cx] = item
            return


def spawn_monsters():
    global monster_count
    if level <= 2:
        monster_count = 1
    elif level <= 4:
        monster_count = 2
    else:
        monster_count = 3

    for i in range(monster_count):
        monster_alive[i] = True
        while True:
            cx = random.randint(1, WIDTH - 2)
            cy = random.randint(1, HEIGHT - 2)
            if game_map[cy][cx] == '.' and abs(cx - player_x) + abs(cy - player_y) > 8:
                monster_x[i] = cx
                monster_y[i] = cy
                game_map[cy][cx] = 'M'
                break


def set_monster_speed():
    global move_delay, tick_counter
    move_delay = {1: 6, 2: 5, 3: 4, 4: 3, 5: 2}[level]
    tick_counter = 0


def move_monsters():
    global health
    for i in range(monster_count):
        if not monster_alive[i]:
            continue

        dist_x = player_x - monster_x[i]
        dist_y = player_y - monster_y[i]

        dx, dy = 0, 0
        if abs(dist_x) > abs(dist_y):
            dx = 1 if dist_x > 0 else -1
        else:
            dy = 1 if dist_y > 0 else -1

        nx, ny = monster_x[i] + dx, monster_y[i] + dy

        if game_map[ny][nx] not in ('.', '@'):
            nx, ny = monster_x[i], monster_y[i]
            if dist_x != 0:
                alt = monster_x[i] + (1 if dist_x > 0 else -1)
                if game_map[monster_y[i]][alt] in ('.', '@'):
                    nx = alt
            if nx == monster_x[i] and dist_y != 0:
                alt = monster_y[i] + (1 if dist_y > 0 else -1)
                if game_map[alt][monster_x[i]] in ('.', '@'):
                    ny = alt
            if nx == monster_x[i] and ny == monster_y[i]:
                continue

        if game_map[ny][nx] == '@':
            health -= 1
            show_message(f"МОНСТР УКУСИЛ ТЕБЯ! Здоровье: {health}/{MAX_HEALTH}")
            if health <= 0:
                os.system('cls')
                print("\n  R.I.P.")
                print(f"  Тебя поймали на уровне {level}.\n")
                sys.exit(0)
            continue

        game_map[monster_y[i]][monster_x[i]] = '.'
        monster_x[i], monster_y[i] = nx, ny
        game_map[ny][nx] = 'M'


def pick_potion():
    if health < MAX_HEALTH:
        globals()['health'] = health + 1
        show_message(f"Аптечка! +1 хп. Здоровье: {health}/{MAX_HEALTH}")
    else:
        globals()['potions'] = potions + 1
        show_message(f"Здоровье полное — аптечка в запас (сейчас: {potions}). Выпить на H.")


def generate_level():
    global player_x, player_y, has_key, under_player
    player_x, player_y = 1, 1
    has_key = False
    under_player = '.'

    for i in range(HEIGHT):
        for j in range(WIDTH):
            if i in (0, HEIGHT - 1) or j in (0, WIDTH - 1):
                game_map[i][j] = '#'
            else:
                game_map[i][j] = '.'

    for _ in range(random.randint(1, 3)):
        place_item('+')
    place_item('K')

    set_monster_speed()
    spawn_monsters()

    side = random.randint(0, 3)
    if side == 0:
        game_map[0][random.randint(2, WIDTH - 3)] = 'D'
    elif side == 1:
        game_map[HEIGHT - 1][random.randint(2, WIDTH - 3)] = 'D'
    elif side == 2:
        game_map[random.randint(2, HEIGHT - 3)][0] = 'D'
    else:
        game_map[random.randint(2, HEIGHT - 3)][WIDTH - 1] = 'D'

    game_map[player_y][player_x] = '@'
    draw_map()


def show_win_screen():
    os.system('cls')
    print("""
  ##   #  # ##### #   #  ##### #   #  ###  #   #
 #  #  #  #   #   #   #  #     #   # #   # #   #
#    # #  #   #   #   #  #     #   # #   # #   #
###### #  #   #   #   #  ####  #   # #   # #   #
#    # #  #   #    # #   #      # #  #   #  # #
#    # #  #   #     #    #       #    ###    #
""")
    print("=============================================")
    print(f"  Ты прошёл все {TOTAL_LEVELS} полей и вырвался на свободу!")
    print(f"  Здоровье: {health}/{MAX_HEALTH} | Аптечек в запасе: {potions}")
    print("=============================================")


def key_pressed(ch):
    """Проверка нажатой клавиши: возвращает True один раз за нажатие."""
    if msvcrt.kbhit():
        key = msvcrt.getch()
        if key in (b'\xe0', b'\x00'):  # спец-клавиши (стрелки) — пропускаем
            msvcrt.getch()
            return False
        return key.lower() == ch.encode('utf-8').lower()
    return False


def space_pressed():
    if msvcrt.kbhit():
        key = msvcrt.getch()
        if key in (b'\xe0', b'\x00'):
            msvcrt.getch()
            return False
        return key == b' '
    return False


def x_pressed():
    if msvcrt.kbhit():
        key = msvcrt.getch()
        if key in (b'\xe0', b'\x00'):
            msvcrt.getch()
            return False
        return key.lower() in (b'x', b'\x1b')  # X или Esc
    return False


DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]


def main():
    global player_x, player_y, under_player, level, health, tick_counter
    random.seed()
    generate_level()

    while True:
        if x_pressed():
            break

        moved = False

        # ----- движение -----
        nx, ny = player_x, player_y
        if key_pressed('w'):
            ny = player_y - 1
        elif key_pressed('s'):
            ny = player_y + 1
        elif key_pressed('a'):
            nx = player_x - 1
        elif key_pressed('d'):
            nx = player_x + 1

        if (nx, ny) != (player_x, player_y) and 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
            target = game_map[ny][nx]

            if target == 'D' and not has_key:
                show_message("Дверь заперта! Нужен золотой ключ.")
                draw_map()
                time.sleep(0.7)
            elif target == 'D' and has_key:
                if level == TOTAL_LEVELS:
                    show_win_screen()
                    return
                globals()['level'] = level + 1
                if health < MAX_HEALTH:
                    globals()['health'] = health + 1
                show_message(f"Дверь открыта! Уровень {level} из {TOTAL_LEVELS}!")
                time.sleep(1.2)
                generate_level()
                continue
            elif target in ('#', 'M'):
                pass
            else:
                game_map[player_y][player_x] = under_player
                player_x, player_y = nx, ny
                under_player = game_map[player_y][player_x]
                game_map[player_y][player_x] = '@'
                moved = True
                draw_map()

        # ----- монстры ходят по своему таймеру -----
        if moved or not (key_pressed('w') or key_pressed('s') or key_pressed('a') or key_pressed('d')):
            tick_counter += 1
            if tick_counter >= move_delay:
                tick_counter = 0
                move_monsters()
                draw_map()

        # ----- удар мечом (ПРОБЕЛ) -----
        if space_pressed():
            hit = False
            for i in range(monster_count):
                if hit:
                    break
                if not monster_alive[i]:
                    continue
                for dx, dy in DIRS:
                    if monster_x[i] == player_x + dx and monster_y[i] == player_y + dy:
                        monster_alive[i] = False
                        game_map[monster_y[i]][monster_x[i]] = '.'
                        hit = True
                        show_message("МОНСТР ПОВЕРЖЕН!")
                        break
            if not hit:
                show_message("Меч свистит по воздуху — рядом никого.")
            time.sleep(0.2)
            draw_map()

        # ----- подбор (E) -----
        if key_pressed('e'):
            if under_player == '+':
                under_player = '.'
                pick_potion()
            elif under_player == 'K':
                globals()['has_key'] = True
                under_player = '.'
                show_message("ЗОЛОТОЙ КЛЮЧ у тебя! Найди дверь!")
            else:
                found = None
                for dx, dy in DIRS:
                    c = game_map[player_y + dy][player_x + dx]
                    if c in ('+', 'K'):
                        found = (c, dx, dy)
                        break
                if found:
                    c, dx, dy = found
                    game_map[player_y + dy][player_x + dx] = '.'
                    if c == '+':
                        pick_potion()
                    else:
                        globals()['has_key'] = True
                        show_message("Подобрал золотой ключ рядом! Найди дверь!")
                else:
                    show_message("Здесь нечего поднимать.")
            draw_map()
            time.sleep(0.3)

        # ----- выпить аптечку из запаса (H) -----
        if key_pressed('h'):
            if potions > 0 and health < MAX_HEALTH:
                globals()['potions'] = potions - 1
                globals()['health'] = health + 1
                show_message(f"Глотнул аптечку! Здоровье: {health}/{MAX_HEALTH}")
            elif potions > 0:
                show_message("Здоровье и так полное!")
            else:
                show_message("Аптечек в запасе нет!")
            draw_map()
            time.sleep(0.3)

        time.sleep(0.1)

    os.system('cls')
    print(f"Игра окончена. Ты остановился на уровне {level} из {TOTAL_LEVELS}")


if __name__ == '__main__':
    main()
