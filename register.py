import flet as ft
from database import Database
import re
import bcrypt

MUTED = "#A5ABB5"
ORANGE = "#EA863E"
ORNG_HVR = "#C96D2F"
BACKGROUND = "#17191C"
WHITE = ft.Colors.WHITE


def register_view(page: ft.Page):
    db = Database()

    def switch_bar(e):
        if e.control == lgn_container:
            page.go("/login")
        elif e.control == rgstr_container:
            page.go("/register")

    lgn_container = ft.Container(
        content=ft.Text("Giriş yap", color=WHITE),
        on_click=switch_bar,
        expand=True,
        alignment=ft.Alignment.CENTER,
        bgcolor=BACKGROUND,
        border_radius=10
    )

    rgstr_container = ft.Container(
        content=ft.Text("Kayıt ol", color=ft.Colors.BLACK),
        on_click=switch_bar,
        bgcolor=ORANGE,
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

    name = ft.TextField(
        label='Ad',
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=250,
        color=WHITE,
        prefix_icon=ft.Icons.PERSON_OUTLINED,
        border_color=ORANGE,
        border_radius=8,
        focused_color=ORANGE,
        bgcolor=BACKGROUND,
        focused_border_color=ORANGE,
    )

    lname = ft.TextField(
        label='Soyad',
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=250,
        color=WHITE,
        prefix_icon=ft.Icons.PEOPLE_OUTLINED,
        border_color=ORANGE,
        border_radius=8,
        focused_color=ORANGE,
        bgcolor=BACKGROUND,
        focused_border_color=ORANGE
    )

    email_inp = ft.TextField(
        label='Email',
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=250,
        color=WHITE,
        prefix_icon=ft.Icons.EMAIL_OUTLINED,
        border_color=ORANGE,
        border_radius=8,
        focused_color=ORANGE,
        bgcolor=BACKGROUND,
        focused_border_color=ORANGE
    )

    password_inp = ft.TextField(
        label='Şifre',
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        password=True,
        can_reveal_password=True,
        width=250,
        color=WHITE,
        prefix_icon=ft.Icons.LOCK_OUTLINED,
        border_color=ORANGE,
        border_radius=8,
        focused_color=ORANGE,
        focused_border_color=ORANGE,
        bgcolor=BACKGROUND
    )

    age = ft.TextField(
        label="Yaş",
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=80,
        bgcolor=BACKGROUND,
        color=WHITE,
        border_color=ORANGE,
        border_radius=8,
        keyboard_type=ft.KeyboardType.NUMBER
    )

    height = ft.TextField(
        label="Boy",
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=80,
        bgcolor=BACKGROUND,
        color=WHITE,
        border_color=ORANGE,
        border_radius=8,
        keyboard_type=ft.KeyboardType.NUMBER
    )

    weight = ft.TextField(
        label="Kilo",
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=80,
        bgcolor=BACKGROUND,
        color=WHITE,
        border_color=ORANGE,
        border_radius=8,
        keyboard_type=ft.KeyboardType.NUMBER
    )

    measurements = ft.Row(
        controls=[age, height, weight],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=5
    )

    gender = ft.Dropdown(
        label="Cinsiyet",
        label_style=ft.TextStyle(color=WHITE, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
        width=250,
        border_color=ORANGE,
        border_radius=8,
        bgcolor=BACKGROUND,
        options=[
            ft.DropdownOption(key="Male", text="Erkek"),
            ft.DropdownOption(key="Female", text="Kadın")
        ]
    )

    msg_area = ft.Text(value="", size=15)

    def validate_email():
        email_pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if re.match(email_pattern, email_inp.value):
            email_inp.error_text = None
            return True
        else:
            email_inp.error_text = "Doğru format girin"
            return False

    def register(e):
        if not all(
                [name.value, lname.value, email_inp.value, password_inp.value, height.value, weight.value, age.value]):
            msg_area.value = "Tüm alanları doldurun"
            msg_area.color = ft.Colors.RED_400
        elif not validate_email():
            msg_area.value = "Mail adresinizi doğru girin!"
            msg_area.color = ft.Colors.RED_400
        elif db.check_mail(email_inp.value):
            msg_area.value = "Mail adresi sistemde kayıtlı!"
            msg_area.color = ft.Colors.RED_400
        else:
            try:
                age_val = int(age.value)
                height_val = float(height.value)
                weight_val = float(weight.value)
            except ValueError:
                msg_area.value = "Yaş, Boy ve Kilo sayısal olmalıdır."
                msg_area.color = ft.Colors.RED_400
                page.update()
                return

            hashed_password_byte = bcrypt.hashpw(password_inp.value.encode("utf-8"), bcrypt.gensalt())
            hashed_password_string = hashed_password_byte.decode("utf-8")

            user_check = db.add_user(
                name.value, lname.value, email_inp.value,
                hashed_password_string, gender.value, age_val, height_val, weight_val
            )

            if user_check:
                msg_area.value = "Başarıyla eklendi, giriş yapabilirsiniz."
                msg_area.color = ft.Colors.GREEN
                page.go("/login")
                return
            else:
                msg_area.value = "Kayıt başarısız"
                msg_area.color = ft.Colors.RED_400

        page.update()

    register_btn = ft.ElevatedButton(
        content=ft.Text("Kayıt ol"),
        on_click=register,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            bgcolor={
                ft.ControlState.HOVERED: ORNG_HVR,
                ft.ControlState.DEFAULT: ORANGE
            }
        ),
        color=BACKGROUND,
        width=250,
        height=50
    )

    return ft.View(
        route="/register",
        bgcolor=BACKGROUND,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Text("Hesabınızı Oluşturun", size=24, weight=ft.FontWeight.BOLD, font_family="Quicksand"),
            ft.Container(height=10),
            toggle_bar,
            name,
            lname,
            email_inp,
            password_inp,
            gender,
            measurements,
            register_btn,
            msg_area,
            ft.Container(height=20)
        ],
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=15
    )