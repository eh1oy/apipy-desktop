import asyncio
import os
import json
import zlib
import requests
import flet as ft
from datetime import datetime
import sys

# ----------------------------------------------------------------------
# === УТИЛИТЫ =========================================================
# ----------------------------------------------------------------------
def calculate_crc32(file_path):
    crc32_hash = 0
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                crc32_hash = zlib.crc32(chunk, crc32_hash)
    except Exception as e:
        print(f"Ошибка при вычислении CRC32 для {file_path}: {e}")
        return None
    return str(crc32_hash & 0xFFFFFFFF)

def format_size(bytes_size):
    if bytes_size == 0:
        return "0 B"
    size_name = ["B", "KB", "MB", "GB"]
    i = 0
    while bytes_size >= 1024 and i < len(size_name) - 1:
        bytes_size /= 1024.0
        i += 1
    return f"{bytes_size:.2f} {size_name[i]}"

# ----------------------------------------------------------------------
# === КОНСОЛЬНЫЙ РЕЖИМ (-nogui) — ТВОЯ ВЕРСИЯ 4.0 ======================
# ----------------------------------------------------------------------
try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLORAMA_AVAILABLE = True
except ImportError:
    print("colorama не установлен. Установите: pip install colorama")
    COLORAMA_AVAILABLE = False

def print_green(text):
    if COLORAMA_AVAILABLE:
        print(Fore.GREEN + text)
    else:
        print(text)

def print_red(text):
    if COLORAMA_AVAILABLE:
        print(Fore.RED + text)
    else:
        print(text)

def create_api_json_console(folder_path, save_path, start_date):
    if not os.path.exists(folder_path):
        print_red("Ошибка: указанная папка не существует.")
        return
    files_info = []
    counter = start_date
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            path = os.path.relpath(root, folder_path).replace("\\", "/")
            crc32_hash = calculate_crc32(file_path)
            if crc32_hash is None:
                continue
            if path == ".": path = ""
            else: path += "/"
            file_info = {
                "date": counter,
                "hash": crc32_hash,
                "name": file,
                "path": path,
                "size": os.path.getsize(file_path)
            }
            files_info.append(file_info)
            counter += 1
            print(f"[+] Хеширую: {file} → {crc32_hash}")
    try:
        with open(save_path, 'w', encoding='utf-8') as outfile:
            json.dump(files_info, outfile, indent=4, ensure_ascii=False)
        print_green(f"api.json создан: {save_path}")
    except Exception as e:
        print_red(f"Ошибка при сохранении api.json: {e}")

def download_file(url, path, user_agent):
    try:
        headers = {'User-Agent': user_agent} if user_agent else {}
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            for data in response.iter_content(chunk_size=8192):
                f.write(data)
        print(f"Файл загружен: {path}")
    except requests.exceptions.HTTPError as err:
        print_red(f"Ошибка HTTP: {err}")
    except Exception as e:
        print_red(f"Ошибка при загрузке файла: {e}")

def download_json_console(json_url, download_folder, web_host_url, user_agent):
    try:
        headers = {'User-Agent': user_agent} if user_agent else {}
        response = requests.get(json_url, headers=headers)
        response.raise_for_status()
        json_data = response.json()
        for file_info in json_data:
            name = file_info['name']
            path = file_info['path']
            full_path = os.path.join(download_folder, path, name)
            remote_file_url = f"{web_host_url.rstrip('/')}/{path}{name}"
            download_file(remote_file_url, full_path, user_agent)
    except requests.exceptions.HTTPError as err:
        print_red(f"Ошибка HTTP: {err}")
    except json.JSONDecodeError as e:
        print_red(f"Ошибка при декодировании JSON: {e}")
    except Exception as e:
        print_red(f"Ошибка при загрузке JSON: {e}")

def display_done_message():
    done_message = [
        "████████████████████████",
        "█ █",
        "█ Готово █",
        "█ █",
        "████████████████████████"
    ]
    for line in done_message:
        print_green(line)

