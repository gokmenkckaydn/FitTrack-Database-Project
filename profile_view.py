import flet as ft
import math
import datetime

# --- RENK PALETİ ---
ORANGE = "#EA863E"
ORNG_HVR = "#C96D2F"
BACKGROUND = "#17191C"
CARD_BG = "#22252A"
INPUT_BG = "#1A1C20"
SECTION_BG = "#17191C"
MUTED = "#A5ABB5"
WHITE = ft.Colors.WHITE


def get_profile_view(page: ft.Page, stats, bottom_nav: ft.NavigationBar):
    data = stats.db.get_user_details(stats.user_id) or {}
    goal_data = stats.db.get_user_goal(stats.user_id) or {}

    db_gender = data.get("gender", "Male")
    db_age = str(data.get("age", 20) or 20)
    db_weight = str(data.get("weight", 74) or 74)
    db_height = str(data.get("height", 180) or 180)
    db_neck = str(data.get("neck", 38) or 38)
    db_waist = str(data.get("waist", 78) or 78)
    db_hip = str(data.get("hip", 0) or 0)
    db_bf = float(data.get("bodyFat", 0.0) or 0.0)

    db_target_weight = goal_data.get("targetWeight", None)
    db_target_fat = goal_data.get("targetFat", None)
    db_daily_deficit = goal_data.get("dailyDeficit", None)

    if db_target_weight is None:
        db_target_weight = getattr(stats, "target_weight", float(db_weight))

    if db_target_fat is None:
        db_target_fat = getattr(stats, "target_body_fat", 15)

    if db_daily_deficit is not None:
        if db_daily_deficit > 0:
            default_goal = "lose"
        elif db_daily_deficit < 0:
            default_goal = "gain"
        else:
            default_goal = "maintain"
    else:
        default_goal = "maintain"

    # --- ÜST SONUÇ TEXTLERİ ---
    cal_text = ft.Text("—", size=30, weight=ft.FontWeight.BOLD, color=WHITE, font_family="Quicksand")
    pro_text = ft.Text("—", size=20, weight=ft.FontWeight.BOLD, color=WHITE, font_family="Quicksand")
    karb_text = ft.Text("—", size=20, weight=ft.FontWeight.BOLD, color=WHITE, font_family="Quicksand")
    yag_text = ft.Text("—", size=20, weight=ft.FontWeight.BOLD, color=WHITE, font_family="Quicksand")
    bf_text = ft.Text(
        f"%{round(db_bf, 1)}" if db_bf > 0 else "% —",
        size=18,
        weight=ft.FontWeight.BOLD,
        color=ORANGE,
        font_family="Quicksand",
    )

    target_status_text = ft.Text(
        "Hedef analizi hazırlanıyor...",
        size=12,
        color=MUTED,
        font_family="Quicksand",
    )

    last_calc = {
        "body_fat": db_bf,
        "daily_deficit": 0,
        "target_cal": 0,
    }

    # --- YARDIMCI UI FONKSİYONLARI ---
    def create_input(label, default_value):
        return ft.TextField(
            label=label,
            value=str(default_value) if default_value not in ["0", "0.0", 0, None] else "",
            expand=True,
            bgcolor=INPUT_BG,
            border_color="transparent",
            focused_border_color=ORANGE,
            border_radius=10,
            text_align=ft.TextAlign.LEFT,
            content_padding=14,
            label_style=ft.TextStyle(color=MUTED, size=12),
            text_style=ft.TextStyle(size=14, color=WHITE, font_family="Quicksand"),
            cursor_color=ORANGE,
        )

    def section_title(icon, title):
        return ft.Row(
            [
                ft.Container(
                    content=ft.Icon(icon, color=ORANGE, size=18),
                    bgcolor="#2A2D30",
                    padding=7,
                    border_radius=10,
                ),
                ft.Text(title, weight=ft.FontWeight.BOLD, size=15, font_family="Quicksand"),
            ],
            spacing=8,
        )

    def macro_box(title, value_control, unit, icon, icon_color):
        return ft.Container(
            expand=True,
            bgcolor=SECTION_BG,
            padding=12,
            border_radius=14,
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(icon, color=icon_color, size=17),
                            ft.Text(title, size=11, color=MUTED, font_family="Quicksand"),
                        ],
                        spacing=5,
                    ),
                    ft.Row(
                        [
                            value_control,
                            ft.Text(unit, size=11, color=MUTED, font_family="Quicksand"),
                        ],
                        spacing=3,
                    ),
                ],
                spacing=6,
            ),
        )

    # --- INPUTLAR ---
    gender_dd = ft.Dropdown(
        label="Cinsiyet",
        value=db_gender,
        expand=True,
        bgcolor=INPUT_BG,
        border_color="transparent",
        focused_border_color=ORANGE,
        border_radius=10,
        content_padding=14,
        label_style=ft.TextStyle(color=MUTED, size=12),
        text_style=ft.TextStyle(size=14, color=WHITE, font_family="Quicksand"),
        options=[
            ft.dropdown.Option(key="Male", text="Erkek"),
            ft.dropdown.Option(key="Female", text="Kadın"),
        ],
    )

    age_field = create_input("Yaş", db_age)
    w_field = create_input("Mevcut Kilo (kg)", db_weight)
    h_field = create_input("Boy (cm)", db_height)

    target_weight_field = create_input("Hedef Kilo (kg)", db_target_weight)
    target_fat_field = create_input("Hedef Yağ Oranı (%)", db_target_fat)

    n_field = create_input("Boyun (cm)", db_neck)
    wa_field = create_input("Bel (cm)", db_waist)
    hi_field = create_input("Kalça (cm)", db_hip)
    hi_field.visible = db_gender == "Female"

    activity_dd = ft.Dropdown(
        label="Günlük Aktivite Düzeyi",
        value="1.55",
        expand=True,
        bgcolor=INPUT_BG,
        border_color="transparent",
        focused_border_color=ORANGE,
        border_radius=10,
        content_padding=14,
        label_style=ft.TextStyle(color=MUTED, size=12),
        text_style=ft.TextStyle(size=14, color=WHITE, font_family="Quicksand"),
        options=[
            ft.dropdown.Option(key="1.2", text="Hareketsiz"),
            ft.dropdown.Option(key="1.375", text="Az Hareketli"),
            ft.dropdown.Option(key="1.55", text="Orta Hareketli"),
            ft.dropdown.Option(key="1.725", text="Çok Hareketli"),
            ft.dropdown.Option(key="1.9", text="Ekstra Aktif"),
        ],
    )

    goal_dd = ft.Dropdown(
        label="Fitness Hedefi",
        value=default_goal,
        expand=True,
        bgcolor=INPUT_BG,
        border_color="transparent",
        focused_border_color=ORANGE,
        border_radius=10,
        content_padding=14,
        label_style=ft.TextStyle(color=MUTED, size=12),
        text_style=ft.TextStyle(size=14, color=WHITE, font_family="Quicksand"),
        options=[
            ft.dropdown.Option(key="lose", text="Kilo Verme"),
            ft.dropdown.Option(key="maintain", text="Form Koruma"),
            ft.dropdown.Option(key="gain", text="Kilo Alma"),
        ],
    )

    results_board = ft.Container(
        bgcolor=INPUT_BG,
        padding=18,
        border_radius=18,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text("Günlük Hedef", size=12, color=MUTED, font_family="Quicksand"),
                                ft.Row(
                                    [
                                        cal_text,
                                        ft.Text(
                                            "kcal",
                                            size=13,
                                            color=ORANGE,
                                            weight=ft.FontWeight.BOLD,
                                            font_family="Quicksand",
                                        ),
                                    ],
                                    spacing=4,
                                ),
                            ],
                            spacing=2,
                        ),
                        ft.Container(
                            bgcolor="#2A2D30",
                            padding=10,
                            border_radius=14,
                            content=ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, color=ORANGE, size=30),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),

                target_status_text,

                ft.Divider(color="#2a2d30", height=20),

                ft.Row(
                    [
                        macro_box("Protein", pro_text, "g", ft.Icons.FITNESS_CENTER, "#2BB3A1"),
                        macro_box("Karb", karb_text, "g", ft.Icons.BOLT, "#FFB300"),
                        macro_box("Yağ", yag_text, "g", ft.Icons.WATER_DROP, "#F5B7C1"),
                    ],
                    spacing=8,
                ),

                ft.Container(
                    bgcolor=SECTION_BG,
                    padding=12,
                    border_radius=14,
                    content=ft.Row(
                        [
                            ft.Row(
                                [
                                    ft.Icon(ft.Icons.ANALYTICS, color=ORANGE, size=20),
                                    ft.Text(
                                        "Mevcut Yağ Oranı",
                                        size=13,
                                        color=MUTED,
                                        font_family="Quicksand",
                                    ),
                                ],
                                spacing=6,
                            ),
                            bf_text,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ),
            ],
            spacing=10,
        ),
    )

    def update_calculations(e=None):
        try:
            hi_field.visible = gender_dd.value == "Female"

            w = float(w_field.value.replace(",", ".")) if w_field.value else 0.0
            h = float(h_field.value.replace(",", ".")) if h_field.value else 0.0
            a = int(float(age_field.value.replace(",", "."))) if age_field.value else 0

            neck = float(n_field.value.replace(",", ".")) if n_field.value else 0.0
            waist = float(wa_field.value.replace(",", ".")) if wa_field.value else 0.0
            hip = float(hi_field.value.replace(",", ".")) if hi_field.value else 0.0

            if w <= 0 or h <= 0 or a <= 0:
                return

            # --- YAĞ ORANI HESABI ---
            bf = 0.0

            if neck > 0 and waist > neck:
                if gender_dd.value == "Male":
                    bf = 495.0 / (
                        1.0324
                        - 0.19077 * math.log10(waist - neck)
                        + 0.15456 * math.log10(h)
                    ) - 450.0
                else:
                    if hip > 0:
                        bf = 495.0 / (
                            1.29579
                            - 0.35004 * math.log10(waist + hip - neck)
                            + 0.22100 * math.log10(h)
                        ) - 450.0

            if bf <= 0:
                bmi = w / ((h / 100) ** 2)
                gender_factor = 1 if gender_dd.value == "Male" else 0
                bf = (1.20 * bmi) + (0.23 * a) - (10.8 * gender_factor) - 5.4

            bf = max(0.0, bf)

            # --- BMR / TDEE ---
            if gender_dd.value == "Male":
                bmr = (10 * w) + (6.25 * h) - (5 * a) + 5
            else:
                bmr = (10 * w) + (6.25 * h) - (5 * a) - 161

            tdee = bmr * float(activity_dd.value)

            target_w = float(target_weight_field.value.replace(",", ".")) if target_weight_field.value else w
            target_fat = float(target_fat_field.value.replace(",", ".")) if target_fat_field.value else bf

            goal = goal_dd.value

            if goal == "lose":
                daily_deficit = 500
                target_cal = tdee - daily_deficit
                p = target_w * 2.2
                f = target_w * 0.8
                target_status_text.value = (
                    f"Hedef: {round(target_w, 1)} kg ve %{round(target_fat, 1)} yağ oranına inmek"
                )
                target_status_text.color = ORANGE

            elif goal == "gain":
                daily_deficit = -300
                target_cal = tdee + 300
                p = target_w * 2.0
                f = target_w * 1.0
                target_status_text.value = (
                    f"Hedef: {round(target_w, 1)} kg seviyesine kontrollü çıkmak"
                )
                target_status_text.color = ft.Colors.GREEN_400

            else:
                daily_deficit = 0
                target_cal = tdee
                p = w * 2.0
                f = w * 0.9
                target_status_text.value = (
                    f"Hedef: {round(target_w, 1)} kg civarında kalıp vücut kompozisyonunu iyileştirmek"
                )
                target_status_text.color = MUTED

            c = max(0.0, (target_cal - ((p * 4) + (f * 9))) / 4)

            cal_text.value = f"{round(target_cal)}"
            pro_text.value = f"{round(p)}"
            karb_text.value = f"{round(c)}"
            yag_text.value = f"{round(f)}"
            bf_text.value = f"%{round(bf, 1)}" if bf > 0 else "% —"

            last_calc["body_fat"] = bf
            last_calc["daily_deficit"] = daily_deficit
            last_calc["target_cal"] = target_cal

            page.update()

        except Exception as ex:
            print(f"Hesaplama hatası: {ex}")

    # --- EVENTLER ---
    gender_dd.on_change = update_calculations
    activity_dd.on_change = update_calculations
    goal_dd.on_change = update_calculations

    age_field.on_change = update_calculations
    w_field.on_change = update_calculations
    h_field.on_change = update_calculations

    target_weight_field.on_change = update_calculations
    target_fat_field.on_change = update_calculations

    n_field.on_change = update_calculations
    wa_field.on_change = update_calculations
    hi_field.on_change = update_calculations

    update_calculations()

    def save_settings(e):
        try:
            update_calculations()

            stats.goal_calories = int(cal_text.value)
            stats.goal_protein = int(pro_text.value)
            stats.goal_carb = int(karb_text.value)
            stats.goal_fat = int(yag_text.value)

            current_bf_val = float(last_calc["body_fat"])

            weight_val = float(w_field.value.replace(",", "."))
            height_val = float(h_field.value.replace(",", "."))

            n_val = float(n_field.value.replace(",", ".")) if n_field.value else 0.0
            wa_val = float(wa_field.value.replace(",", ".")) if wa_field.value else 0.0
            hi_val = float(hi_field.value.replace(",", ".")) if hi_field.value else 0.0

            target_weight_val = (
                float(target_weight_field.value.replace(",", "."))
                if target_weight_field.value
                else weight_val
            )

            target_fat_val = (
                float(target_fat_field.value.replace(",", "."))
                if target_fat_field.value
                else current_bf_val
            )

            daily_deficit_val = int(last_calc["daily_deficit"])
            deadline = datetime.date.today() + datetime.timedelta(days=90)

            stats.db.update_user_measurements(
                stats.user_id,
                weight_val,
                height_val,
                n_val,
                wa_val,
                hi_val,
                current_bf_val,
                last_calc["target_cal"]
            )

            stats.db.save_user_goal(
                stats.user_id,
                target_weight_val,
                target_fat_val,
                daily_deficit_val,
                deadline,
            )

            stats.target_weight = target_weight_val
            stats.target_body_fat = target_fat_val

            page.snack_bar = ft.SnackBar(
                content=ft.Text("Profil ve hedefler Goals tablosuna kaydedildi!"),
                bgcolor=ft.Colors.GREEN_700,
            )
            page.snack_bar.open = True
            page.update()

        except Exception as ex:
            print(f"Kaydetme hatası: {ex}")
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Kaydetme sırasında hata oluştu. Konsolu kontrol et."),
                bgcolor=ft.Colors.RED_700,
            )
            page.snack_bar.open = True
            page.update()

    body_info_card = ft.Container(
        bgcolor=SECTION_BG,
        padding=14,
        border_radius=16,
        content=ft.Column(
            [
                section_title(ft.Icons.PERSON_OUTLINE, "Vücut Bilgileri"),
                ft.Row([gender_dd, age_field], spacing=12),
                ft.Row([w_field, h_field], spacing=12),
                ft.Row([n_field, wa_field], spacing=12),
                ft.Row([hi_field], spacing=12),
            ],
            spacing=10,
        ),
    )

    goal_card = ft.Container(
        bgcolor=SECTION_BG,
        padding=14,
        border_radius=16,
        content=ft.Column(
            [
                section_title(ft.Icons.FLAG_OUTLINED, "Hedefler"),
                ft.Row([target_weight_field, target_fat_field], spacing=12),
                activity_dd,
                goal_dd,
            ],
            spacing=10,
        ),
    )

    calculator_card = ft.Container(
        bgcolor=CARD_BG,
        padding=18,
        border_radius=18,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Icon(ft.Icons.CALCULATE, color=ORANGE, size=24),
                            bgcolor="#2A2D30",
                            padding=8,
                            border_radius=12,
                        ),
                        ft.Column(
                            [
                                ft.Text(
                                    "Akıllı Makro Hesaplayıcı",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    font_family="Quicksand",
                                ),
                                ft.Text(
                                    "Hedeflerine göre kalori ve makro hesaplar",
                                    size=12,
                                    color=MUTED,
                                    font_family="Quicksand",
                                ),
                            ],
                            spacing=1,
                        ),
                    ],
                    spacing=10,
                ),

                results_board,
                body_info_card,
                goal_card,

                ft.ElevatedButton(
                    content=ft.Text(
                        "Ayarları Kaydet ve Uygula",
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        font_family="Quicksand",
                    ),
                    on_click=save_settings,
                    bgcolor=ORANGE,
                    color=WHITE,
                    height=55,
                    width=float("inf"),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=12),
                        bgcolor={
                            ft.ControlState.HOVERED: ORNG_HVR,
                            ft.ControlState.DEFAULT: ORANGE,
                        },
                    ),
                ),
            ],
            spacing=14,
        ),
    )

    return ft.View(
        route="/profile",
        bgcolor=BACKGROUND,
        navigation_bar=bottom_nav,
        padding=15,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Row(
                [
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.PERSON, color=ORANGE, size=28),
                            ft.Text(
                                "Profil & Hedefler",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                font_family="Quicksand",
                            ),
                        ],
                        spacing=8,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),

            ft.Container(height=10),
            calculator_card,
            ft.Container(height=15),

            ft.TextButton(
                content=ft.Text("Oturumu Kapat", size=16, weight=ft.FontWeight.BOLD),
                on_click=lambda _: page.go("/login"),
                style=ft.ButtonStyle(color=ft.Colors.RED_400),
            ),

            ft.Container(height=30),
        ],
    )