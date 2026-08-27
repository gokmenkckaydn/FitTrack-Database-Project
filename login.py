import flet as ft
from database import Database
import re

MUTED = "#A5ABB5"
ORANGE = "#EA863E"
ORNG_HVR = "#C96D2F"
BACKGROUND = "#17191C"
WHITE = ft.Colors.WHITE


def login_view(page: ft.Page, stats):
    db = Database()

    def switch_bar(e):
        if e.control == lgn_container:
            page.go("/login")
        elif e.control == rgstr_container:
            page.go("/register")

    lgn_container = ft.Container(
        content=ft.Text("Giriş yap", color=ft.Colors.BLACK),
        on_click=switch_bar,
        expand=True,
        alignment=ft.Alignment.CENTER,
        bgcolor=ORANGE,
        border_radius=10
    )

    rgstr_container = ft.Container(
        content=ft.Text("Kayıt ol"),
        on_click=switch_bar,
        bgcolor=BACKGROUND,
        expand=True,
        alignment=ft.Alignment.CENTER,
        border_radius=10
    )

    toggle_bar = ft.Container(
        bgcolor=BACKGROUND,
        height=35,
        width=250,
        content=ft.Row(controls=[lgn_container, rgstr_container], spacing=0)
    )

    email_inp = ft.TextField(
        label="Mail",
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=250,
        hint_text="ornekmail@mail.com",
        hint_style=ft.TextStyle(color=MUTED),
        prefix_icon=ft.Icons.EMAIL_OUTLINED,
        bgcolor=BACKGROUND,
        border_radius=8,
        border_color=ORANGE,
        focused_color=ORANGE,
        focused_border_color=ORANGE
    )

    password_inp = ft.TextField(
        label="Şifre",
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        password=True,
        can_reveal_password=True,
        width=250,
        bgcolor=BACKGROUND,
        hint_text="Şifreniz",
        hint_style=ft.TextStyle(color=MUTED),
        prefix_icon=ft.Icons.LOCK_OUTLINED,
        border_color=ORANGE,
        border_radius=8,
        focused_color=ORANGE,
        focused_border_color=ORANGE
    )

    msg_area = ft.Text("")

    def validate_email(email_str):
        email_pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if re.match(email_pattern, email_str):
            email_inp.error_text = None
            return True
        else:
            email_inp.error_text = "Doğru format girin"
            return False

    def login(e):
        if not all([email_inp.value, password_inp.value]):
            msg_area.value = "Lütfen tüm alanları doldurun"
            msg_area.color = ft.Colors.RED_400
        elif not validate_email(email_inp.value):
            msg_area.value = "Email adresini doğru girin"
            msg_area.color = ft.Colors.RED_400
        else:
            db_msg = db.check_user(email_inp.value, password_inp.value)

            if db_msg and db_msg["success"]:
                stats.user_id = db_msg["user_id"]
                msg_area.value = db_msg["message"]
                msg_area.color = ft.Colors.GREEN
                page.go("/daily")
                return

            elif db_msg:
                msg_area.value = db_msg["message"]
                msg_area.color = ft.Colors.RED_400

            else:
                msg_area.value = "Veritabanı bağlantı hatası"
                msg_area.color = ft.Colors.RED_400
        page.update()

    login_btn = ft.ElevatedButton(
        content=ft.Text("Giriş yap"),
        color=BACKGROUND,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            bgcolor={
                ft.ControlState.HOVERED: ORNG_HVR,
                ft.ControlState.DEFAULT: ORANGE
            }
        ),
        on_click=login,
        width=250,
        height=50
    )

    register_link = ft.TextButton(
        content=ft.Text("Hesabın yok mu? Kayıt Ol"),
        style=ft.ButtonStyle(color=ORANGE),
        on_click=lambda _: page.go("/register")
    )
    return ft.View(
        route="/login",
        bgcolor=BACKGROUND,
        controls=[
            ft.Text("Sağlıklı yaşam yolculuğuna\nbugün başla.", size=24, weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER, font_family="Quicksand"),
            ft.Container(height=10),
            toggle_bar,
            email_inp,
            password_inp,
            login_btn,
            msg_area,
            register_link
        ],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=15
    )