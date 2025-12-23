import base64
import io
import os
import time

import flet as ft
from PIL import Image, ImageFilter, ImageEnhance
from PIL import Image, ImageFilter, ImageEnhance


def main(page: ft.Page):
    page.title = "Photo Editor"
    page.window_width = None
    page.window_height = None
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT

    # Используем атрибуты страницы вместо nonlocal переменных
    page.current_image = None
    page.original_image = None

    # Создаем виджеты с улучшенным дизайном
    image_container = ft.Container(
        content=ft.Image(
            visible=False,
            width=400,
            height=400,
            fit=ft.ImageFit.CONTAIN,
            border_radius=15,
        ),
        width=450,
        height=450,
        alignment=ft.alignment.center,
        bgcolor=ft.colors.WHITE,
        border_radius=20,
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=15,
            color=ft.colors.BLACK54,
            offset=ft.Offset(0, 0),
        ),
        margin=ft.margin.symmetric(vertical=20),
    )

    status_text = ft.Text(
        "", size=16, color=ft.colors.GREY_700, weight=ft.FontWeight.W_500
    )

    def process_file(file_data, file_name):
        try:
            # Проверяем, что данные не пустые
            if not file_data or len(file_data) == 0:
                status_text.value = "Ошибка: файл пустой"
                page.update()
                return

            # Проверяем, что это действительно изображение (проверка магических байтов)
            is_image = False
            if file_data.startswith(b"\xff\xd8\xff"):  # JPEG
                is_image = True
            elif file_data.startswith(b"\x89PNG\r\n\x1a\n"):  # PNG
                is_image = True
            elif file_data.startswith(b"BM"):  # BMP
                is_image = True
            elif file_data.startswith(b"GIF"):  # GIF
                is_image = True
            elif file_data.startswith(b"<!"):  # HTML (возможно ошибка 404)
                status_text.value = "Ошибка: получен HTML вместо изображения. Файл не найден на сервере."
                page.update()
                return

            if not is_image:
                # Пробуем открыть как изображение, может формат нестандартный
                pass

            # Открываем изображение
            img_buffer = io.BytesIO(file_data)
            page.current_image = Image.open(img_buffer)
            page.original_image = page.current_image.copy()

            update_display(page.current_image)
            filters_container.visible = True
            save_container.visible = True
            status_text.value = f"Загружено: {file_name}"
            page.update()
        except Exception as ex:
            status_text.value = f"Ошибка обработки: {str(ex)}"
            page.update()
            import traceback

            print(f"Ошибка process_file: {traceback.format_exc()}")

    def handle_file_upload(e: ft.FilePickerUploadEvent):
        # Обработчик загрузки файла через FileUpload
        if e.progress < 1.0:
            status_text.value = f"Загрузка: {int(e.progress * 100)}%"
            page.update()
        elif e.progress == 1.0:
            # Увеличиваем задержку для веб-версии (файл может сохраняться асинхронно)
            time.sleep(2.0)
            try:
                # Получаем данные файла напрямую из события
                file_name = getattr(page, "upload_file_name", "image.jpg")

                # Пытаемся получить путь к файлу из различных источников
                upload_path = None
                upload_url = None

                # Проверяем все возможные атрибуты события
                for attr in ["path", "file_path", "upload_path", "upload_url"]:
                    if hasattr(e, attr):
                        value = getattr(e, attr)
                        if value:
                            if "url" in attr.lower():
                                upload_url = (
                                    value if isinstance(value, str) else str(value)
                                )
                            else:
                                upload_path = (
                                    value if isinstance(value, str) else str(value)
                                )
                            if upload_path or upload_url:
                                break

                # Если путь не найден, пробуем использовать сохраненный путь
                if not upload_path:
                    upload_path = getattr(page, "upload_file_path", None)
                    # Также пытаемся восстановить имя файла
                    if not file_name or file_name == "image.jpg":
                        file_name = getattr(page, "upload_original_name", file_name)

                # Если путь все еще не найден, пробуем стандартные варианты
                if not upload_path and not upload_url:
                    upload_dir = "uploads"
                    upload_path = os.path.join(upload_dir, file_name)
                    upload_url = f"/{upload_dir}/{file_name}"
                elif upload_url and not upload_path:
                    # Преобразуем URL в путь
                    upload_path = upload_url.lstrip("/")

                # Преобразуем в абсолютный путь
                if not os.path.isabs(upload_path):
                    upload_path = os.path.abspath(upload_path)

                # Пробуем прочитать файл через HTTP, если это веб-версия
                if upload_url:
                    try:
                        import urllib.request
                        import urllib.parse

                        # Правильно кодируем URL с кириллицей
                        encoded_url = urllib.parse.quote(upload_url, safe="/")
                        url = f"http://127.0.0.1:12345{encoded_url}"

                        req = urllib.request.Request(url)
                        with urllib.request.urlopen(req, timeout=5) as response:
                            # Проверяем Content-Type
                            content_type = response.headers.get("Content-Type", "")
                            if "text/html" in content_type.lower():
                                # Это HTML страница, а не файл - значит файл не найден
                                print(f"DEBUG: Получен HTML вместо файла. URL: {url}")
                                # Не обрабатываем, продолжаем искать файл на диске
                            else:
                                file_data = response.read()
                                if file_data and len(file_data) > 0:
                                    process_file(file_data, file_name)
                                    return
                    except Exception as http_ex:
                        # Проверяем, является ли это HTTP ошибкой
                        if hasattr(http_ex, "code"):
                            print(
                                f"DEBUG: HTTP ошибка {http_ex.code}: {http_ex.reason}"
                            )
                        else:
                            print(f"DEBUG: Не удалось прочитать через HTTP: {http_ex}")

                # Читаем файл, если он существует на диске
                if (
                    upload_path
                    and os.path.exists(upload_path)
                    and os.path.isfile(upload_path)
                ):
                    with open(upload_path, "rb") as f:
                        file_data = f.read()
                    if file_data:
                        process_file(file_data, file_name)
                        return

                # Если файл не найден, пробуем найти последний загруженный файл
                upload_dir = "uploads"
                if os.path.exists(upload_dir):
                    try:
                        files_in_dir = [
                            f
                            for f in os.listdir(upload_dir)
                            if os.path.isfile(os.path.join(upload_dir, f))
                        ]
                        if files_in_dir:
                            files_with_time = [
                                (f, os.path.getmtime(os.path.join(upload_dir, f)))
                                for f in files_in_dir
                            ]
                            files_with_time.sort(key=lambda x: x[1], reverse=True)

                            # Проверяем несколько последних файлов
                            for newest_file, newest_time in files_with_time[:3]:
                                file_age = time.time() - newest_time

                                if file_age < 60:  # Файл создан менее 60 секунд назад
                                    newest_path = os.path.join(upload_dir, newest_file)
                                    try:
                                        with open(newest_path, "rb") as f:
                                            file_data = f.read()
                                        if (
                                            file_data and len(file_data) > 100
                                        ):  # Минимальный размер файла
                                            # Проверяем, что это изображение
                                            if (
                                                file_data.startswith(
                                                    b"\xff\xd8\xff"
                                                )  # JPEG
                                                or file_data.startswith(
                                                    b"\x89PNG"
                                                )  # PNG
                                                or file_data.startswith(b"BM")  # BMP
                                                or file_data.startswith(b"GIF")
                                            ):  # GIF
                                                process_file(file_data, newest_file)
                                                print(
                                                    f"DEBUG: Найден и обработан файл: {newest_file}"
                                                )
                                                return
                                    except Exception as read_ex:
                                        print(
                                            f"DEBUG: Ошибка чтения файла {newest_file}: {read_ex}"
                                        )
                                        continue
                    except Exception as dir_ex:
                        print(f"DEBUG: Ошибка при поиске файла в директории: {dir_ex}")

                status_text.value = (
                    "Файл не найден после загрузки. Проверьте директорию uploads."
                )
                page.update()
                print(
                    f"DEBUG: Файл {file_name} не найден. Проверенные пути: upload_path={upload_path}, upload_url={upload_url}"
                )

            except Exception as ex:
                status_text.value = f"Ошибка обработки: {str(ex)}"
                page.update()
                import traceback

                traceback.print_exc()

    def handle_file_upload_direct(e: ft.FilePickerUploadEvent):
        # Обработчик для FileUpload - получаем данные напрямую
        try:
            # В FileUpload данные доступны через e.file_path или нужно читать напрямую
            # Но это зависит от версии Flet
            pass
        except Exception as ex:
            status_text.value = f"Ошибка загрузки: {str(ex)}"
            page.update()

    def handle_file_pick(e: ft.FilePickerResultEvent):
        if not e.files:
            status_text.value = "Файл не выбран"
            page.update()
            return

        try:
            file = e.files[0]
            file_name = file.name
            page.upload_file_name = file_name

            # Пробуем прочитать файл напрямую, если есть доступ к path (для десктопной версии)
            if hasattr(file, "path") and file.path:
                file_path = file.path
                if os.path.isabs(file_path) and os.path.exists(file_path):
                    with open(file_path, "rb") as f:
                        file_data = f.read()
                    if file_data:
                        process_file(file_data, file_name)
                        return
                elif not os.path.isabs(file_path):
                    abs_path = os.path.abspath(file_path)
                    if os.path.exists(abs_path):
                        with open(abs_path, "rb") as f:
                            file_data = f.read()
                        if file_data:
                            process_file(file_data, file_name)
                            return

            # Для веб-версии: получаем URL для загрузки через page.get_upload_url()
            import uuid

            upload_dir = "uploads"
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)

            # Сохраняем оригинальное имя файла
            original_name = file_name

            # Создаем уникальное имя файла для избежания конфликтов
            file_ext = os.path.splitext(file_name)[1] or ".tmp"
            unique_file_name = f"{uuid.uuid4().hex}{file_ext}"

            # Получаем URL для загрузки через page.get_upload_url()
            upload_url = page.get_upload_url(
                unique_file_name, 600
            )  # URL действителен 600 секунд

            # Используем абсолютный путь для загрузки
            upload_path = os.path.abspath(os.path.join(upload_dir, unique_file_name))

            # Сохраняем путь и оригинальное имя для последующего использования
            page.upload_file_path = upload_path
            page.upload_original_name = original_name

            # Загружаем файл
            file_picker.upload(
                [ft.FilePickerUploadFile(file.name, upload_url=upload_url)]
            )

            status_text.value = "Загрузка файла..."
            page.update()

            # Дополнительная проверка через 3 секунды (на случай, если файл сохраняется с задержкой)
            def check_file_after_delay():
                time.sleep(3.0)
                if hasattr(page, "upload_file_path") and page.upload_file_path:
                    if os.path.exists(page.upload_file_path):
                        try:
                            with open(page.upload_file_path, "rb") as f:
                                file_data = f.read()
                            if file_data and len(file_data) > 100:
                                original_name = getattr(
                                    page, "upload_original_name", "image.jpg"
                                )
                                process_file(file_data, original_name)
                                return
                        except Exception:
                            pass

            # Запускаем проверку в отдельном потоке
            import threading

            check_thread = threading.Thread(target=check_file_after_delay, daemon=True)
            check_thread.start()

        except Exception as ex:
            status_text.value = f"Ошибка: {str(ex)}"
            page.update()
            import traceback

            traceback.print_exc()

    def update_display(img):
        try:
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            img_base64 = base64.b64encode(buf.getvalue()).decode()

            image_container.content.src_base64 = img_base64
            image_container.content.visible = True
            page.update()

        except Exception as ex:
            status_text.value = f"Ошибка отображения: {ex}"
            page.update()

    def apply_filter(filter_func, filter_name):
        if page.current_image:
            try:
                page.current_image = filter_func(page.current_image)
                update_display(page.current_image)
                status_text.value = f"Применен фильтр: {filter_name}"
                page.update()
            except Exception as ex:
                status_text.value = f"Ошибка фильтра: {ex}"
                page.update()

    # Функции фильтров
    def bw_filter(img):
        return img.convert("L")

    def blur_filter(img):
        return img.filter(ImageFilter.BLUR)

    def rotate_filter(img):
        return img.rotate(90, expand=True)

    def contrast_filter(img):
        enhancer = ImageEnhance.Contrast(img)
        return enhancer.enhance(1.8)

    def sharpness_filter(img):
        enhancer = ImageEnhance.Sharpness(img)
        return enhancer.enhance(2.0)

    def brightness_filter(img):
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(1.3)

    def reset_image(e):
        if page.original_image:
            page.current_image = page.original_image.copy()
            update_display(page.current_image)
            status_text.value = "Изображение сброшено"
            page.update()

    def handle_save_file_result(e: ft.FilePickerResultEvent):
        if e.path and hasattr(page, "save_image_data"):
            try:
                # Сохраняем файл по выбранному пути
                with open(e.path, "wb") as f:
                    f.write(page.save_image_data)
                status_text.value = f"Изображение сохранено: {e.path}"
                page.update()
                # Удаляем временные данные
                delattr(page, "save_image_data")
            except Exception as ex:
                status_text.value = f"Ошибка при сохранении: {str(ex)}"
                page.update()

    def create_filter_button(text, filter_func, filter_name, color=ft.colors.BLUE_600):
        return ft.Container(
            content=ft.ElevatedButton(
                text=text,
                on_click=lambda e: apply_filter(filter_func, filter_name),
                style=ft.ButtonStyle(
                    color=ft.colors.WHITE,
                    bgcolor=color,
                    padding=ft.padding.symmetric(horizontal=15, vertical=10),
                    overlay_color=ft.colors.BLUE_400,
                ),
            ),
            margin=ft.margin.symmetric(horizontal=3, vertical=2),
        )

    # FilePicker для открытия файлов (десктопная версия)
    file_picker = ft.FilePicker(
        on_result=handle_file_pick, on_upload=handle_file_upload
    )
    page.overlay.append(file_picker)

    # FilePicker для сохранения файлов
    def handle_save_file_result(e: ft.FilePickerResultEvent):
        if e.path and hasattr(page, "save_image_data"):
            try:
                # Сохраняем файл по выбранному пути
                with open(e.path, "wb") as f:
                    f.write(page.save_image_data)
                status_text.value = f"Изображение сохранено: {e.path}"
                page.update()
                # Удаляем временные данные
                delattr(page, "save_image_data")
            except Exception as ex:
                status_text.value = f"Ошибка при сохранении: {str(ex)}"
                page.update()

    # FilePicker для сохранения файлов (создаем после определения обработчика)
    save_file_picker = ft.FilePicker(on_result=handle_save_file_result)
    page.overlay.append(save_file_picker)

    # Обновляем функцию save_image чтобы использовать save_file_picker
    # (переопределяем после создания save_file_picker)
    def save_image(e):
        if page.current_image:
            try:
                buf = io.BytesIO()
                page.current_image.save(buf, format="PNG")
                img_data = buf.getvalue()

                # Кодируем изображение в base64 для отображения
                img_base64 = base64.b64encode(img_data).decode()

                def close_dialog(e):
                    dialog.open = False
                    page.update()

                # Создаем большое изображение для сохранения (максимальный размер для удобства)
                preview_image = ft.Image(
                    src_base64=img_base64,
                    width=800,
                    height=800,
                    fit=ft.ImageFit.CONTAIN,
                )

                dialog = ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Сохранить изображение"),
                    content=ft.Column(
                        [
                            ft.Text(
                                "Изображение готово для сохранения",
                                weight=ft.FontWeight.BOLD,
                                size=18,
                            ),
                            ft.Divider(),
                            preview_image,
                            ft.Divider(),
                            ft.Text(
                                "Способ 1 - Скриншот (самый простой):",
                                weight=ft.FontWeight.BOLD,
                                size=15,
                                color=ft.colors.GREEN_700,
                            ),
                            ft.Text(
                                "1. Нажмите Win+Shift+S (Windows) или Cmd+Shift+4 (Mac)",
                                size=13,
                            ),
                            ft.Text("2. Выделите область с изображением выше", size=13),
                            ft.Text("3. Скриншот сохранится в буфер обмена", size=13),
                            ft.Text(
                                "4. Откройте Paint или любой редактор → Вставьте → Сохраните",
                                size=13,
                            ),
                            ft.Divider(),
                            ft.Text(
                                "Способ 2 - Инструменты разработчика:",
                                weight=ft.FontWeight.BOLD,
                                size=15,
                                color=ft.colors.BLUE_700,
                            ),
                            ft.Text(
                                "1. Нажмите F12 (откроются инструменты разработчика)",
                                size=13,
                            ),
                            ft.Text(
                                "2. Найдите вкладку 'Elements' или 'Элементы'", size=13
                            ),
                            ft.Text("3. Найдите элемент <img> с изображением", size=13),
                            ft.Text(
                                "4. Правый клик по атрибуту src → 'Open in new tab'",
                                size=13,
                            ),
                            ft.Text(
                                "5. В новой вкладке: Ctrl+S / Cmd+S для сохранения",
                                size=13,
                            ),
                            ft.Divider(),
                            ft.Text(
                                "💡 Совет: Скриншот - самый быстрый способ!",
                                size=13,
                                color=ft.colors.ORANGE_700,
                                italic=True,
                            ),
                        ],
                        tight=True,
                        width=850,
                        scroll=ft.ScrollMode.AUTO,
                        spacing=10,
                    ),
                    actions=[
                        ft.TextButton("Закрыть", on_click=close_dialog),
                    ],
                    actions_alignment=ft.MainAxisAlignment.END,
                )

                page.dialog = dialog
                dialog.open = True
                page.update()

                status_text.value = "Откройте диалог. Правый клик по изображению → 'Открыть изображение в новой вкладке' → Сохранить"
                page.update()

            except Exception as ex:
                status_text.value = f"Ошибка сохранения: {str(ex)}"
                page.update()
                import traceback

                print(f"Ошибка save_image: {traceback.format_exc()}")

    # FileUpload для веб-версии - прямой доступ к данным файла
    def handle_file_upload_data(e: ft.FilePickerUploadEvent):
        # Для FileUpload данные доступны через путь файла после загрузки
        # Но в веб-версии лучше использовать FilePicker с другим подходом
        pass

    # Создаем контейнер для фильтров с адаптивным дизайном
    filters_container = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "Фильтры", size=20, weight=ft.FontWeight.BOLD, color=ft.colors.WHITE
                ),
                ft.ResponsiveRow(
                    controls=[
                        ft.Column(
                            [
                                create_filter_button(
                                    "Ч/Б",
                                    bw_filter,
                                    "Черно-белый",
                                    ft.colors.BLUE_GREY_700,
                                )
                            ],
                            col={"xs": 6, "sm": 4, "md": 3},
                        ),
                        ft.Column(
                            [
                                create_filter_button(
                                    "Размытие",
                                    blur_filter,
                                    "Размытие",
                                    ft.colors.GREY_700,
                                )
                            ],
                            col={"xs": 6, "sm": 4, "md": 3},
                        ),
                        ft.Column(
                            [
                                create_filter_button(
                                    "Поворот",
                                    rotate_filter,
                                    "Поворот",
                                    ft.colors.GREY_600,
                                )
                            ],
                            col={"xs": 6, "sm": 4, "md": 3},
                        ),
                        ft.Column(
                            [
                                create_filter_button(
                                    "Контраст",
                                    contrast_filter,
                                    "Контраст",
                                    ft.colors.GREY_800,
                                )
                            ],
                            col={"xs": 6, "sm": 4, "md": 3},
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.ResponsiveRow(
                    controls=[
                        ft.Column(
                            [
                                create_filter_button(
                                    "Резкость",
                                    sharpness_filter,
                                    "Резкость",
                                    ft.colors.GREY_500,
                                )
                            ],
                            col={"xs": 6, "sm": 4, "md": 3},
                        ),
                        ft.Column(
                            [
                                create_filter_button(
                                    "Яркость",
                                    brightness_filter,
                                    "Яркость",
                                    ft.colors.GREY_400,
                                )
                            ],
                            col={"xs": 6, "sm": 4, "md": 3},
                        ),
                        ft.Column(
                            [
                                ft.Container(
                                    content=ft.ElevatedButton(
                                        "Сброс",
                                        on_click=reset_image,
                                        style=ft.ButtonStyle(
                                            color=ft.colors.WHITE,
                                            bgcolor=ft.colors.RED_600,
                                            padding=ft.padding.symmetric(
                                                horizontal=15, vertical=10
                                            ),
                                        ),
                                    ),
                                    margin=ft.margin.symmetric(
                                        horizontal=3, vertical=2
                                    ),
                                )
                            ],
                            col={"xs": 6, "sm": 4, "md": 3},
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
        visible=False,
        padding=15,
        bgcolor=ft.colors.GREY_900,
        border_radius=15,
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=10,
            color=ft.colors.BLACK54,
        ),
        margin=ft.margin.only(bottom=10),
    )

    # Отдельный контейнер для кнопки сохранения
    save_container = ft.Container(
        content=ft.ElevatedButton(
            "💾 Сохранить изображение",
            on_click=save_image,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=ft.colors.GREEN_600,
                padding=ft.padding.symmetric(horizontal=25, vertical=12),
                overlay_color=ft.colors.GREEN_400,
            ),
        ),
        visible=False,
        margin=ft.margin.only(bottom=20),
    )

    # Кнопка выбора файла с улучшенным стилем
    open_button = ft.Container(
        content=ft.ElevatedButton(
            "📁 Выбрать изображение",
            on_click=lambda _: file_picker.pick_files(
                allow_multiple=False,
                allowed_extensions=["png", "jpg", "jpeg", "bmp", "gif"],
            ),
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=ft.colors.BLUE_600,
                padding=ft.padding.symmetric(horizontal=25, vertical=12),
                overlay_color=ft.colors.BLUE_400,
            ),
        ),
        margin=ft.margin.only(bottom=10),
    )

    # Главный контейнер с градиентным фоном
    main_container = ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    "🎨 Photo Editor",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=ft.colors.WHITE,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Редактируйте и сохраняйте ваши фотографии",
                    size=14,
                    color=ft.colors.WHITE70,
                    text_align=ft.TextAlign.CENTER,
                ),
                open_button,
                status_text,
                image_container,
                filters_container,
                save_container,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            scroll=ft.ScrollMode.ADAPTIVE,
        ),
        padding=20,
        alignment=ft.alignment.center,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_center,
            end=ft.alignment.bottom_center,
            colors=[ft.colors.GREY_300, ft.colors.GREY_400, ft.colors.GREY_500],
        ),
        expand=True,
    )

    # Собираем интерфейс
    page.add(main_container)


# Запускаем приложение для веб-версии
if __name__ == "__main__":
    url = "http://localhost:12345"
    print(f"\n{'='*50}")
    print(f"Сервер запущен! Откройте в браузере: {url}")
    print(f"{'='*50}\n")

    # Запускаем Flet приложение с указанием директории для загрузки файлов
    # upload_dir указывает, где сохранять загруженные файлы
    ft.app(
        target=main,
        view=ft.WEB_BROWSER,
        host="127.0.0.1",
        port=12345,
        upload_dir="uploads",
    )
