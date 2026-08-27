import flet as ft

MUTED = "#A5ABB5"
ORANGE = "#EA863E"
BACKGROUND = "#17191C"
WHITE = ft.Colors.WHITE


def get_search_view(page: ft.Page, stats):
    all_foods = stats.db.get_all_foods()
    results_list = ft.ListView(expand=True, spacing=10)

    def open_add_dialog(food):
        gram_field = ft.TextField(
            value="100",
            width=80,
            text_align=ft.TextAlign.CENTER,
            bgcolor="#1A1C20",
            border_color="transparent",
            focused_border_color=ORANGE,
            border_radius=8,
            content_padding=10
        )

        meal_dropdown = ft.Dropdown(
            value=stats.current_meal,
            options=[
                ft.dropdown.Option(key="Kahvaltı", text="Kahvaltı"),
                ft.dropdown.Option(key="Öğle Yemeği", text="Öğle Yemeği"),
                ft.dropdown.Option(key="Akşam Yemeği", text="Akşam Yemeği"),
                ft.dropdown.Option(key="Atıştırmalık", text="Atıştırmalık")
            ],
            bgcolor="#1A1C20",
            border_color="transparent",
            focused_border_color=ORANGE,
            border_radius=8
        )

        def close_dialog(e=None):
            dlg.open = False
            page.update()

        def save_food(e):
            try:
                clean_value = gram_field.value.replace(',', '.').strip()
                amount_val = float(clean_value) if clean_value else 100.0
                multiplier = amount_val / 100.0

                stats.db.add_daily_log(
                    int(stats.user_id),
                    int(food["foodId"]),
                    float(multiplier),
                    str(meal_dropdown.value),
                    str(stats.date)
                )
            except Exception as ex:
                print(f"Arayüz Tarafı Kayıt Hatası: {ex}")

            dlg.open = False
            page.update()


            page.views.clear()
            page.go("/daily")

        dlg = ft.AlertDialog(
            modal=True,
            bgcolor=BACKGROUND,
            shape=ft.RoundedRectangleBorder(radius=15),
            content=ft.Container(
                width=350,
                content=ft.Column([
                    ft.Text(food["foodName"], size=22, weight=ft.FontWeight.BOLD, color=ORANGE),
                    ft.Text(f"Marka: {food['brand']}", size=13, color=MUTED),
                    ft.Container(height=10),


                    ft.Container(
                        bgcolor="#2a2d30", padding=10, border_radius=8,
                        content=ft.Column([
                            ft.Text("100g İçin Değerler", weight=ft.FontWeight.BOLD, size=12),
                            ft.Row([
                                ft.Text(f"P: {food['protein']}g"),
                                ft.Text(f"K: {food['carb']}g"),
                                ft.Text(f"Y: {food['fat']}g"),
                                ft.Text(f"{food['kcal']} kcal", color=ORANGE, weight=ft.FontWeight.BOLD),
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                        ])
                    ),
                    ft.Container(height=15),
                    meal_dropdown,
                    ft.Row([
                        ft.Text("Miktar:", color=MUTED),
                        gram_field,
                        ft.Text("g (veya adet)", color=MUTED)
                    ], alignment=ft.MainAxisAlignment.CENTER)
                ], tight=True)
            ),
            actions=[
                ft.TextButton("İptal", on_click=close_dialog),
                ft.ElevatedButton("Ekle", bgcolor=ORANGE, color=WHITE, on_click=save_food)
            ]
        )

        page.overlay.append(dlg)
        dlg.open = True
        page.update()


    def create_food_card(food):
        return ft.Container(
            bgcolor="#1b1d1f", padding=15, border_radius=10,
            content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Column([ft.Text(food["foodName"], weight=ft.FontWeight.BOLD),
                           ft.Text(f"{food['brand']}", size=12, color=MUTED)], spacing=2),
                ft.IconButton(icon=ft.Icons.ADD_CIRCLE, icon_color=ORANGE, icon_size=30,
                              on_click=lambda _: open_add_dialog(food))
            ])
        )

    search_input = ft.TextField(hint_text="Yiyecek ara...", prefix_icon=ft.Icons.SEARCH, bgcolor="#1b1d1f",
                                border_color="transparent", border_radius=10, height=50)

    def filter_foods(e):
        q = search_input.value.lower().strip() if search_input.value else ""
        results_list.controls.clear()
        filtered = [f for f in all_foods if q in f["foodName"].lower()]
        for f in filtered[:10]: results_list.controls.append(create_food_card(f))
        page.update()

    search_input.on_change = filter_foods
    filter_foods(None)

    return ft.View(route="/search", bgcolor=BACKGROUND, padding=15, controls=[
        ft.Row([ft.IconButton(ft.Icons.ARROW_BACK_IOS, on_click=lambda _: page.go("/daily")),
                ft.Text("Besin Ekle", size=20, weight=ft.FontWeight.BOLD)]),
        search_input, results_list
    ])