def run_console():
    print_green(r"""
  ______ _ _ __ ______ __
 | ____| | | /_ |/ __ \ \ / /
 | |__ | |__| || | | | \ \_/ /
 | __| | __ || | | | |\ /
 | |____| | | || | |__| | | |
 |______|_| |_||_|\____/ |_|
""")
    print(Style.RESET_ALL if COLORAMA_AVAILABLE else "")
    print("Добро пожаловать! Версия программы 5.0. Создал EH1OY (eh1oy.rf.gd)")
    print("")
    print("Выберите действие (1 или 2):")
    print("1 - Для создания api.json")
    print("2 - Для скачивания файлов по api.json")
    action = input("Выберите (1 или 2): ")

    if action == '1':
        folder_path = input("Введите путь к папке для создания api.json (Пример: E:/cache): ")
        save_path = input("Введите путь для сохранения api.json (Пример: E:/cache/api.json): ")
        start_date_input = input("Введите начальное значение для поля date (Пример: 4): ")
        start_date = int(start_date_input) if start_date_input.strip().isdigit() else 0
        create_api_json_console(folder_path, save_path, start_date)

    elif action == '2':
        json_url = input("Введите URL к JSON-файлу (Пример: https://example.com/api.json): ")
        web_host_url = input("Введите URL веб-хостинга для загрузки файлов (Пример: https://example.com/): ")
        download_folder = input("Введите путь к папке для загрузки (Пример: E:/output): ")
        user_agent = input("Введите User-Agent (или оставьте пустым): ")
        download_json_console(json_url, download_folder, web_host_url, user_agent)
    else:
        print_red("Некорректный ввод. Пожалуйста, выберите 1 или 2.")

    display_done_message()
    input("Нажмите Enter, чтобы выйти.")

# ----------------------------------------------------------------------
# === ПРОВЕРКА РЕЖИМА ==================================================
# ----------------------------------------------------------------------
if "-nogui" in sys.argv:
    run_console()
    sys.exit(0)

# ----------------------------------------------------------------------
# === GUI =============================================================
# ----------------------------------------------------------------------
async def create_api_json_gui(folder_path, save_path, start_date,
                              progress, status, page, log_list):
    if not folder_path or not os.path.isdir(folder_path):
        await log("Ошибка: укажите корректную папку.", log_list, page)
        status.value = "Ошибка"
        page.update()
        return
    files_info = []
    counter = start_date
    all_files = [os.path.join(r, f) for r, _, fs in os.walk(folder_path) for f in fs]
    progress.max = len(all_files)
    progress.value = 0
    await log(f"Начинаю обработку {len(all_files)} файл(ов)...", log_list, page)
    for i, fp in enumerate(all_files):
        rel = os.path.relpath(os.path.dirname(fp), folder_path).replace("\\", "/")
        rel = "" if rel == "." else rel + "/"
        crc = calculate_crc32(fp)
        if crc is None:
            continue
        files_info.append({
            "date": counter,
            "hash": crc,
            "name": os.path.basename(fp),
            "path": rel,
            "size": os.path.getsize(fp)
        })
        counter += 1
        progress.value = i + 1
        status.value = f"Обработано {i+1}/{len(all_files)}"
        await log(f"Хеширую: {os.path.basename(fp)} → {crc}", log_list, page)
        await asyncio.sleep(0)
        page.update()
    try:
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(files_info, f, indent=4, ensure_ascii=False)
        await log(f"api.json сохранён: {save_path}", log_list, page)
        status.value = "Готово!"
    except Exception as e:
        await log(f"Ошибка: {e}", log_list, page)
        status.value = "Ошибка"
    page.update()

