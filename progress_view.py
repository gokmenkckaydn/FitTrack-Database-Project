import flet as ft
import flet_charts as fch
import datetime

ORANGE = "#EA863E"
BACKGROUND = "#17191C"
MUTED = "#A5ABB5"


def get_progress_view(page: ft.Page, stats, bottom_nav: ft.NavigationBar):
    def get_body_stats_history():
        conn = stats.db.connect()
        history = []
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(
                    "SELECT weight, bodyFat, recordedAt FROM BodyStats WHERE userId=%s ORDER BY recordedAt ASC",
                    (stats.user_id,))
                history = cursor.fetchall()
            except Exception as e:
                print("İlerleme verisi çekilirken hata:", e)
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return history

    def get_weekly_data():
        last_7_days = [stats.date - datetime.timedelta(days=i) for i in range(6, -1, -1)]
        weekly_cals = []
        macros = {"p": 0, "c": 0, "f": 0}

        for d in last_7_days:
            day_log = stats.db.get_daily_logs(stats.user_id, str(d))
            weekly_cals.append({"date": d, "cals": day_log["calories"]})
            macros["p"] += day_log["protein"]
            macros["c"] += day_log["carbs"]
            macros["f"] += day_log["fat"]

        return weekly_cals, macros

    body_history = get_body_stats_history()

    if not body_history:
        body_history = [
            {"weight": 80.0, "bodyFat": 20.0, "recordedAt": stats.date - datetime.timedelta(days=7)},
            {"weight": 79.0, "bodyFat": 19.5, "recordedAt": stats.date}
        ]
    elif len(body_history) == 1:
        dummy = body_history[0].copy()
        dummy["weight"] += 1.5
        dummy["bodyFat"] = (dummy["bodyFat"] + 1.0) if dummy["bodyFat"] else 0.0
        dummy["recordedAt"] = dummy["recordedAt"] - datetime.timedelta(days=7)
        body_history.insert(0, dummy)

    weekly_cals, weekly_macros = get_weekly_data()


    def build_calorie_chart():
        data_points = []
        labels = []
        max_y = stats.goal_calories + 500

        for i, d in enumerate(weekly_cals):
            val = d["cals"]
            if val > max_y: max_y = val + 200
            data_points.append(fch.LineChartDataPoint(i, val))
            labels.append(fch.ChartAxisLabel(value=i, label=ft.Text(d["date"].strftime("%d %b"), size=10, color=MUTED)))

        return fch.LineChart(
            data_series=[
                fch.LineChartData(
                    points=data_points,
                    stroke_width=4,
                    color=ORANGE,
                    curved=True,
                    rounded_stroke_cap=True
                )
            ],
            bottom_axis=fch.ChartAxis(labels=labels, label_size=30),
            left_axis=fch.ChartAxis(label_size=40),
            tooltip=fch.LineChartTooltip(bgcolor=BACKGROUND),
            min_y=0,
            max_y=max_y,
            expand=True
        )

    def build_weight_chart():
        data_points = []
        labels = []
        weights = [float(b["weight"]) for b in body_history]
        min_w = min(weights) - 5
        max_w = max(weights) + 5

        for i, b in enumerate(body_history):
            data_points.append(fch.LineChartDataPoint(i, float(b["weight"])))
            labels.append(fch.ChartAxisLabel(value=i,
                                             label=ft.Text(f"{b['recordedAt'].day}/{b['recordedAt'].month}", size=10,
                                                           color=MUTED)))

        return fch.LineChart(
            data_series=[
                fch.LineChartData(
                    points=data_points,
                    stroke_width=4,
                    color=ft.Colors.GREEN_400,
                    curved=True,
                    rounded_stroke_cap=True
                )
            ],
            bottom_axis=fch.ChartAxis(labels=labels, label_size=30),
            left_axis=fch.ChartAxis(label_size=40),
            tooltip=fch.LineChartTooltip(bgcolor=BACKGROUND),
            min_y=min_w,
            max_y=max_w,
            expand=True
        )

    def build_fat_chart():
        data_points = []
        labels = []
        fats = [float(b["bodyFat"]) if b["bodyFat"] else 0.0 for b in body_history]
        min_f = max(0, min(fats) - 2)
        max_f = max(fats) + 2

        for i, b in enumerate(body_history):
            f_val = float(b["bodyFat"]) if b["bodyFat"] else 0.0
            data_points.append(fch.LineChartDataPoint(i, f_val))
            labels.append(fch.ChartAxisLabel(value=i,
                                             label=ft.Text(f"{b['recordedAt'].day}/{b['recordedAt'].month}", size=10,
                                                           color=MUTED)))

        return fch.LineChart(
            data_series=[
                fch.LineChartData(
                    points=data_points,
                    stroke_width=4,
                    color=ft.Colors.BLUE_400,
                    curved=True,
                    rounded_stroke_cap=True
                )
            ],
            bottom_axis=fch.ChartAxis(labels=labels, label_size=30),
            left_axis=fch.ChartAxis(label_size=40),
            tooltip=fch.LineChartTooltip(bgcolor=BACKGROUND),
            min_y=min_f,
            max_y=max_f,
            expand=True
        )

    def build_macro_pie_chart():
        total = weekly_macros["p"] + weekly_macros["c"] + weekly_macros["f"]
        if total == 0: total = 1

        return fch.PieChart(
            sections=[
                fch.PieChartSection(value=(weekly_macros["p"] / total) * 100, title="Protein", color="#2BB3A1",
                                    radius=45),
                fch.PieChartSection(value=(weekly_macros["c"] / total) * 100, title="Karb", color="#FFB300", radius=45),
                fch.PieChartSection(value=(weekly_macros["f"] / total) * 100, title="Yağ", color="#F5B7C1", radius=45),
            ],
            sections_space=2,
            center_space_radius=40,
            expand=True
        )

    charts_data = [
        {"title": "Haftalık Kalori Tüketimi (kcal)", "chart": build_calorie_chart()},
        {"title": "Yağ Oranı Düşüşü (%)", "chart": build_fat_chart()},
        {"title": "Kilo Takibi (kg)", "chart": build_weight_chart()},
        {"title": "Haftalık Makro Dağılımı", "chart": build_macro_pie_chart()}
    ]

    current_chart_idx = [0]
    chart_title_text = ft.Text(charts_data[0]["title"], weight=ft.FontWeight.BOLD, size=14)

    chart_display_container = ft.Container(
        content=charts_data[0]["chart"],
        height=220,
        padding=10
    )

    def change_chart(delta):
        current_chart_idx[0] = (current_chart_idx[0] + delta) % len(charts_data)
        chart_title_text.value = charts_data[current_chart_idx[0]]["title"]
        chart_display_container.content = charts_data[current_chart_idx[0]]["chart"]
        page.update()

    carousel_card = ft.Container(
        bgcolor="#1b1d1f",
        padding=15,
        border_radius=15,
        content=ft.Column([
            ft.Row([
                ft.IconButton(icon=ft.Icons.CHEVRON_LEFT, on_click=lambda _: change_chart(-1)),
                chart_title_text,
                ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT, on_click=lambda _: change_chart(1))
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(color="#394145"),
            chart_display_container
        ])
    )

    cw = float(body_history[-1]["weight"])
    cf = float(body_history[-1]["bodyFat"]) if body_history[-1]["bodyFat"] else 0.0

    summary_card = ft.Container(
        bgcolor="#1b1d1f",
        padding=15,
        border_radius=15,
        content=ft.Column([
            ft.Text("Son Durum Özeti", weight=ft.FontWeight.BOLD, size=16),
            ft.Divider(color="#394145"),
            ft.Row([
                ft.Column([ft.Text("Güncel Kilo", color=MUTED, size=12),
                           ft.Text(f"{cw} kg", weight=ft.FontWeight.BOLD, size=20, color=ft.Colors.GREEN_400)]),
                ft.Column([ft.Text("Güncel Yağ", color=MUTED, size=12),
                           ft.Text(f"%{cf}", weight=ft.FontWeight.BOLD, size=20, color=ft.Colors.BLUE_400)]),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        ])
    )

    deficit_data = stats.db.get_deficit_variance_report(stats.user_id)
    sd = str(stats.date - datetime.timedelta(days=7))
    ed = str(stats.date)
    macro_data = stats.db.get_macro_percentage_report(stats.user_id, sd, ed)
    projection_data = stats.db.get_goal_projection_report(stats.user_id)

    insights = []

    if projection_data and projection_data.get('Kalan_Gun_Sayisi') is not None:
        insights.append(
            ft.ListTile(
                leading=ft.Container(
                    content=ft.Icon(ft.Icons.EMOJI_EVENTS, color=ft.Colors.AMBER_400, size=24),
                    bgcolor="#2a2d30", padding=10, border_radius=10
                ),
                title=ft.Text(f"Hedefe {projection_data['Kalan_Gun_Sayisi']} Gün Kaldı", weight=ft.FontWeight.BOLD,
                              size=14),
                subtitle=ft.Text(
                    f"Mevcut gidişatla %{projection_data['targetFat']} yağ oranına ulaşmak için %{round(projection_data['Kapanmasi_Gereken_Fark'], 1)}'lik bir farkı kapatman gerekiyor.",
                    size=12, color=MUTED),
            )
        )

    if deficit_data and deficit_data.get('Hedeflenen_Gunluk_Acik') is not None:
        insights.append(
            ft.ListTile(
                leading=ft.Container(
                    content=ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, color=ORANGE, size=24),
                    bgcolor="#2a2d30", padding=10, border_radius=10
                ),
                title=ft.Text("Yağ Yakım Trendi Analizi", weight=ft.FontWeight.BOLD, size=14),
                subtitle=ft.Text(
                    f"Son {deficit_data['Gecen_Gun_Sayisi']} günde, günlük {deficit_data['Hedeflenen_Gunluk_Acik']} kcal hedeflenen açık ile vücut yağında %{round(deficit_data['Gerceklesen_Yag_Degisimi'], 1)}'lik bir değişim sağladın.",
                    size=12, color=MUTED),
            )
        )

    if macro_data and macro_data.get('Guncel_TDEE') is not None:
        tdee = macro_data['Guncel_TDEE']
        p_pct = round((macro_data['Toplam_Protein_Kcal'] or 0) / (tdee * 7) * 100, 1) if tdee else 0
        c_pct = round((macro_data['Toplam_Karb_Kcal'] or 0) / (tdee * 7) * 100, 1) if tdee else 0
        f_pct = round((macro_data['Toplam_Yag_Kcal'] or 0) / (tdee * 7) * 100, 1) if tdee else 0

        insights.append(
            ft.ListTile(
                leading=ft.Container(
                    content=ft.Icon(ft.Icons.PIE_CHART, color=ft.Colors.BLUE_400, size=24),
                    bgcolor="#2a2d30", padding=10, border_radius=10
                ),
                title=ft.Text(f"TDEE Makro Dengesi ({tdee} kcal)", weight=ft.FontWeight.BOLD, size=14),
                subtitle=ft.Text(
                    f"Son 7 günde enerjinin %{p_pct}'sini proteinden, %{c_pct}'sini karbondan, %{f_pct}'sini yağdan alarak kalori dengeni (TDEE) yönettin.",
                    size=12, color=MUTED),
            )
        )

    advanced_report_card = ft.Container(
        bgcolor="#1b1d1f",
        padding=10,
        border_radius=15,
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.AUTO_AWESOME, color=ORANGE),
                ft.Text("Akıllı İçgörüler", weight=ft.FontWeight.BOLD, size=16, font_family="Quicksand")
            ]),
            ft.Divider(color="#394145"),
            *insights
        ], spacing=5)
    )

    return ft.View(
        route="/progress",
        bgcolor=BACKGROUND,
        navigation_bar=bottom_nav,
        padding=15,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Text("İlerleme Raporu", font_family="Quicksand", weight=ft.FontWeight.BOLD, size=22),
            ft.Container(height=10),
            carousel_card,
            ft.Container(height=15),
            summary_card,
            ft.Container(height=15),
            advanced_report_card,  # Premium tasarımımız burada
            ft.Container(height=20)
        ]
    )