import flet as ft
from login import login_view
from register import register_view
from search_view import get_search_view
from progress_view import get_progress_view
from profile_view import get_profile_view
from database import Database
import datetime

MUTED = "#A5ABB5"
ORANGE = "#EA863E"
ORNG_HVR = "#C96D2F"
BACKGROUND = "#17191C"
WHITE = ft.Colors.WHITE


class AppStats:
    def __init__(self):
        self.db = Database()
        self.user_id = None
        self.date = datetime.datetime.now().date()

        self.goal_calories = 2000
        self.goal_protein = 120
        self.goal_carb = 250
        self.goal_fat = 65

        self.target_weight = 75
        self.target_body_fat = 15

        self.current_meal = "Kahvaltı"

def get_daily_view(page: ft.Page, stats: AppStats, bottom_nav: ft.NavigationBar):
    day_data = stats.db.get_daily_logs(stats.user_id, str(stats.date))
    taken_cal = round(day_data["calories"])
    left_cal = stats.goal_calories - taken_cal
    ring_val = min(taken_cal / stats.goal_calories, 1.0) if stats.goal_calories > 0 else 0.0

    taken_p = round(day_data["protein"], 1)
    taken_c = round(day_data["carbs"], 1)
    taken_f = round(day_data["fat"], 1)

    header_date_ref = ft.Ref()
    progress_ring_ref = ft.Ref()
    kcal_taken_ref = ft.Ref()
    kcal_left_ref = ft.Ref()

    protein_text_ref = ft.Ref()
    protein_progress_ref = ft.Ref()

    carb_text_ref = ft.Ref()
    carb_progress_ref = ft.Ref()

    fat_text_ref = ft.Ref()
    fat_progress_ref = ft.Ref()

    meals_list_ref = ft.Ref()

    def go_to_search(meal_name):
        stats.current_meal = meal_name
        page.go("/search")

    def open_edit_dialog(item, current_meal):
        current_gram = round(float(item["amount"]) * 100)

        gram_field = ft.TextField(
            value=str(current_gram),
            width=90,
            text_align=ft.TextAlign.CENTER,
            bgcolor="#1A1C20",
            border_color="transparent",
            focused_border_color=ORANGE,
            border_radius=8,
            content_padding=10,
            keyboard_type=ft.KeyboardType.NUMBER,
            color=WHITE,
        )

        meal_dropdown = ft.Dropdown(
            value=current_meal,
            options=[
                ft.dropdown.Option(key="Kahvaltı", text="Kahvaltı"),
                ft.dropdown.Option(key="Öğle Yemeği", text="Öğle Yemeği"),
                ft.dropdown.Option(key="Akşam Yemeği", text="Akşam Yemeği"),
                ft.dropdown.Option(key="Atıştırmalık", text="Atıştırmalık"),
            ],
            bgcolor="#1A1C20",
            border_color="transparent",
            focused_border_color=ORANGE,
            border_radius=8,
            color=WHITE,
        )

        def close_dialog(e=None):
            dlg.open = False
            page.update()

        def save_edit(e):
            try:
                clean_value = gram_field.value.replace(",", ".").strip()
                gram_val = float(clean_value) if clean_value else 100.0
                multiplier = gram_val / 100.0

                stats.db.update_daily_log(
                    item["id"],
                    multiplier,
                    str(meal_dropdown.value)
                )

                dlg.open = False
                update_ui_data()

            except Exception as ex:
                print(f"Düzenleme hatası: {ex}")

        dlg = ft.AlertDialog(
            modal=True,
            bgcolor=BACKGROUND,
            shape=ft.RoundedRectangleBorder(radius=15),
            content=ft.Container(
                width=350,
                content=ft.Column(
                    [
                        ft.Text(
                            item["name"],
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=ORANGE,
                            font_family="Quicksand",
                        ),
                        ft.Text(
                            "Besin kaydını düzenle",
                            size=13,
                            color=MUTED,
                            font_family="Quicksand",
                        ),
                        ft.Container(height=10),

                        ft.Container(
                            bgcolor="#2a2d30",
                            padding=10,
                            border_radius=8,
                            content=ft.Column(
                                [
                                    ft.Text(
                                        "Mevcut Değer",
                                        weight=ft.FontWeight.BOLD,
                                        size=12,
                                        color=WHITE,
                                        font_family="Quicksand",
                                    ),
                                    ft.Text(
                                        f"{item['data']['calories']} kcal  •  "
                                        f"P: {item['data']['protein']}g  "
                                        f"K: {item['data']['carbs']}g  "
                                        f"Y: {item['data']['fat']}g",
                                        size=12,
                                        color=MUTED,
                                        font_family="Quicksand",
                                    ),
                                ],
                                spacing=4,
                            ),
                        ),

                        ft.Container(height=15),
                        meal_dropdown,

                        ft.Row(
                            [
                                ft.Text("Miktar:", color=MUTED),
                                gram_field,
                                ft.Text("g", color=MUTED),
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                    ],
                    tight=True,
                    spacing=10,
                ),
            ),
            actions=[
                ft.TextButton(
                    content=ft.Text("İptal"),
                    on_click=close_dialog,
                ),
                ft.ElevatedButton(
                    content=ft.Text("Kaydet"),
                    bgcolor=ORANGE,
                    color=WHITE,
                    on_click=save_edit,
                ),
            ],
        )

        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def delete_food_log(item):
        try:
            stats.db.delete_daily_log(item["id"])
            update_ui_data()
        except Exception as ex:
            print(f"Silme hatası: {ex}")

    def build_meal_controls(d_data):
        controls = []

        for m_type, items in d_data["meals"].items():
            m_cal = sum(item["data"]["calories"] for item in items)
            m_prot = sum(item["data"]["protein"] for item in items)
            m_carb = sum(item["data"]["carbs"] for item in items)
            m_fat = sum(item["data"]["fat"] for item in items)

            controls.append(
                ft.ListTile(
                    title=ft.Text(
                        m_type,
                        weight=ft.FontWeight.BOLD,
                        size=16,
                        font_family="Quicksand",
                    ),
                    subtitle=ft.Column(
                        [
                            ft.Text(
                                f"{round(m_cal)} kcal",
                                color=ORANGE,
                                size=13,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                f"P: {round(m_prot, 1)}g  •  "
                                f"K: {round(m_carb, 1)}g  •  "
                                f"Y: {round(m_fat, 1)}g",
                                color=MUTED,
                                size=11,
                                font_family="Quicksand",
                            ),
                        ],
                        spacing=2,
                    ),
                    trailing=ft.IconButton(
                        icon=ft.Icons.ADD_CIRCLE,
                        icon_color=ORANGE,
                        tooltip="Besin ekle",
                        on_click=lambda e, m=m_type: go_to_search(m),
                    ),
                    bgcolor="#1b1d1f",
                    shape=ft.RoundedRectangleBorder(radius=10),
                )
            )

            for item in items:
                controls.append(
                    ft.Container(
                        padding=ft.Padding(left=16, top=8, right=8, bottom=8),
                        bgcolor="#17191C",
                        border_radius=10,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Column(
                                    [
                                        ft.Text(
                                            item["name"],
                                            size=14,
                                            weight=ft.FontWeight.BOLD,
                                            font_family="Quicksand",
                                        ),
                                        ft.Text(
                                            item["data"]["desc"],
                                            size=12,
                                            color=MUTED,
                                            font_family="Quicksand",
                                        ),
                                        ft.Text(
                                            f"{item['data']['calories']} KCAL",
                                            color=ORANGE,
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                            font_family="Quicksand",
                                        ),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),

                                ft.Row(
                                    spacing=0,
                                    controls=[
                                        ft.IconButton(
                                            icon=ft.Icons.EDIT_OUTLINED,
                                            icon_color=ORANGE,
                                            icon_size=22,
                                            tooltip="Düzenle",
                                            on_click=lambda e, it=item, meal=m_type: open_edit_dialog(it, meal),
                                        ),
                                        ft.IconButton(
                                            icon=ft.Icons.DELETE_OUTLINE,
                                            icon_color=ft.Colors.RED_400,
                                            icon_size=22,
                                            tooltip="Sil",
                                            on_click=lambda e, it=item: delete_food_log(it),
                                        ),
                                    ],
                                ),
                            ],
                        ),
                    )
                )

        return controls

    def update_ui_data():
        d_data = stats.db.get_daily_logs(stats.user_id, str(stats.date))

        t_cal = round(d_data["calories"])
        l_cal = stats.goal_calories - t_cal

        header_date_ref.current.value = str(stats.date)
        kcal_taken_ref.current.value = str(t_cal)
        kcal_left_ref.current.value = f"{l_cal} kcal"

        if stats.goal_calories > 0:
            progress_ring_ref.current.value = min(t_cal / stats.goal_calories, 1.0)
        else:
            progress_ring_ref.current.value = 0.0

        t_p = round(d_data["protein"], 1)
        t_c = round(d_data["carbs"], 1)
        t_f = round(d_data["fat"], 1)

        protein_text_ref.current.value = f"{t_p}g"
        carb_text_ref.current.value = f"{t_c}g"
        fat_text_ref.current.value = f"{t_f}g"

        protein_progress_ref.current.value = min(t_p / stats.goal_protein, 1.0) if stats.goal_protein > 0 else 0
        carb_progress_ref.current.value = min(t_c / stats.goal_carb, 1.0) if stats.goal_carb > 0 else 0
        fat_progress_ref.current.value = min(t_f / stats.goal_fat, 1.0) if stats.goal_fat > 0 else 0

        meals_list_ref.current.controls.clear()
        meals_list_ref.current.controls.extend(build_meal_controls(d_data))

        page.update()

    def change_date(delta):
        stats.date += datetime.timedelta(days=delta)
        update_ui_data()

    initial_meal_controls = build_meal_controls(day_data)

    date_row = ft.Row(
        width=float("inf"),
        height=60,
        controls=[
            ft.IconButton(
                icon=ft.Icons.CHEVRON_LEFT,
                on_click=lambda e: change_date(-1),
            ),
            ft.Column(
                controls=[
                    ft.Text(
                        str(stats.date),
                        size=15,
                        weight=ft.FontWeight.BOLD,
                        ref=header_date_ref,
                        font_family="Quicksand",
                    ),
                    ft.Text(
                        "Günlük Özet",
                        size=12,
                        color=ORANGE,
                        font_family="Quicksand",
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.IconButton(
                icon=ft.Icons.CHEVRON_RIGHT,
                on_click=lambda e: change_date(1),
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    ring_stack = ft.Stack(
        controls=[
            ft.ProgressRing(
                value=ring_val,
                width=130,
                height=130,
                bgcolor="#394145",
                color=ORANGE,
                ref=progress_ring_ref,
            ),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            str(taken_cal),
                            size=30,
                            font_family="Quicksand",
                            weight=ft.FontWeight.BOLD,
                            ref=kcal_taken_ref,
                        ),
                        ft.Text(
                            "Alınan",
                            size=12,
                            color=MUTED,
                            font_family="Quicksand",
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=0,
                ),
                width=130,
                height=130,
                alignment=ft.Alignment.CENTER,
            ),
        ]
    )

    ring_row = ft.Container(
        content=ft.Row(
            controls=[
                ring_stack,
                ft.Column(
                    [
                        ft.Text(
                            "KALAN KALORİ",
                            size=10,
                            weight=ft.FontWeight.BOLD,
                            color="#6e7375",
                            font_family="Quicksand",
                        ),
                        ft.Text(
                            f"{left_cal} kcal",
                            size=25,
                            color=ORANGE,
                            font_family="Quicksand",
                            ref=kcal_left_ref,
                        ),
                        ft.Column(
                            [
                                ft.Text(
                                    "Hedef",
                                    weight=ft.FontWeight.BOLD,
                                    size=12,
                                    color="#6e7375",
                                    font_family="Quicksand",
                                ),
                                ft.Text(
                                    str(stats.goal_calories),
                                    size=15,
                                    font_family="Quicksand",
                                ),
                            ],
                            spacing=0,
                        ),
                    ]
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=30,
        ),
        bgcolor="#1b1d1f",
        padding=20,
        border_radius=15,
    )

    macro_bar = ft.Row(
        controls=[
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text("Protein", size=12),
                            ft.Text(f"{taken_p}g", size=12, ref=protein_text_ref),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.ProgressBar(
                        value=taken_p / stats.goal_protein if stats.goal_protein > 0 else 0,
                        color="#2BB3A1",
                        bgcolor="#394145",
                        ref=protein_progress_ref,
                    ),
                    ft.Text(f"{stats.goal_protein}g Hedef", size=10, color=MUTED),
                ],
                expand=1,
            ),
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text("Karb", size=12),
                            ft.Text(f"{taken_c}g", size=12, ref=carb_text_ref),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.ProgressBar(
                        value=taken_c / stats.goal_carb if stats.goal_carb > 0 else 0,
                        color="#FFB300",
                        bgcolor="#394145",
                        ref=carb_progress_ref,
                    ),
                    ft.Text(f"{stats.goal_carb}g Hedef", size=10, color=MUTED),
                ],
                expand=1,
            ),
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text("Yağ", size=12),
                            ft.Text(f"{taken_f}g", size=12, ref=fat_text_ref),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.ProgressBar(
                        value=taken_f / stats.goal_fat if stats.goal_fat > 0 else 0,
                        color="#F5B7C1",
                        bgcolor="#394145",
                        ref=fat_progress_ref,
                    ),
                    ft.Text(f"{stats.goal_fat}g Hedef", size=10, color=MUTED),
                ],
                expand=1,
            ),
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=15,
    )

    meals_list = ft.ListView(
        expand=True,
        spacing=15,
        controls=initial_meal_controls,
        ref=meals_list_ref,
    )

    return ft.View(
        route="/daily",
        bgcolor=BACKGROUND,
        navigation_bar=bottom_nav,
        padding=15,
        controls=[
            ft.Row(
                [
                    ft.Text(
                        "GÜNLÜK",
                        font_family="Quicksand",
                        weight=ft.FontWeight.BOLD,
                        size=20,
                    ),
                    ft.IconButton(icon=ft.Icons.CALENDAR_MONTH_OUTLINED),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            date_row,
            ring_row,
            ft.Container(height=10),
            macro_bar,
            ft.Container(height=20),
            meals_list,
        ],
    )


def main(page: ft.Page):
    page.title = "FitTracker"
    page.window.width = 390
    page.window.height = 844
    page.fonts = {"Quicksand": "fonts/Quicksand.ttf"}
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BACKGROUND

    stats = AppStats()

    def get_bottom_nav(selected_index):
        return ft.NavigationBar(
            selected_index=selected_index,
            bgcolor="#1b1d1f",
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.HOME_OUTLINED,
                    selected_icon=ft.Icons.HOME,
                    label="Günlük",
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.PIE_CHART_OUTLINE,
                    selected_icon=ft.Icons.PIE_CHART,
                    label="İlerleme",
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.PERSON_OUTLINE,
                    selected_icon=ft.Icons.PERSON,
                    label="Profil",
                ),
            ],
            on_change=lambda e: nav_change(e),
        )

    def nav_change(e):
        index = e.control.selected_index

        if index == 0:
            page.go("/daily")
        elif index == 1:
            page.go("/progress")
        elif index == 2:
            page.go("/profile")

    def route_change(e):
        page.views.clear()

        if page.route == "/login":
            page.views.append(login_view(page, stats))

        elif page.route == "/register":
            page.views.append(register_view(page))

        elif page.route == "/daily":
            page.views.append(get_daily_view(page, stats, get_bottom_nav(0)))

        elif page.route == "/search":
            page.views.append(get_search_view(page, stats))

        elif page.route == "/progress":
            page.views.append(get_progress_view(page, stats, get_bottom_nav(1)))

        elif page.route == "/profile":
            page.views.append(get_profile_view(page, stats, get_bottom_nav(2)))

        page.update()

    page.on_route_change = route_change
    page.go("/login")


ft.app(target=main)