async def download_json_gui(json_url, download_folder, web_host_url, user_agent,
                            progress, status, page, log_list,
                            pause_event, stop_event):
    try:
        headers = {"User-Agent": user_agent} if user_agent else {}
        await log(f"Получаю список с {json_url}...", log_list, page)
        resp = requests.get(json_url, headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if not data:
            await log("Список пуст — ничего не загружаем.", log_list, page)
            status.value = "Пусто"
            page.update()
            return
        progress.max = len(data)
        progress.value = 0
        await log(f"Загружаю {len(data)} файл(ов)...", log_list, page)
        current_line = None
        start_time = None
        for i, it in enumerate(data):
            if stop_event.is_set():
                await log("Скачивание остановлено пользователем.", log_list, page)
                return

            name, path = it["name"], it["path"]
            url = f"{web_host_url.rstrip('/')}/{path}{name}"
            local = os.path.join(download_folder, path, name)
            os.makedirs(os.path.dirname(local), exist_ok=True)

            line = ft.Text("", size=13, color=ft.Colors.ON_SURFACE)
            log_list.controls.append(line)
            current_line = line
            start_time = datetime.now()
            line.value = f"Скачиваю: {name}"
            page.update()

            r = requests.get(url, headers=headers, stream=True, timeout=60)
            r.raise_for_status()
            total_size = int(r.headers.get('content-length', 0))
            downloaded = 0
            last_update = datetime.now()
            last_bytes = 0

            with open(local, "wb") as f:
                for chunk in r.iter_content(8192):
                    if not chunk:
                        continue
                    if stop_event.is_set():
                        await log(f"Остановлено: {name}", log_list, page)
                        return
                    if not pause_event.is_set():
                        await pause_event.wait()

                    f.write(chunk)
                    downloaded += len(chunk)
                    now = datetime.now()
                    if (now - last_update).total_seconds() >= 0.4 or downloaded == total_size:
                        elapsed = (now - last_update).total_seconds() or 0.001
                        speed = (downloaded - last_bytes) / elapsed / (1024 * 1024)
                        last_bytes = downloaded
                        last_update = now
                        if speed > 0 and downloaded < total_size:
                            eta = (total_size - downloaded) / (speed * 1024 * 1024)
                            eta_str = (f"{int(eta // 60):02d}m {int(eta % 60):02d}s"
                                       if eta >= 60 else f"{int(eta)}s")
                        else:
                            eta_str = "—"
                        size_str = (f"{format_size(downloaded)} / {format_size(total_size)}"
                                    if total_size else format_size(downloaded))
                        percent = (f"{(downloaded / total_size) * 100:.1f}%"
                                   if total_size else "0.0%")
                        speed_str = f"{speed:.2f} MB/s"
                        current_line.value = (
                            f"└─ {name} → {size_str} | {speed_str} | ETA: {eta_str} | {percent}"
                        )
                        page.update()
                        await asyncio.sleep(0)

            total_time = (datetime.now() - start_time).total_seconds()
            avg_speed = downloaded / total_time / (1024 * 1024) if total_time else 0
            current_line.value = (
                f"Готово {name} — {format_size(downloaded)} "
                f"за {total_time:.1f}s ({avg_speed:.2f} MB/s)"
            )
            current_line.color = ft.Colors.GREEN
            progress.value = i + 1
            status.value = f"Загружено {i+1}/{len(data)}"
            page.update()

        await log("Все файлы успешно загружены!", log_list, page)
        status.value = "Готово!"
    except Exception as e:
        await log(f"Ошибка: {e}", log_list, page)
        status.value = "Ошибка"
    finally:
        page.update()

async def log(message: str, log_list: ft.ListView, page: ft.Page):
    ts = datetime.now().strftime("%H:%M:%S")
    line = ft.Text(f"[{ts}] {message}", size=13,
                   color=ft.Colors.OUTLINE, italic=True)
    log_list.controls.append(line)
    page.update()
    await asyncio.sleep(0)

def main(page: ft.Page):
    page.title = "apipy"
    page.window_width = 900
    page.window_height = 720
    page.padding = 30
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    dark = (page.platform_brightness == ft.Brightness.DARK
            if hasattr(page, "platform_brightness") else True)
    page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT

    def toggle_theme(e):
        page.theme_mode = (ft.ThemeMode.LIGHT if page.theme_mode == ft.ThemeMode.DARK
                           else ft.ThemeMode.DARK)
        theme_btn.text = "Светлая тема" if page.theme_mode == ft.ThemeMode.DARK else "Тёмная тема"
        theme_btn.icon = ft.Icons.LIGHT_MODE if page.theme_mode == ft.ThemeMode.DARK else ft.Icons.DARK_MODE
        page.update()

    theme_btn = ft.TextButton(
        "Тёмная тема" if dark else "Светлая тема",
        icon=ft.Icons.DARK_MODE if dark else ft.Icons.LIGHT_MODE,
        on_click=toggle_theme,
        style=ft.ButtonStyle(
            color=ft.Colors.ON_SURFACE,
            padding=ft.padding.symmetric(horizontal=16, vertical=8),
            shape=ft.RoundedRectangleBorder(radius=20),
        )
    )

    page.add(
        ft.Column([
            ft.Text("apipy", size=36, weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER),
            ft.Text("Версия 5.0", size=14, color=ft.Colors.OUTLINE,
                    text_align=ft.TextAlign.CENTER),
            ft.Container(theme_btn, alignment=ft.alignment.center,
                         padding=ft.padding.only(top=10))
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

    action = ft.Dropdown(
        options=[
            ft.dropdown.Option("Создать api.json"),
            ft.dropdown.Option("Скачать файлы по api.json"),
        ],
        value="Создать api.json",
        width=500,
        content_padding=15,
        text_style=ft.TextStyle(size=16),
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12,
    )

    page.add(
        ft.Container(
            action,
            padding=ft.padding.only(bottom=20),
            border_radius=12,
            bgcolor=ft.Colors.with_opacity(0.03, ft.Colors.SURFACE),
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )
    )

    folder_tf = ft.TextField(
        label="Папка с файлами", read_only=True, width=500, height=56,
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12,
        expand=True,
        suffix=ft.IconButton(icon=ft.Icons.FOLDER_OPEN, icon_size=20,
                             tooltip="Выбрать папку", width=48, height=48)
    )

    save_tf = ft.TextField(
        label="Путь для api.json", read_only=True, width=500, height=56,
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12,
        expand=True,
        suffix=ft.IconButton(icon=ft.Icons.SAVE, icon_size=20,
                             tooltip="Сохранить как...", width=48, height=48)
    )

    date_tf = ft.TextField(
        label="Начальное значение date", value="4", width=500, height=56,
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12
    )

    create_panel = ft.Column([
        ft.Container(ft.Text("Создание api.json", size=18, weight=ft.FontWeight.BOLD),
                     padding=ft.padding.only(bottom=10)),
        folder_tf, save_tf, date_tf
    ], spacing=15)

    json_tf = ft.TextField(
        label="URL к api.json", width=500, height=56,
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12
    )

    host_tf = ft.TextField(
        label="Хост", width=500, height=56,
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12
    )

    down_tf = ft.TextField(
        label="Папка назначения", read_only=True, width=500, height=56, expand=True,
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12,
        suffix=ft.IconButton(icon=ft.Icons.FOLDER_OPEN, icon_size=20,
                             tooltip="Выбрать папку", width=48, height=48)
    )

    ua_tf = ft.TextField(
        label="User-Agent (опционально)", width=500, height=56,
        border=ft.InputBorder.OUTLINE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=12
    )

    download_panel = ft.Column([
        ft.Container(ft.Text("Скачивание файлов", size=18, weight=ft.FontWeight.BOLD),
                     padding=ft.padding.only(bottom=10)),
        json_tf, host_tf, down_tf, ua_tf
    ], spacing=15, visible=False)

    def on_action(e):
        if start_btn.disabled: return
        create_panel.visible = action.value == "Создать api.json"
        download_panel.visible = not create_panel.visible
        page.update()

    action.on_change = on_action

    start_btn = ft.FilledButton(
        "Запустить", width=500, height=56,
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.PRIMARY_CONTAINER,
            color=ft.Colors.ON_PRIMARY_CONTAINER,
            shape=ft.RoundedRectangleBorder(radius=14)
        )
    )

    pause_btn = ft.FilledButton("Пауза", visible=False, width=120)
    stop_btn = ft.FilledButton("Стоп", visible=False, width=120,
                               style=ft.ButtonStyle(bgcolor=ft.Colors.ERROR_CONTAINER))

    control_row = ft.Row([pause_btn, stop_btn], spacing=10)

    progress = ft.ProgressBar(width=500, visible=False)
    status = ft.Text("Готов к работе", size=16, text_align=ft.TextAlign.CENTER)

    log_list = ft.ListView(expand=True, auto_scroll=True, spacing=2)
    ts = datetime.now().strftime("%H:%M:%S")
    log_list.controls.append(
        ft.Text(f"[{ts}] Добро пожаловать в apipy", size=13,
                color=ft.Colors.OUTLINE, italic=True)
    )

    clear_btn = ft.TextButton(
        "Очистить лог", icon=ft.Icons.CLEAR_ALL,
        style=ft.ButtonStyle(color=ft.Colors.ERROR),
        on_click=lambda e: (
            log_list.controls.clear(),
            log_list.controls.append(
                ft.Text(f"[{datetime.now().strftime('%H:%M:%S')}] Лог очищен", size=13,
                        color=ft.Colors.OUTLINE, italic=True)
            ),
            page.update()
        )
    )

    def pick_folder(e, tf):
        def on_result(res):
            if res and res.path:
                tf.value = res.path
                tf.update()
        dlg = ft.FilePicker(on_result=on_result)
        page.overlay.append(dlg)
        page.update()
        dlg.get_directory_path()

    def pick_save(e):
        def on_result(res):
            if res and res.path:
                save_tf.value = res.path
                save_tf.update()
        dlg = ft.FilePicker(on_result=on_result)
        page.overlay.append(dlg)
        page.update()
        dlg.save_file(file_name="api.json", allowed_extensions=["json"])

    folder_tf.suffix.on_click = lambda e: pick_folder(e, folder_tf)
    save_tf.suffix.on_click = pick_save
    down_tf.suffix.on_click = lambda e: pick_folder(e, down_tf)

    pause_event = asyncio.Event()
    stop_event = asyncio.Event()
    download_task = None

    def toggle_pause(e):
        if pause_event.is_set():
            pause_event.clear()
            pause_btn.text = "Возобновить"
        else:
            pause_event.set()
            pause_btn.text = "Пауза"
        page.update()

    def stop_download(e):
        stop_event.set()
        if download_task:
            download_task.cancel()
        start_btn.disabled = False
        action.disabled = False
        progress.visible = False
        pause_btn.visible = False
        stop_btn.visible = False
        status.value = "Остановлено"
        page.update()

    pause_btn.on_click = toggle_pause
    stop_btn.on_click = stop_download

    async def on_start(e):
        nonlocal download_task
        if start_btn.disabled:
            return

        pause_event.set()
        stop_event.clear()
        pause_btn.text = "Пауза"

        start_btn.disabled = True
        action.disabled = True
        progress.visible = True
        pause_btn.visible = action.value != "Создать api.json"
        stop_btn.visible = action.value != "Создать api.json"
        status.value = "Идёт..."
        await log("Запуск операции...", log_list, page)
        page.update()

        try:
            if action.value == "Создать api.json":
                await create_api_json_gui(
                    folder_tf.value, save_tf.value,
                    int(date_tf.value or 0), progress, status, page, log_list
                )
            else:
                download_task = asyncio.create_task(
                    download_json_gui(
                        json_tf.value, down_tf.value, host_tf.value, ua_tf.value,
                        progress, status, page, log_list,
                        pause_event, stop_event
                    )
                )
                await download_task
        except asyncio.CancelledError:
            pass
        except Exception as ex:
            await log(f"Критическая ошибка: {ex}", log_list, page)
            status.value = "Ошибка"
        finally:
            start_btn.disabled = False
            action.disabled = False
            progress.visible = False
            pause_btn.visible = False
            stop_btn.visible = False
            if not stop_event.is_set():
                status.value = "Готово!"
            page.update()

    start_btn.on_click = on_start

    page.add(
        create_panel, download_panel,
        ft.Divider(height=30, thickness=1),
        start_btn,
        ft.Container(control_row, alignment=ft.alignment.center, padding=ft.padding.only(top=10)),
        progress, status,
        ft.Container(
            ft.Column([
                ft.Row([clear_btn], alignment=ft.MainAxisAlignment.END),
                log_list
            ], spacing=5),
            border=ft.border.all(1, ft.Colors.OUTLINE),
            padding=ft.padding.all(12),
            border_radius=12,
            expand=True,
            bgcolor=ft.Colors.with_opacity(0.05, ft.Colors.SURFACE),
        )
    )

ft.app(target=main)